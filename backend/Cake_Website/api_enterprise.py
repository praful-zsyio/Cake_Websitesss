"""
Enterprise API endpoints:
- JWT Authentication (register, login, refresh, me)
- RBAC-protected Admin Overview (staff/admin only)
- RAG Bakehouse Assistant endpoint
- Health / Readiness probes for Docker & Kubernetes
"""
import json
import os
import time

from django.contrib.auth import authenticate, get_user_model
from django.core.cache import cache
from django.db import connection
from django.db.models import Sum
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from Cake_Website.models import Cake, Category, CustomCakeRequest, Order
from Cake_Website.rag import answer_query
from Cake_Website.security import (
    create_token,
    decode_token,
    get_user_role,
    require_auth,
    require_roles,
)

User = get_user_model()


def _body(request):
    try:
        return json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return {}


@csrf_exempt
@require_POST
def auth_register_api(request):
    data = _body(request)
    username = str(data.get('username', '')).strip()
    email = str(data.get('email', '')).strip().lower()
    password = str(data.get('password', ''))
    if not username and email:
        username = email.split('@')[0]
    if not (username and email and password):
        return JsonResponse({'error': 'username, email, and password are required.'}, status=400)
    if len(password) < 6:
        return JsonResponse({'error': 'Password must be at least 6 characters.'}, status=400)
    if User.objects.filter(username__iexact=username).exists():
        return JsonResponse({'error': 'Username already exists.'}, status=409)
    if User.objects.filter(email__iexact=email).exists():
        return JsonResponse({'error': 'Email already registered. Please sign in.'}, status=409)
    user = User.objects.create_user(username=username, email=email, password=password)
    return JsonResponse({
        'user': {'id': user.id, 'username': user.username, 'email': user.email, 'role': get_user_role(user)},
        'access_token': create_token(user, 'access'),
        'refresh_token': create_token(user, 'refresh'),
        'token_type': 'Bearer',
    }, status=201)


@csrf_exempt
@require_POST
def auth_login_api(request):
    data = _body(request)
    identifier = str(data.get('username') or data.get('email') or '').strip()
    password = str(data.get('password', ''))
    if not (identifier and password):
        return JsonResponse({'error': 'Username/email and password are required.'}, status=400)

    user = authenticate(request, username=identifier, password=password)
    if not user and '@' in identifier:
        matched = User.objects.filter(email__iexact=identifier).first()
        if matched:
            user = authenticate(request, username=matched.username, password=password)
    if not user:
        return JsonResponse({'error': 'Invalid credentials.'}, status=401)
    return JsonResponse({
        'user': {'id': user.id, 'username': user.username, 'email': user.email, 'role': get_user_role(user)},
        'access_token': create_token(user, 'access'),
        'refresh_token': create_token(user, 'refresh'),
        'token_type': 'Bearer',
    })


@csrf_exempt
@require_POST
def auth_google_api(request):
    """
    Verify a Firebase Google Sign-In ID token and issue backend JWT tokens.
    Supports firebase-admin SDK when installed & configured, with fallback verification
    against Google's tokeninfo endpoint using Python stdlib.
    """
    import urllib.parse
    import urllib.request

    data = _body(request)
    id_token = str(data.get('id_token', '')).strip()
    if not id_token:
        return JsonResponse({'error': 'Firebase id_token is required.'}, status=400)

    claims = None
    # Preferred: firebase-admin SDK verification
    try:
        import firebase_admin
        from firebase_admin import auth as fb_auth, credentials

        if not firebase_admin._apps:
            cred_path = os.environ.get('FIREBASE_CREDENTIALS_PATH') or os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
            if cred_path and os.path.exists(cred_path):
                firebase_admin.initialize_app(credentials.Certificate(cred_path))
            else:
                firebase_admin.initialize_app()
        claims = fb_auth.verify_id_token(id_token)
    except Exception:
        claims = None

    # Fallback: Google tokeninfo endpoint
    if not claims:
        try:
            url = 'https://oauth2.googleapis.com/tokeninfo?id_token=' + urllib.parse.quote(id_token)
            with urllib.request.urlopen(url, timeout=8) as resp:
                info = json.loads(resp.read().decode('utf-8'))
            expected_proj = os.environ.get('FIREBASE_PROJECT_ID', '').strip()
            if expected_proj and info.get('aud') not in (expected_proj,) and expected_proj not in str(info.get('iss', '')):
                return JsonResponse({'error': 'Token audience does not match FIREBASE_PROJECT_ID.'}, status=401)
            if not info.get('email'):
                return JsonResponse({'error': 'Google token did not include an email address.'}, status=401)
            claims = info
        except Exception as exc:
            return JsonResponse({'error': f'Invalid Google/Firebase token: {exc}'}, status=401)

    email = str(claims.get('email', '')).strip().lower()
    if not email:
        return JsonResponse({'error': 'Verified token missing email.'}, status=401)

    user = User.objects.filter(email__iexact=email).first()
    if not user:
        base_name = (email.split('@')[0] or 'baker').replace(' ', '_')[:24]
        username = base_name
        suffix = 1
        while User.objects.filter(username__iexact=username).exists():
            suffix += 1
            username = f'{base_name}{suffix}'
        user = User.objects.create_user(username=username, email=email)
        user.set_unusable_password()
        name = str(claims.get('name', '')).strip()
        if name:
            parts = name.split(' ', 1)
            user.first_name = parts[0][:30]
            if len(parts) > 1:
                user.last_name = parts[1][:30]
        user.save()

    return JsonResponse({
        'user': {'id': user.id, 'username': user.username, 'email': user.email, 'role': get_user_role(user)},
        'access_token': create_token(user, 'access'),
        'refresh_token': create_token(user, 'refresh'),
        'token_type': 'Bearer',
        'provider': 'google',
    })


@csrf_exempt
@require_POST
def auth_phone_api(request):
    """
    Verify a Firebase Phone Auth (OTP) ID token and issue backend JWT tokens.
    Reads optional FIREBASE_PHONE_VERIFICATION_TOKEN from environment (never hardcoded).
    """
    import re
    import urllib.parse
    import urllib.request

    data = _body(request)
    id_token = str(data.get('id_token', '')).strip()
    phone_hint = str(data.get('phone_number', '')).strip()
    expected_token = os.environ.get('FIREBASE_PHONE_VERIFICATION_TOKEN', '').strip()
    provided_token = (
        request.META.get('HTTP_X_FIREBASE_PHONE_TOKEN', '').strip()
        or str(data.get('verification_token', '')).strip()
    )
    if expected_token and provided_token and provided_token != expected_token:
        return JsonResponse({'error': 'Invalid phone verification token.'}, status=403)

    if not id_token:
        return JsonResponse({'error': 'Firebase id_token is required.'}, status=400)

    claims = None
    try:
        import firebase_admin
        from firebase_admin import auth as fb_auth, credentials

        if not firebase_admin._apps:
            cred_path = os.environ.get('FIREBASE_CREDENTIALS_PATH') or os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
            if cred_path and os.path.exists(cred_path):
                firebase_admin.initialize_app(credentials.Certificate(cred_path))
            else:
                firebase_admin.initialize_app()
        claims = fb_auth.verify_id_token(id_token)
    except Exception:
        claims = None

    if not claims:
        try:
            url = 'https://oauth2.googleapis.com/tokeninfo?id_token=' + urllib.parse.quote(id_token)
            with urllib.request.urlopen(url, timeout=8) as resp:
                claims = json.loads(resp.read().decode('utf-8'))
        except Exception as exc:
            return JsonResponse({'error': f'Invalid Firebase phone token: {exc}'}, status=401)

    phone = str(claims.get('phone_number') or phone_hint or '').strip()
    if not phone:
        return JsonResponse({'error': 'Verified token missing phone_number.'}, status=401)

    digits = re.sub(r'\D+', '', phone) or 'user'
    username = f'phone_{digits}'[:30]
    user = User.objects.filter(username=username).first()
    if not user:
        user = User.objects.create_user(
            username=username,
            email=str(claims.get('email') or f'{username}@phone.crumbroom.local'),
        )
        user.set_unusable_password()
        user.save()

    return JsonResponse({
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'phone_number': phone,
            'role': get_user_role(user),
        },
        'access_token': create_token(user, 'access'),
        'refresh_token': create_token(user, 'refresh'),
        'token_type': 'Bearer',
        'provider': 'firebase_phone',
    })


@csrf_exempt
@require_POST
def auth_refresh_api(request):
    data = _body(request)
    token = str(data.get('refresh_token', '')).strip()
    try:
        payload = decode_token(token, expected_type='refresh')
    except ValueError as exc:
        return JsonResponse({'error': str(exc)}, status=401)
    user = User.objects.filter(pk=int(payload['sub']), is_active=True).first()
    if not user:
        return JsonResponse({'error': 'User not found.'}, status=401)
    return JsonResponse({
        'access_token': create_token(user, 'access'),
        'token_type': 'Bearer',
    })


@require_GET
@require_auth
def auth_me_api(request):
    u = request.api_user
    return JsonResponse({
        'id': u.id,
        'username': u.username,
        'email': u.email,
        'role': request.api_role,
        'permissions': {
            'can_order': True,
            'can_view_admin_overview': request.api_role in ('staff', 'admin'),
            'can_manage_inventory': request.api_role in ('staff', 'admin'),
            'can_manage_roles': request.api_role == 'admin',
        },
    })


@require_GET
@require_roles('staff', 'admin')
def admin_overview_api(request):
    revenue = Order.objects.exclude(status='cancelled').aggregate(total=Sum('total'))['total'] or 0
    return JsonResponse({
        'metrics': {
            'categories': Category.objects.count(),
            'cakes': Cake.objects.count(),
            'low_stock_cakes': Cake.objects.filter(stock__lte=8).count(),
            'orders': Order.objects.count(),
            'revenue_eur': float(revenue),
            'custom_requests': CustomCakeRequest.objects.count(),
        },
        'role': request.api_role,
    })


@csrf_exempt
@require_POST
def rag_query_api(request):
    data = _body(request)
    query = str(data.get('query', '')).strip()
    if not query:
        return JsonResponse({'error': 'Please provide a query.'}, status=400)
    try:
        top_k = max(1, min(8, int(data.get('top_k', 4))))
    except (ValueError, TypeError):
        top_k = 4
    return JsonResponse(answer_query(query, top_k=top_k))


@csrf_exempt
@require_POST
def contact_submit_api(request):
    from django.utils import timezone
    from Cake_Website.models import Contact
    data = _body(request)
    name = str(data.get('name', '')).strip()
    email = str(data.get('email', '')).strip()
    phone = str(data.get('phone', '')).strip()
    desc = str(data.get('desc') or data.get('message') or '').strip()
    if not (name and email and desc):
        return JsonResponse({'error': 'Name, email, and message are required.'}, status=400)
    entry = Contact.objects.create(
        name=name,
        email=email,
        phone=phone or 'Not provided',
        desc=desc,
        date=timezone.now().date(),
    )
    return JsonResponse({
        'id': entry.id,
        'message': 'Message received. Our bakery team will reply soon.',
    }, status=201)


@csrf_exempt
@require_POST
def custom_order_submit_api(request):
    from datetime import datetime
    data = _body(request)
    name = str(data.get('name', '')).strip()
    email = str(data.get('email', '')).strip()
    phone = str(data.get('phone', '')).strip()
    flavor = str(data.get('flavor', '')).strip() or 'Custom Flavor'
    budget = str(data.get('budget', '')).strip()
    notes = str(data.get('inspiration_notes') or data.get('notes') or '').strip()
    try:
        servings = max(4, int(data.get('servings', 20)))
    except (ValueError, TypeError):
        servings = 20
    event_date = None
    event_date_str = str(data.get('event_date', '')).strip()
    if event_date_str:
        try:
            event_date = datetime.strptime(event_date_str, '%Y-%m-%d').date()
        except ValueError:
            event_date = None
    if not (name and email and notes):
        return JsonResponse({'error': 'Name, email, and cake details are required.'}, status=400)
    entry = CustomCakeRequest.objects.create(
        name=name,
        email=email,
        phone=phone,
        flavor=flavor,
        servings=servings,
        budget=budget,
        event_date=event_date,
        inspiration_notes=notes,
    )
    return JsonResponse({
        'id': entry.id,
        'message': 'Custom cake request received! We will send a quote within 24 hours.',
    }, status=201)


@require_GET
def healthz(request):
    return JsonResponse({
        'status': 'ok',
        'service': 'crumb-room-api',
        'timestamp': int(time.time()),
        'instance': os.environ.get('HOSTNAME', 'local'),
    })


@require_GET
def readyz(request):
    db_ok = False
    cache_ok = False
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
        db_ok = True
    except Exception:
        db_ok = False

    try:
        cache.set('readyz:ping', '1', timeout=10)
        cache_ok = cache.get('readyz:ping') == '1'
    except Exception:
        cache_ok = False

    ok = db_ok and cache_ok
    return JsonResponse({
        'status': 'ready' if ok else 'degraded',
        'checks': {'database': db_ok, 'cache': cache_ok},
        'redis_configured': bool(os.environ.get('REDIS_URL')),
    }, status=200 if ok else 503)
