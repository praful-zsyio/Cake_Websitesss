from decimal import Decimal
from django.core.management.base import BaseCommand
from Cake_Website.models import Cake, Category, Coupon, Review


CATEGORIES = [
    ('Signature Cakes', 'Small-batch layer cakes built to order every morning.', 1),
    ('Chocolate & Espresso', 'Single-origin cocoa, browned butter, and dark roast ganache.', 2),
    ('Fruit & Cream', 'Seasonal compotes layered between airy genoise and mascarpone.', 3),
    ('Plant-Based & Eggless', 'Full crumb, zero shortcuts—crafted without eggs or dairy.', 4),
    ('Pastry Box', 'Tarts, Basque slices, and counter treats ready for pickup.', 5),
]

CAKES = [
    {
        'category': 'Chocolate & Espresso',
        'name': 'Midnight Fudge 8"',
        'subtitle': '70% dark couverture ganache with salted espresso soak',
        'description': 'Three dense cocoa sponge layers brushed with cold-brew syrup, filled with whipped dark ganache, and finished in a matte cocoa crumb edge.',
        'flavor': 'Dark Chocolate Espresso',
        'size_label': '8-inch (10–12 servings)',
        'price': '54.00',
        'compare_at_price': '62.00',
        'stock': 14,
        'dietary': 'classic',
        'allergens': 'Wheat, Dairy, Eggs',
        'badge': 'House pick',
        'is_featured': True,
        'image_url': 'https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=900&q=82',
        'tour_room': 'counter',
        'tour_x': 0.30,
        'tour_y': 0.42,
    },
    {
        'category': 'Signature Cakes',
        'name': 'Burnt Basque Honey',
        'subtitle': 'Caramelised crust, custard centre, wildflower honey glaze',
        'description': 'Baked hot in parchment until deeply blistered outside and softly set inside. Served chilled or at room temperature with flaky sea salt.',
        'flavor': 'Vanilla & Wildflower Honey',
        'size_label': '7-inch (8–10 servings)',
        'price': '48.00',
        'stock': 10,
        'dietary': 'gluten_free',
        'allergens': 'Dairy, Eggs',
        'badge': 'Bestseller',
        'is_featured': True,
        'image_url': 'https://images.unsplash.com/photo-1533134242443-d4fd215305ad?auto=format&fit=crop&w=900&q=82',
        'tour_room': 'counter',
        'tour_x': 0.56,
        'tour_y': 0.38,
    },
    {
        'category': 'Fruit & Cream',
        'name': 'Strawberry Shortcake',
        'subtitle': 'Roasted macerated berries, vanilla bean chantilly, sponge',
        'description': 'Light Japanese-style genoise stacked with freshly whipped cream and bright strawberry compote. Balanced, clean, never cloying.',
        'flavor': 'Strawberry & Chantilly',
        'size_label': '6-inch (6–8 servings)',
        'price': '44.00',
        'stock': 16,
        'dietary': 'classic',
        'allergens': 'Wheat, Dairy, Eggs',
        'badge': 'Fresh daily',
        'is_featured': True,
        'image_url': 'https://images.unsplash.com/photo-1565958011703-44f9829ba187?auto=format&fit=crop&w=900&q=82',
        'tour_room': 'display',
        'tour_x': 0.28,
        'tour_y': 0.48,
    },
    {
        'category': 'Plant-Based & Eggless',
        'name': 'Pistachio Rose Layer',
        'subtitle': 'Toasted Sicilian pistachio crumb with delicate rose cream',
        'description': 'Eggless almond-pistachio sponge layered with silky plant-based buttercream, crushed green pistachios, and dried petals.',
        'flavor': 'Pistachio & Rosewater',
        'size_label': '6-inch (6–8 servings)',
        'price': '58.00',
        'stock': 9,
        'dietary': 'eggless',
        'allergens': 'Wheat, Tree Nuts',
        'badge': 'Eggless',
        'is_featured': True,
        'image_url': 'https://images.unsplash.com/photo-1562440499-64c9a111f713?auto=format&fit=crop&w=900&q=82',
        'tour_room': 'display',
        'tour_x': 0.64,
        'tour_y': 0.44,
    },
    {
        'category': 'Signature Cakes',
        'name': 'Brown Butter Chai',
        'subtitle': 'Cardamom sponge, cinnamon Swiss meringue buttercream',
        'description': 'Steeped Assam tea and freshly cracked cardamom folded into nutty brown butter sponge, finished with warm toasted meringue.',
        'flavor': 'Spiced Chai & Brown Butter',
        'size_label': '8-inch (10–12 servings)',
        'price': '52.00',
        'stock': 11,
        'dietary': 'classic',
        'allergens': 'Wheat, Dairy, Eggs',
        'badge': 'Seasonal',
        'is_featured': True,
        'image_url': 'https://images.unsplash.com/photo-1535141192574-5d4897c12636?auto=format&fit=crop&w=900&q=82',
        'tour_room': 'bench',
        'tour_x': 0.42,
        'tour_y': 0.50,
    },
    {
        'category': 'Fruit & Cream',
        'name': 'Lemon Yuzu Curd',
        'subtitle': 'Sharp citrus curd, elderflower syrup, toasted meringue',
        'description': 'Bright yuzu and Amalfi lemon curd between tender olive-oil sponge layers, finished with softly torched Italian meringue.',
        'flavor': 'Lemon Yuzu',
        'size_label': '6-inch (6–8 servings)',
        'price': '46.00',
        'stock': 13,
        'dietary': 'classic',
        'allergens': 'Wheat, Dairy, Eggs',
        'is_featured': True,
        'image_url': 'https://images.unsplash.com/photo-1464349095431-e9a21285b5f3?auto=format&fit=crop&w=900&q=82',
        'tour_room': 'bench',
        'tour_x': 0.72,
        'tour_y': 0.46,
    },
    {
        'category': 'Plant-Based & Eggless',
        'name': 'Vegan Tahini Cocoa',
        'subtitle': 'Roasted sesame fudge with dark chocolate ganache',
        'description': 'Rich, fudgy plant-based chocolate cake balanced with nutty tahini swirl and a crisp sea-salt finish.',
        'flavor': 'Tahini & Dark Cocoa',
        'size_label': '6-inch (6–8 servings)',
        'price': '49.00',
        'stock': 8,
        'dietary': 'vegan',
        'allergens': 'Wheat, Sesame',
        'badge': 'Vegan',
        'is_featured': False,
        'image_url': 'https://images.unsplash.com/photo-1606890737304-57a1ca8a5b62?auto=format&fit=crop&w=900&q=82',
        'tour_room': 'oven',
        'tour_x': 0.34,
        'tour_y': 0.46,
    },
    {
        'category': 'Chocolate & Espresso',
        'name': 'Tiramisu Layer Cake',
        'subtitle': 'Mascarpone mousse, Marsala soak, cocoa dust',
        'description': 'All the lift of classic tiramisu built tall as a celebration cake with mascarpone cream and espresso-soaked ladyfinger sponge.',
        'flavor': 'Espresso Mascarpone',
        'size_label': '8-inch (10–12 servings)',
        'price': '56.00',
        'stock': 10,
        'dietary': 'classic',
        'allergens': 'Wheat, Dairy, Eggs',
        'is_featured': False,
        'image_url': 'https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?auto=format&fit=crop&w=900&q=82',
        'tour_room': 'oven',
        'tour_x': 0.62,
        'tour_y': 0.50,
    },
    {
        'category': 'Pastry Box',
        'name': 'Weekend Tasting Box',
        'subtitle': 'Four counter slices curated by the head baker',
        'description': 'A rotating box of four generous slices from that morning’s bake: typically one dark chocolate, one Basque, one seasonal fruit, and one spiced sponge.',
        'flavor': 'Assorted Slices',
        'size_label': 'Box of 4 slices',
        'price': '28.00',
        'stock': 20,
        'dietary': 'classic',
        'allergens': 'Wheat, Dairy, Eggs, Tree Nuts',
        'badge': 'Value box',
        'is_featured': False,
        'image_url': 'https://images.unsplash.com/photo-1551024506-0bccd828d307?auto=format&fit=crop&w=900&q=82',
        'tour_room': 'counter',
        'tour_x': 0.78,
        'tour_y': 0.58,
    },
    {
        'category': 'Fruit & Cream',
        'name': 'Matcha Berry Roll',
        'subtitle': 'Ceremonial Uji matcha sponge with fresh raspberries',
        'description': 'Soft rolled sponge infused with stone-ground matcha, filled with mascarpone cream and tart whole raspberries.',
        'flavor': 'Matcha & Raspberry',
        'size_label': 'Whole roll (8 slices)',
        'price': '42.00',
        'stock': 7,
        'dietary': 'classic',
        'allergens': 'Wheat, Dairy, Eggs',
        'is_featured': False,
        'image_url': 'https://images.unsplash.com/photo-1587248720327-8eb72564be1e?auto=format&fit=crop&w=900&q=82',
        'tour_room': 'display',
        'tour_x': 0.46,
        'tour_y': 0.60,
    },
]

COUPONS = [
    ('FRESH10', 'percent', Decimal('10.00'), Decimal('25.00')),
    ('WEEKEND5', 'fixed', Decimal('5.00'), Decimal('30.00')),
    ('BAKEHOUSE15', 'percent', Decimal('15.00'), Decimal('60.00')),
]

REVIEWS = [
    ('Midnight Fudge 8"', 'Maya R.', 5, 'Rich without feeling heavy. The salted espresso soak made the whole table go quiet.'),
    ('Burnt Basque Honey', 'Tomas K.', 5, 'Properly blistered top and silky middle. Picked it up warm for Sunday dinner.'),
    ('Strawberry Shortcake', 'Nora L.', 5, 'Cleanest sponge in town. Fresh berries and just enough sweetness.'),
    ('Pistachio Rose Layer', 'Priya S.', 5, 'Hard to believe it is eggless—the crumb stayed tender for two full days.'),
]


class Command(BaseCommand):
    help = 'Seed the cake shop database with categories, cakes, coupons, and sample reviews.'

    def handle(self, *args, **options):
        cat_map = {}
        for name, desc, order in CATEGORIES:
            cat, _ = Category.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'sort_order': order},
            )
            cat_map[name] = cat

        created_cakes = 0
        for item in CAKES:
            cat = cat_map[item['category']]
            defaults = {
                'category': cat,
                'subtitle': item['subtitle'],
                'description': item['description'],
                'flavor': item['flavor'],
                'size_label': item['size_label'],
                'price': Decimal(item['price']),
                'compare_at_price': Decimal(item['compare_at_price']) if item.get('compare_at_price') else None,
                'stock': item['stock'],
                'dietary': item['dietary'],
                'allergens': item['allergens'],
                'badge': item.get('badge', ''),
                'is_featured': item.get('is_featured', False),
                'image_url': item['image_url'],
                'tour_room': item.get('tour_room', ''),
                'tour_x': item.get('tour_x'),
                'tour_y': item.get('tour_y'),
            }
            _, created = Cake.objects.update_or_create(name=item['name'], defaults=defaults)
            if created:
                created_cakes += 1

        for code, dtype, val, min_total in COUPONS:
            Coupon.objects.get_or_create(
                code=code,
                defaults={'discount_type': dtype, 'value': val, 'min_order_total': min_total, 'active': True},
            )

        for cake_name, author, rating, comment in REVIEWS:
            cake = Cake.objects.filter(name=cake_name).first()
            if cake and not cake.reviews.filter(author_name=author).exists():
                Review.objects.create(cake=cake, author_name=author, rating=rating, comment=comment)

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {len(cat_map)} categories, {created_cakes} new cakes ({Cake.objects.count()} total), '
            f'{Coupon.objects.count()} coupons, {Review.objects.count()} reviews.'
        ))
