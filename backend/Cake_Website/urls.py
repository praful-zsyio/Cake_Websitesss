from django.urls import path
from Cake_Website import api_enterprise, views

urlpatterns = [
    # Health & readiness probes (Docker / Kubernetes / Load balancer)
    path('healthz', api_enterprise.healthz, name='healthz'),
    path('readyz', api_enterprise.readyz, name='readyz'),

    # Storefront pages (Django templates)
    path('', views.index, name='home'),
    path('shop/', views.shop, name='shop'),
    path('cake/<slug:slug>/', views.cake_detail, name='cake_detail'),
    path('tour/', views.tour, name='tour'),
    path('bowl-room/', views.bowl_room_standalone, name='bowl_room'),
    path('cart/', views.cart_page, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.orders_page, name='orders'),
    path('accounts/login/', views.auth_login, name='login'),
    path('accounts/register/', views.auth_register, name='register'),
    path('accounts/logout/', views.auth_logout, name='logout'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('contact/', views.contact, name='contact'),

    # Core E-Commerce REST API
    path('api/categories/', views.api_categories, name='api_categories'),
    path('api/cakes/', views.api_cakes, name='api_cakes'),
    path('api/cakes/<slug:slug>/', views.api_cake_detail, name='api_cake_detail'),
    path('api/cart/', views.api_cart_get, name='api_cart_get'),
    path('api/cart/add/', views.api_cart_add, name='api_cart_add'),
    path('api/cart/update/', views.api_cart_update, name='api_cart_update'),
    path('api/cart/coupon/', views.api_cart_coupon, name='api_cart_coupon'),
    path('api/cart/clear/', views.api_cart_clear, name='api_cart_clear'),
    path('api/checkout/', views.api_checkout, name='api_checkout'),
    path('api/newsletter/', views.api_newsletter, name='api_newsletter'),
    path('api/contact/', api_enterprise.contact_submit_api, name='api_contact'),
    path('api/custom-orders/', api_enterprise.custom_order_submit_api, name='api_custom_orders'),
    path('api/orders/<str:order_number>/', views.api_order_lookup, name='api_order_lookup'),

    # Enterprise API: JWT Auth, RBAC, Admin Metrics, RAG
    path('api/auth/register/', api_enterprise.auth_register_api, name='api_auth_register'),
    path('api/auth/login/', api_enterprise.auth_login_api, name='api_auth_login'),
    path('api/auth/google/', api_enterprise.auth_google_api, name='api_auth_google'),
    path('api/auth/phone/', api_enterprise.auth_phone_api, name='api_auth_phone'),
    path('api/auth/refresh/', api_enterprise.auth_refresh_api, name='api_auth_refresh'),
    path('api/auth/me/', api_enterprise.auth_me_api, name='api_auth_me'),
    path('api/admin/overview/', api_enterprise.admin_overview_api, name='api_admin_overview'),
    path('api/rag/query/', api_enterprise.rag_query_api, name='api_rag_query'),
]
