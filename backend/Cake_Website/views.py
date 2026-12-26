from datetime import datetime
from decimal import Decimal
import json
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from Cake_Website.context_processors import ensure_session_key, get_cart_summary
from Cake_Website.models import (
    Cake,
    CartItem,
    Category,
    Contact,
    Coupon,
    CustomCakeRequest,
    NewsletterSubscriber,
    Order,
    OrderItem,
    Review,
)

DELIVERY_FEE = Decimal('6.50')


def _serialize_cart(request):
    summary = get_cart_summary(request)
    coupon_code = request.session.get('coupon_code', '')
    discount = Decimal('0.00')
    coupon_message = ''
    if coupon_code:
        try:
            coupon = Coupon.objects.get(code=coupon_code)
            ok, msg = coupon.is_valid_for(summary['subtotal'])
            if ok:
                discount = coupon.calculate_discount(summary['subtotal'])
                coupon_message = f'{coupon.code} applied (−€{discount:.2f})'
            else:
                request.session.pop('coupon_code', None)
                coupon_code = ''
                coupon_message = msg
        except Coupon.DoesNotExist:
            request.session.pop('coupon_code', None)
            coupon_code = ''

    items = [
        {
            'id': item.id,
            'cake_id': item.cake_id,
            'name': item.cake.name,
            'slug': item.cake.slug,
            'size_label': item.cake.size_label,
            'price': float(item.cake.price),
            'quantity': item.quantity,
            'line_total': float(item.line_total),
            'cake_note': item.cake_note,
            'image_url': item.cake.image_url,
            'stock': item.cake.stock,
        }
        for item in summary['items']
    ]
    subtotal = summary['subtotal']
    total_after_discount = max(Decimal('0.00'), subtotal - discount)
    return {
        'items': items,
        'count': summary['count'],
        'subtotal': float(subtotal),
        'discount': float(discount),
        'coupon_code': coupon_code,
        'coupon_message': coupon_message,
        'delivery_fee': float(DELIVERY_FEE),
        'total': float(total_after_discount),
    }


def _parse_json(request):
    try:
        return json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return {}


@ensure_csrf_cookie
def index(request):
    categories = Category.objects.all()
    featured_cakes = Cake.objects.filter(is_available=True, is_featured=True).select_related('category')[:6]
    all_cakes = Cake.objects.filter(is_available=True).select_related('category')[:8]
    latest_reviews = Review.objects.select_related('cake')[:3]
    return render(request, 'index.html', {
        'categories': categories,
        'featured_cakes': featured_cakes,
        'all_cakes': all_cakes,
        'latest_reviews': latest_reviews,
    })


@ensure_csrf_cookie
def shop(request):
    categories = Category.objects.all()
    qs = Cake.objects.filter(is_available=True).select_related('category')

    selected_category = request.GET.get('category', '').strip()
    dietary = request.GET.get('dietary', '').strip()
    query = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'featured').strip()

    if selected_category:
        qs = qs.filter(category__slug=selected_category)
    if dietary:
        qs = qs.filter(dietary=dietary)
    if query:
        qs = qs.filter(
            Q(name__icontains=query) |
            Q(subtitle__icontains=query) |
            Q(flavor__icontains=query) |
            Q(description__icontains=query)
        )

    sort_map = {
        'featured': ('-is_featured', 'name'),
        'price_asc': ('price', 'name'),
        'price_desc': ('-price', 'name'),
        'newest': ('-created_at',),
    }
    qs = qs.order_by(*sort_map.get(sort, ('-is_featured', 'name')))

    return render(request, 'shop.html', {
        'categories': categories,
        'cakes': qs,
        'selected_category': selected_category,
        'dietary': dietary,
        'query': query,
        'sort': sort,
        'dietary_choices': Cake.DIETARY_CHOICES,
    })


@ensure_csrf_cookie
def cake_detail(request, slug):
    cake = get_object_or_404(Cake.objects.select_related('category'), slug=slug, is_available=True)
    if request.method == 'POST':
        author = request.POST.get('author_name', '').strip()
        comment = request.POST.get('comment', '').strip()
        try:
            rating = int(request.POST.get('rating', 5))
        except ValueError:
            rating = 5
        rating = max(1, min(5, rating))
        if author and comment:
            Review.objects.create(cake=cake, author_name=author, rating=rating, comment=comment)
            messages.success(request, 'Thanks for your review.')
            return redirect('cake_detail', slug=cake.slug)
        messages.error(request, 'Please include your name and a short review.')

    related = Cake.objects.filter(category=cake.category, is_available=True).exclude(pk=cake.pk)[:4]
    return render(request, 'cake_detail.html', {
        'cake': cake,
        'reviews': cake.reviews.all(),
        'related_cakes': related,
    })


@ensure_csrf_cookie
def tour(request):
    cakes = Cake.objects.filter(is_available=True).select_related('category')
    cakes_json = json.dumps([c.to_dict() for c in cakes])
    return render(request, 'tour.html', {
        'cakes_json': cakes_json,
    })


def bowl_room_standalone(request):
    candidates = [
        Path(settings.BASE_DIR).parent / 'bowl-room.html',
        Path(settings.BASE_DIR) / 'bowl-room.html',
    ]
    for path in candidates:
        if path.exists():
            return HttpResponse(path.read_text(encoding='utf-8'), content_type='text/html; charset=utf-8')
    return HttpResponse('bowl-room.html not found.', status=404)


@ensure_csrf_cookie
def cart_page(request):
    return render(request, 'cart.html', {
        'cart_data': _serialize_cart(request),
    })


@ensure_csrf_cookie
def checkout(request):
    cart_data = _serialize_cart(request)
    if request.method == 'POST':
        summary = get_cart_summary(request)
        if not summary['items']:
            messages.error(request, 'Your bag is empty.')
            return redirect('shop')

        customer_name = request.POST.get('customer_name', '').strip()
        customer_email = request.POST.get('customer_email', '').strip()
        customer_phone = request.POST.get('customer_phone', '').strip()
        fulfillment = request.POST.get('fulfillment', 'pickup')
        delivery_address = request.POST.get('delivery_address', '').strip()
        delivery_date_str = request.POST.get('delivery_date', '').strip()
        notes = request.POST.get('notes', '').strip()

        if not (customer_name and customer_email and customer_phone):
            messages.error(request, 'Please fill in your name, email, and phone number.')
            return render(request, 'checkout.html', {'cart_data': cart_data})

        if fulfillment == 'delivery' and not delivery_address:
            messages.error(request, 'Please add a delivery address for local delivery.')
            return render(request, 'checkout.html', {'cart_data': cart_data})

        delivery_date = None
        if delivery_date_str:
            try:
                delivery_date = datetime.strptime(delivery_date_str, '%Y-%m-%d').date()
            except ValueError:
                delivery_date = None

        subtotal = summary['subtotal']
        coupon_code = request.session.get('coupon_code', '')
        discount = Decimal('0.00')
        if coupon_code:
            try:
                coupon = Coupon.objects.get(code=coupon_code)
                ok, _ = coupon.is_valid_for(subtotal)
                if ok:
                    discount = coupon.calculate_discount(subtotal)
                else:
                    coupon_code = ''
            except Coupon.DoesNotExist:
                coupon_code = ''

        fee = DELIVERY_FEE if fulfillment == 'delivery' else Decimal('0.00')
        total = max(Decimal('0.00'), subtotal - discount) + fee

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            customer_name=customer_name,
            customer_email=customer_email,
            customer_phone=customer_phone,
            fulfillment=fulfillment if fulfillment in ('pickup', 'delivery') else 'pickup',
            delivery_address=delivery_address,
            delivery_date=delivery_date,
            notes=notes,
            coupon_code=coupon_code,
            subtotal=subtotal,
            discount_amount=discount,
            delivery_fee=fee,
            total=total,
            status='confirmed',
        )

        for item in summary['items']:
            OrderItem.objects.create(
                order=order,
                cake=item.cake,
                cake_name=item.cake.name,
                unit_price=item.cake.price,
                quantity=item.quantity,
                cake_note=item.cake_note,
            )
            if item.cake.stock >= item.quantity:
                item.cake.stock -= item.quantity
                item.cake.save(update_fields=['stock'])

        CartItem.objects.filter(session_key=request.session.session_key).delete()
        request.session.pop('coupon_code', None)
        return render(request, 'order_confirmation.html', {'order': order})

    return render(request, 'checkout.html', {
        'cart_data': cart_data,
        'today_str': timezone.now().date().isoformat(),
    })


def orders_page(request):
    lookup_number = request.GET.get('order_number', '').strip().upper()
    found_order = None
    lookup_error = ''
    if lookup_number:
        found_order = Order.objects.filter(order_number=lookup_number).prefetch_related('items').first()
        if not found_order:
            lookup_error = f'No order found matching {lookup_number}.'

    user_orders = []
    if request.user.is_authenticated:
        user_orders = Order.objects.filter(user=request.user).prefetch_related('items')

    return render(request, 'orders.html', {
        'lookup_number': lookup_number,
        'found_order': found_order,
        'lookup_error': lookup_error,
        'user_orders': user_orders,
    })


def auth_login(request):
    if request.user.is_authenticated:
        return redirect('orders')
    if request.method == 'POST':
        identifier = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=identifier, password=password)
        if not user and '@' in identifier:
            matched = User.objects.filter(email__iexact=identifier).first()
            if matched:
                user = authenticate(request, username=matched.username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}.')
            return redirect(request.POST.get('next') or 'shop')
        messages.error(request, 'Invalid username/email or password.')
    return render(request, 'auth.html', {'mode': 'login'})


def auth_register(request):
    if request.user.is_authenticated:
        return redirect('orders')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        if not (username and email and password):
            messages.error(request, 'Please fill in every field.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'That username is already taken.')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            messages.success(request, 'Account created.')
            return redirect('shop')
    return render(request, 'auth.html', {'mode': 'register'})


def auth_logout(request):
    logout(request)
    messages.info(request, 'Signed out.')
    return redirect('home')


def about(request):
    return render(request, 'about.html')


def services(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        flavor = request.POST.get('flavor', '').strip() or 'Custom Flavor'
        servings_raw = request.POST.get('servings', '20').strip()
        budget = request.POST.get('budget', '').strip()
        event_date_str = request.POST.get('event_date', '').strip()
        notes = request.POST.get('inspiration_notes', '').strip()
        try:
            servings = max(4, int(servings_raw))
        except ValueError:
            servings = 20
        event_date = None
        if event_date_str:
            try:
                event_date = datetime.strptime(event_date_str, '%Y-%m-%d').date()
            except ValueError:
                event_date = None
        if name and email and notes:
            CustomCakeRequest.objects.create(
                name=name,
                email=email,
                phone=phone,
                flavor=flavor,
                servings=servings,
                budget=budget,
                event_date=event_date,
                inspiration_notes=notes,
            )
            messages.success(request, 'Custom cake inquiry received. Our bakers will reply within 24 hours.')
            return redirect('services')
        messages.error(request, 'Please include your name, email, and cake details.')
    return render(request, 'services.html')


def contact(request):
    success = False
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        desc = request.POST.get('desc', '').strip()
        if name and email and desc:
            Contact.objects.create(
                name=name,
                email=email,
                phone=phone,
                desc=desc,
                date=timezone.now().date(),
            )
            success = True
            messages.success(request, 'Message sent. We will get back to you soon.')
        else:
            messages.error(request, 'Please fill in your name, email, and message.')
    return render(request, 'contact.html', {'success': success})


# ---------------------------------------------------------------------------
# JSON REST API
# ---------------------------------------------------------------------------

@require_GET
def api_cakes(request):
    qs = Cake.objects.filter(is_available=True).select_related('category')
    category = request.GET.get('category', '').strip()
    dietary = request.GET.get('dietary', '').strip()
    query = request.GET.get('q', '').strip()
    if category:
        qs = qs.filter(category__slug=category)
    if dietary:
        qs = qs.filter(dietary=dietary)
    if query:
        qs = qs.filter(Q(name__icontains=query) | Q(flavor__icontains=query) | Q(subtitle__icontains=query))
    return JsonResponse({'cakes': [c.to_dict() for c in qs]})


@require_GET
def api_cake_detail(request, slug):
    cake = get_object_or_404(Cake.objects.select_related('category'), slug=slug, is_available=True)
    data = cake.to_dict()
    data['reviews'] = [
        {
            'author_name': r.author_name,
            'rating': r.rating,
            'comment': r.comment,
            'created_at': r.created_at.isoformat(),
        }
        for r in cake.reviews.all()
    ]
    return JsonResponse(data)


@require_GET
def api_categories(request):
    cats = Category.objects.all()
    return JsonResponse({
        'categories': [
            {
                'id': c.id,
                'name': c.name,
                'slug': c.slug,
                'description': c.description,
                'count': c.cakes.filter(is_available=True).count(),
            }
            for c in cats
        ]
    })


@require_GET
def api_cart_get(request):
    return JsonResponse(_serialize_cart(request))


@csrf_exempt
@require_POST
def api_cart_add(request):
    payload = _parse_json(request)
    cake_id = payload.get('cake_id')
    try:
        quantity = max(1, min(20, int(payload.get('quantity', 1))))
    except (ValueError, TypeError):
        quantity = 1
    note = str(payload.get('cake_note', '')).strip()[:120]

    cake = get_object_or_404(Cake, pk=cake_id, is_available=True)
    if cake.stock <= 0:
        return JsonResponse({'error': 'This cake is currently sold out.'}, status=400)

    session_key = ensure_session_key(request)
    item, created = CartItem.objects.get_or_create(
        session_key=session_key,
        cake=cake,
        defaults={
            'quantity': min(quantity, cake.stock),
            'cake_note': note,
            'user': request.user if request.user.is_authenticated else None,
        },
    )
    if not created:
        item.quantity = min(cake.stock, item.quantity + quantity)
        if note:
            item.cake_note = note
        item.save()

    return JsonResponse(_serialize_cart(request))


@csrf_exempt
@require_POST
def api_cart_update(request):
    payload = _parse_json(request)
    item_id = payload.get('item_id')
    cake_id = payload.get('cake_id')
    try:
        quantity = int(payload.get('quantity', 1))
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Invalid quantity.'}, status=400)

    session_key = request.session.session_key
    if not session_key:
        return JsonResponse(_serialize_cart(request))

    qs = CartItem.objects.filter(session_key=session_key)
    item = qs.filter(pk=item_id).first() if item_id else qs.filter(cake_id=cake_id).first()
    if not item:
        return JsonResponse({'error': 'Cart item not found.'}, status=404)

    if quantity <= 0:
        item.delete()
    else:
        item.quantity = min(item.cake.stock or 1, quantity)
        item.save()

    return JsonResponse(_serialize_cart(request))


@csrf_exempt
@require_POST
def api_cart_coupon(request):
    payload = _parse_json(request)
    code = str(payload.get('code', '')).strip().upper()
    if not code:
        request.session.pop('coupon_code', None)
        return JsonResponse(_serialize_cart(request))

    try:
        coupon = Coupon.objects.get(code=code)
    except Coupon.DoesNotExist:
        return JsonResponse({'error': f'Coupon "{code}" not found.'}, status=404)

    summary = get_cart_summary(request)
    ok, msg = coupon.is_valid_for(summary['subtotal'])
    if not ok:
        return JsonResponse({'error': msg}, status=400)

    request.session['coupon_code'] = coupon.code
    return JsonResponse(_serialize_cart(request))


@csrf_exempt
@require_POST
def api_cart_clear(request):
    if request.session.session_key:
        CartItem.objects.filter(session_key=request.session.session_key).delete()
    request.session.pop('coupon_code', None)
    return JsonResponse(_serialize_cart(request))


@csrf_exempt
@require_POST
def api_checkout(request):
    payload = _parse_json(request)
    summary = get_cart_summary(request)
    if not summary['items']:
        return JsonResponse({'error': 'Your bag is empty.'}, status=400)

    customer_name = str(payload.get('customer_name', '')).strip()
    customer_email = str(payload.get('customer_email', '')).strip()
    customer_phone = str(payload.get('customer_phone', '')).strip()
    fulfillment = str(payload.get('fulfillment', 'pickup')).strip()
    delivery_address = str(payload.get('delivery_address', '')).strip()
    notes = str(payload.get('notes', '')).strip()

    if not (customer_name and customer_email):
        return JsonResponse({'error': 'Name and email are required.'}, status=400)

    subtotal = summary['subtotal']
    coupon_code = request.session.get('coupon_code', '')
    discount = Decimal('0.00')
    if coupon_code:
        coupon = Coupon.objects.filter(code=coupon_code).first()
        if coupon and coupon.is_valid_for(subtotal)[0]:
            discount = coupon.calculate_discount(subtotal)
        else:
            coupon_code = ''

    fee = DELIVERY_FEE if fulfillment == 'delivery' else Decimal('0.00')
    total = max(Decimal('0.00'), subtotal - discount) + fee

    order = Order.objects.create(
        user=request.user if request.user.is_authenticated else None,
        customer_name=customer_name,
        customer_email=customer_email,
        customer_phone=customer_phone or 'Not provided',
        fulfillment=fulfillment if fulfillment in ('pickup', 'delivery') else 'pickup',
        delivery_address=delivery_address,
        notes=notes,
        coupon_code=coupon_code,
        subtotal=subtotal,
        discount_amount=discount,
        delivery_fee=fee,
        total=total,
        status='confirmed',
    )
    for item in summary['items']:
        OrderItem.objects.create(
            order=order,
            cake=item.cake,
            cake_name=item.cake.name,
            unit_price=item.cake.price,
            quantity=item.quantity,
            cake_note=item.cake_note,
        )
        if item.cake.stock >= item.quantity:
            item.cake.stock -= item.quantity
            item.cake.save(update_fields=['stock'])

    CartItem.objects.filter(session_key=request.session.session_key).delete()
    request.session.pop('coupon_code', None)
    return JsonResponse({
        'order_number': order.order_number,
        'status': order.status,
        'total': float(order.total),
    }, status=201)


@csrf_exempt
@require_POST
def api_newsletter(request):
    payload = _parse_json(request)
    email = str(payload.get('email', '')).strip().lower()
    if not email or '@' not in email:
        return JsonResponse({'error': 'Enter a valid email address.'}, status=400)
    _, created = NewsletterSubscriber.objects.get_or_create(email=email)
    return JsonResponse({
        'subscribed': True,
        'message': 'You are on the list for weekend bakes.' if created else 'You are already subscribed.',
    })


@require_GET
def api_order_lookup(request, order_number):
    order = Order.objects.filter(order_number=order_number.upper()).prefetch_related('items').first()
    if not order:
        return JsonResponse({'error': 'Order not found.'}, status=404)
    return JsonResponse({
        'order_number': order.order_number,
        'customer_name': order.customer_name,
        'status': order.status,
        'status_label': order.get_status_display(),
        'fulfillment': order.fulfillment,
        'total': float(order.total),
        'created_at': order.created_at.isoformat(),
        'items': [
            {
                'cake_name': i.cake_name,
                'quantity': i.quantity,
                'unit_price': float(i.unit_price),
                'line_total': float(i.line_total),
            }
            for i in order.items.all()
        ],
    })
