from decimal import Decimal
import uuid
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Contact(models.Model):
    name = models.CharField(max_length=122)
    email = models.CharField(max_length=122)
    phone = models.CharField(max_length=20)
    desc = models.TextField()
    date = models.DateField(default=timezone.now)

    class Meta:
        ordering = ['-date', '-id']

    def __str__(self):
        return f"{self.name} ({self.date})"


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['sort_order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Cake(models.Model):
    DIETARY_CHOICES = [
        ('classic', 'Classic'),
        ('eggless', 'Eggless'),
        ('vegan', 'Vegan'),
        ('gluten_free', 'Gluten-Free'),
    ]

    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='cakes')
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    subtitle = models.CharField(max_length=160, blank=True)
    description = models.TextField()
    flavor = models.CharField(max_length=80, default='Vanilla Bean')
    size_label = models.CharField(max_length=60, default='6-inch (6–8 servings)')
    price = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    compare_at_price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    stock = models.PositiveIntegerField(default=12)
    dietary = models.CharField(max_length=20, choices=DIETARY_CHOICES, default='classic')
    allergens = models.CharField(max_length=160, blank=True, default='Wheat, Dairy, Eggs')
    image_url = models.URLField(max_length=500, blank=True)
    badge = models.CharField(max_length=40, blank=True)
    is_featured = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    tour_room = models.CharField(max_length=40, blank=True, help_text='Optional room id for interactive tour')
    tour_x = models.FloatField(null=True, blank=True)
    tour_y = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)
            slug = base
            n = 1
            while Cake.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                n += 1
                slug = f"{base}-{n}"
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def average_rating(self):
        reviews = self.reviews.all()
        if not reviews:
            return 0.0
        return round(sum(r.rating for r in reviews) / len(reviews), 1)

    @property
    def in_stock(self):
        return self.is_available and self.stock > 0

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'category': self.category.name,
            'category_slug': self.category.slug,
            'subtitle': self.subtitle,
            'description': self.description,
            'flavor': self.flavor,
            'size_label': self.size_label,
            'price': float(self.price),
            'compare_at_price': float(self.compare_at_price) if self.compare_at_price else None,
            'stock': self.stock,
            'in_stock': self.in_stock,
            'dietary': self.dietary,
            'dietary_label': self.get_dietary_display(),
            'allergens': self.allergens,
            'image_url': self.image_url,
            'badge': self.badge,
            'is_featured': self.is_featured,
            'average_rating': self.average_rating,
            'review_count': self.reviews.count(),
            'tour_room': self.tour_room,
            'tour_x': self.tour_x,
            'tour_y': self.tour_y,
        }

    def __str__(self):
        return f"{self.name} (€{self.price})"


class Review(models.Model):
    cake = models.ForeignKey(Cake, on_delete=models.CASCADE, related_name='reviews')
    author_name = models.CharField(max_length=80)
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author_name} on {self.cake.name} ({self.rating}/5)"


class Coupon(models.Model):
    DISCOUNT_TYPES = [
        ('percent', 'Percentage'),
        ('fixed', 'Fixed amount'),
    ]

    code = models.CharField(max_length=32, unique=True)
    discount_type = models.CharField(max_length=12, choices=DISCOUNT_TYPES, default='percent')
    value = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    min_order_total = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def is_valid_for(self, subtotal):
        if not self.active:
            return False, 'This coupon is inactive.'
        if self.expires_at and self.expires_at < timezone.now():
            return False, 'This coupon has expired.'
        if subtotal < self.min_order_total:
            return False, f'Minimum order €{self.min_order_total:.2f} required.'
        return True, ''

    def calculate_discount(self, subtotal):
        if self.discount_type == 'percent':
            return min(subtotal, (subtotal * self.value / Decimal('100')).quantize(Decimal('0.01')))
        return min(subtotal, self.value)

    def __str__(self):
        return self.code


class CartItem(models.Model):
    session_key = models.CharField(max_length=64, db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    cake = models.ForeignKey(Cake, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    cake_note = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('session_key', 'cake')
        ordering = ['created_at']

    @property
    def line_total(self):
        return (self.cake.price * self.quantity).quantize(Decimal('0.01'))

    def __str__(self):
        return f"{self.quantity}x {self.cake.name}"


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('baking', 'Baking'),
        ('ready', 'Ready for pickup'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    FULFILLMENT_CHOICES = [
        ('pickup', 'Bakery pickup'),
        ('delivery', 'Local delivery'),
    ]

    order_number = models.CharField(max_length=24, unique=True, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    customer_name = models.CharField(max_length=120)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=24)
    fulfillment = models.CharField(max_length=16, choices=FULFILLMENT_CHOICES, default='pickup')
    delivery_address = models.TextField(blank=True)
    delivery_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    coupon_code = models.CharField(max_length=32, blank=True)
    subtotal = models.DecimalField(max_digits=9, decimal_places=2, default=Decimal('0.00'))
    discount_amount = models.DecimalField(max_digits=9, decimal_places=2, default=Decimal('0.00'))
    delivery_fee = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal('0.00'))
    total = models.DecimalField(max_digits=9, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"BR-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.order_number} — {self.customer_name} (€{self.total})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    cake = models.ForeignKey(Cake, on_delete=models.SET_NULL, null=True, blank=True)
    cake_name = models.CharField(max_length=120)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    cake_note = models.CharField(max_length=120, blank=True)

    @property
    def line_total(self):
        return (self.unit_price * self.quantity).quantize(Decimal('0.01'))

    def __str__(self):
        return f"{self.quantity}x {self.cake_name}"


class CustomCakeRequest(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('quoted', 'Quoted'),
        ('booked', 'Booked'),
        ('declined', 'Declined'),
    ]

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=24, blank=True)
    event_date = models.DateField(null=True, blank=True)
    servings = models.PositiveIntegerField(default=20)
    flavor = models.CharField(max_length=100)
    budget = models.CharField(max_length=60, blank=True)
    inspiration_notes = models.TextField()
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.flavor} ({self.servings} ppl)"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email
