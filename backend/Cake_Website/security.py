"""
Stateless JWT-compatible token authentication (HMAC-SHA256) and RBAC helpers.
Uses Python standard library so there are zero external C/crypto build dependencies.
"""
import base64
import hashlib
import hmac
import json
import time
from functools import wraps

from django.conf import settings
from django.contrib.auth import get_user_model
from django.http import JsonResponse

User = get_user_model()

ACCESS_TTL_SECONDS = 60 * 30        # 30 minutes
REFRESH_TTL_SECONDS = 60 * 60 * 24 * 7  # 7 days


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('ascii')


def _b64url_decode(data: str) -> bytes:
    pad = '=' * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + pad)


def _sign(signing_input: bytes) -> str:
    secret = getattr(settings, 'JWT_SECRET_KEY', settings.SECRET_KEY).encode('utf-8')
    digest = hmac.new(secret, signing_input, hashlib.sha256).digest()
    return _b64url_encode(digest)


def get_user_role(user) -> str:
    if not user or not user.is_authenticated:
        return 'guest'
    if user.is_superuser:
        return 'admin'
    if user.is_staff or user.groups.filter(name='staff').exists():
        return 'staff'
    if user.groups.filter(name='admin').exists():
        return 'admin'
    return 'customer'


def create_token(user, token_type: str = 'access') -> str:
    now = int(time.time())
    ttl = REFRESH_TTL_SECONDS if token_type == 'refresh' else ACCESS_TTL_SECONDS
    header = {'alg': 'HS256', 'typ': 'JWT'}
    payload = {
        'sub': str(user.pk),
        'username': user.username,
        'email': user.email,
        'role': get_user_role(user),
        'type': token_type,
        'iat': now,
        'exp': now + ttl,
    }
    head_b64 = _b64url_encode(json.dumps(header, separators=(',', ':')).encode('utf-8'))
    pay_b64 = _b64url_encode(json.dumps(payload, separators=(',', ':')).encode('utf-8'))
    signing_input = f'{head_b64}.{pay_b64}'.encode('ascii')
    sig = _sign(signing_input)
    return f'{head_b64}.{pay_b64}.{sig}'


def decode_token(token: str, expected_type: str = 'access'):
    parts = token.split('.')
    if len(parts) != 3:
        raise ValueError('Malformed token.')
    head_b64, pay_b64, sig = parts
    signing_input = f'{head_b64}.{pay_b64}'.encode('ascii')
    expected_sig = _sign(signing_input)
    if not hmac.compare_digest(sig, expected_sig):
        raise ValueError('Invalid token signature.')
    payload = json.loads(_b64url_decode(pay_b64).decode('utf-8'))
    if payload.get('type') != expected_type:
        raise ValueError(f'Expected {expected_type} token.')
    if int(payload.get('exp', 0)) < int(time.time()):
        raise ValueError('Token expired.')
    return payload


def authenticate_request(request):
    """Return (user, payload) from Bearer token or Django session."""
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if auth_header.startswith('Bearer '):
        token = auth_header[7:].strip()
        try:
            payload = decode_token(token, expected_type='access')
            user = User.objects.filter(pk=int(payload['sub']), is_active=True).first()
            if user:
                return user, payload
        except (ValueError, KeyError, TypeError):
            return None, None
    if request.user and request.user.is_authenticated:
        return request.user, {'role': get_user_role(request.user), 'sub': str(request.user.pk)}
    return None, None


def require_auth(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user, payload = authenticate_request(request)
        if not user:
            return JsonResponse({'error': 'Authentication required.'}, status=401)
        request.api_user = user
        request.api_role = payload.get('role', get_user_role(user))
        return view_func(request, *args, **kwargs)
    return wrapper


def require_roles(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user, payload = authenticate_request(request)
            if not user:
                return JsonResponse({'error': 'Authentication required.'}, status=401)
            role = payload.get('role', get_user_role(user))
            if role not in allowed_roles:
                return JsonResponse({
                    'error': 'Forbidden: insufficient role permissions.',
                    'required_roles': list(allowed_roles),
                    'current_role': role,
                }, status=403)
            request.api_user = user
            request.api_role = role
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
