from django.contrib import admin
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


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'date')
    search_fields = ('name', 'email', 'desc')
    list_filter = ('date',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'sort_order')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('sort_order',)


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    readonly_fields = ('created_at',)


@admin.register(Cake)
class CakeAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'dietary', 'is_featured', 'is_available')
    list_filter = ('category', 'dietary', 'is_featured', 'is_available')
    search_fields = ('name', 'subtitle', 'flavor', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('price', 'stock', 'is_featured', 'is_available')
    inlines = [ReviewInline]


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_type', 'value', 'min_order_total', 'active', 'expires_at')
    list_filter = ('discount_type', 'active')
    search_fields = ('code',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('cake_name', 'unit_price', 'quantity', 'cake_note')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'customer_name', 'fulfillment', 'total', 'status', 'delivery_date', 'created_at')
    list_filter = ('status', 'fulfillment', 'created_at')
    search_fields = ('order_number', 'customer_name', 'customer_email', 'customer_phone')
    list_editable = ('status',)
    readonly_fields = ('order_number', 'subtotal', 'discount_amount', 'delivery_fee', 'total', 'created_at', 'updated_at')
    inlines = [OrderItemInline]
    actions = ['mark_confirmed', 'mark_baking', 'mark_ready', 'mark_delivered']

    @admin.action(description='Mark selected orders as Confirmed')
    def mark_confirmed(self, request, queryset):
        queryset.update(status='confirmed')

    @admin.action(description='Mark selected orders as Baking')
    def mark_baking(self, request, queryset):
        queryset.update(status='baking')

    @admin.action(description='Mark selected orders as Ready for pickup')
    def mark_ready(self, request, queryset):
        queryset.update(status='ready')

    @admin.action(description='Mark selected orders as Delivered')
    def mark_delivered(self, request, queryset):
        queryset.update(status='delivered')


@admin.register(CustomCakeRequest)
class CustomCakeRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'flavor', 'servings', 'event_date', 'status', 'created_at')
    list_filter = ('status', 'event_date')
    search_fields = ('name', 'email', 'flavor', 'inspiration_notes')
    list_editable = ('status',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('cake', 'author_name', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('author_name', 'comment', 'cake__name')


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at')
    search_fields = ('email',)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('session_key', 'user', 'cake', 'quantity', 'updated_at')
    list_filter = ('updated_at',)
