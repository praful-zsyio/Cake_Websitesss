from decimal import Decimal
from Cake_Website.models import CartItem, Category


def ensure_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def get_cart_summary(request):
    session_key = request.session.session_key
    if not session_key:
        return {
            'items': [],
            'count': 0,
            'subtotal': Decimal('0.00'),
        }
    items = list(
        CartItem.objects.filter(session_key=session_key).select_related('cake', 'cake__category')
    )
    count = sum(item.quantity for item in items)
    subtotal = sum((item.line_total for item in items), Decimal('0.00'))
    return {
        'items': items,
        'count': count,
        'subtotal': subtotal,
    }


def shop_context(request):
    summary = get_cart_summary(request)
    return {
        'nav_categories': Category.objects.all()[:6],
        'cart_count': summary['count'],
        'cart_subtotal': summary['subtotal'],
    }
