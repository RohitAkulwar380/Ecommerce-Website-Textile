"""
core/management/commands/seed_data.py - Populate Database with Test Data

WHAT IS A MANAGEMENT COMMAND?

Django lets you create custom commands that run via:
    python manage.py seed_data

Just like built-in commands:
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

This command populates the database with realistic test data
so you can test the API without manually creating everything
through the admin panel.

HOW MANAGEMENT COMMANDS WORK:
1. The file must be at: <app>/management/commands/<command_name>.py
2. The class must be named 'Command' and inherit from BaseCommand
3. The logic goes in the handle() method
4. Run it with: python manage.py <command_name>

USAGE:
    docker-compose run --rm backend python manage.py seed_data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from products.models import Category, Product
from orders.models import Order, OrderItem
from cart.models import Cart, CartItem
from decimal import Decimal

User = get_user_model()
# get_user_model() returns whatever user model is configured.
# Same as using settings.AUTH_USER_MODEL, but returns the actual class
# instead of a string. Useful when you need to call User.objects.create_user().


class Command(BaseCommand):
    """
    Populate the database with test data for development.

    Creates:
    - 1 admin user (if not exists)
    - 2 test customers
    - 5 categories (with subcategories)
    - 15 products
    - 2 orders (with items)
    - 1 cart (with items)
    """

    help = 'Seed the database with test data for development'
    # 'help' is shown when you run: python manage.py seed_data --help

    def handle(self, *args, **options):
        """
        Main entry point for the command.
        self.stdout.write() prints colored output to the terminal.
        """
        self.stdout.write(self.style.WARNING('🌱 Seeding database...'))

        self._create_users()
        self._create_categories()
        self._create_products()
        self._create_orders()
        self._create_cart()

        self.stdout.write(self.style.SUCCESS('✅ Database seeded successfully!'))

    # ──── Users ────────────────────────────────────────────────────

    def _create_users(self):
        """Create admin and test customer accounts."""

        # Create admin (superuser) if not exists
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@ecomstore.com',
                password='admin123',
                phone='+1234567890',
                address='123 Admin Street, Tech City',
            )
            self.stdout.write('  👤 Created admin user (admin / admin123)')
        else:
            self.stdout.write('  👤 Admin user already exists, skipping')

        # Create test customers
        test_users = [
            {
                'username': 'john_doe',
                'email': 'john@example.com',
                'password': 'testpass123',
                'first_name': 'John',
                'last_name': 'Doe',
                'phone': '+1987654321',
                'address': '456 Oak Avenue, Springfield',
            },
            {
                'username': 'jane_smith',
                'email': 'jane@example.com',
                'password': 'testpass123',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'phone': '+1122334455',
                'address': '789 Pine Road, Shelbyville',
            },
        ]

        for user_data in test_users:
            username = user_data['username']
            if not User.objects.filter(username=username).exists():
                password = user_data.pop('password')
                user = User.objects.create_user(**user_data)
                user.set_password(password)
                user.save()
                self.stdout.write(f'  👤 Created user: {username}')
            else:
                self.stdout.write(f'  👤 User {username} already exists, skipping')

    # ──── Categories ───────────────────────────────────────────────

    def _create_categories(self):
        """Create product categories with subcategories."""

        categories_data = [
            {
                'name': 'Electronics',
                'description': 'Latest gadgets, devices, and tech accessories.',
                'children': [
                    {'name': 'Smartphones', 'description': 'Latest smartphones and mobile devices.'},
                    {'name': 'Laptops', 'description': 'Notebooks, ultrabooks, and gaming laptops.'},
                ],
            },
            {
                'name': 'Clothing',
                'description': 'Fashion for men, women, and children.',
                'children': [
                    {'name': "Men's Clothing", 'description': "Men's fashion and casual wear."},
                    {'name': "Women's Clothing", 'description': "Women's fashion and casual wear."},
                ],
            },
            {
                'name': 'Home & Garden',
                'description': 'Everything for your home and outdoor spaces.',
                'children': [],
            },
            {
                'name': 'Books',
                'description': 'Fiction, non-fiction, textbooks, and more.',
                'children': [],
            },
            {
                'name': 'Sports & Outdoors',
                'description': 'Athletic gear, outdoor equipment, and more.',
                'children': [],
            },
        ]

        for cat_data in categories_data:
            children = cat_data.pop('children')
            parent, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data,
            )
            action = 'Created' if created else 'Found'
            self.stdout.write(f'  📁 {action} category: {parent.name}')

            for child_data in children:
                child_data['parent'] = parent
                child, created = Category.objects.get_or_create(
                    name=child_data['name'],
                    defaults=child_data,
                )
                if created:
                    self.stdout.write(f'    └── Created subcategory: {child.name}')

    # ──── Products ─────────────────────────────────────────────────

    def _create_products(self):
        """Create test products across categories."""

        products_data = [
            # Electronics > Smartphones
            {'name': 'iPhone 15 Pro', 'category': 'Smartphones', 'price': '999.99', 'stock': 50,
             'description': 'The latest iPhone with A17 Pro chip, titanium design, and advanced camera system.'},
            {'name': 'Samsung Galaxy S24', 'category': 'Smartphones', 'price': '849.99', 'stock': 35,
             'description': 'Samsung flagship with Galaxy AI features and dynamic AMOLED display.'},
            {'name': 'Google Pixel 8', 'category': 'Smartphones', 'price': '699.99', 'stock': 25,
             'description': 'Pure Android experience with Google AI and amazing camera.'},

            # Electronics > Laptops
            {'name': 'MacBook Air M3', 'category': 'Laptops', 'price': '1099.00', 'stock': 20,
             'description': '13.6-inch Liquid Retina display with M3 chip for all-day performance.'},
            {'name': 'Dell XPS 15', 'category': 'Laptops', 'price': '1299.99', 'stock': 15,
             'description': 'Premium ultrabook with InfinityEdge display and Intel Core Ultra.'},

            # Clothing > Men's
            {'name': 'Classic Fit Oxford Shirt', 'category': "Men's Clothing", 'price': '49.99', 'stock': 100,
             'description': 'Timeless button-down oxford shirt in premium cotton.'},
            {'name': 'Slim Fit Chinos', 'category': "Men's Clothing", 'price': '59.99', 'stock': 80,
             'description': 'Comfortable stretch chinos perfect for casual and semi-formal occasions.'},

            # Clothing > Women's
            {'name': 'Floral Wrap Dress', 'category': "Women's Clothing", 'price': '79.99', 'stock': 60,
             'description': 'Elegant wrap dress with a beautiful floral print, perfect for any occasion.'},
            {'name': 'High-Waist Yoga Pants', 'category': "Women's Clothing", 'price': '39.99', 'stock': 120,
             'description': 'Ultra-comfortable high-waist yoga pants with moisture-wicking fabric.'},

            # Home & Garden
            {'name': 'Ceramic Plant Pot Set', 'category': 'Home & Garden', 'price': '34.99', 'stock': 45,
             'description': 'Set of 3 modern ceramic plant pots in matte white finish.'},
            {'name': 'LED Desk Lamp', 'category': 'Home & Garden', 'price': '44.99', 'stock': 70,
             'description': 'Adjustable LED desk lamp with 5 brightness levels and USB charging port.'},

            # Books
            {'name': 'Django for Beginners', 'category': 'Books', 'price': '39.99', 'stock': 200,
             'description': 'Learn Django web development from scratch with practical projects.'},
            {'name': 'Clean Code', 'category': 'Books', 'price': '34.99', 'stock': 150,
             'description': 'Robert C. Martin\'s guide to writing readable, maintainable software.'},

            # Sports
            {'name': 'Yoga Mat Premium', 'category': 'Sports & Outdoors', 'price': '29.99', 'stock': 90,
             'description': 'Non-slip premium yoga mat with alignment markers.'},
            {'name': 'Resistance Band Set', 'category': 'Sports & Outdoors', 'price': '24.99', 'stock': 110,
             'description': 'Set of 5 resistance bands for home workouts, varying resistance levels.'},
        ]

        for prod_data in products_data:
            category_name = prod_data.pop('category')
            try:
                category = Category.objects.get(name=category_name)
            except Category.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'  ❌ Category not found: {category_name}'))
                continue

            prod_data['category'] = category
            prod_data['price'] = Decimal(prod_data['price'])

            product, created = Product.objects.get_or_create(
                name=prod_data['name'],
                defaults=prod_data,
            )
            action = 'Created' if created else 'Found'
            self.stdout.write(f'  📦 {action} product: {product.name} (${product.price})')

    # ──── Orders ───────────────────────────────────────────────────

    def _create_orders(self):
        """Create test orders with items (signals will auto-calculate totals)."""

        try:
            john = User.objects.get(username='john_doe')
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR('  ❌ john_doe not found, skipping orders'))
            return

        # Check if John already has orders
        if Order.objects.filter(user=john).exists():
            self.stdout.write('  📋 Orders already exist for john_doe, skipping')
            return

        # Order 1 — Electronics order
        order1 = Order.objects.create(
            user=john,
            status=Order.STATUS_PROCESSING,
            shipping_address='456 Oak Avenue, Springfield, IL 62701',
        )

        iphone = Product.objects.filter(name='iPhone 15 Pro').first()
        macbook = Product.objects.filter(name='MacBook Air M3').first()

        if iphone:
            OrderItem.objects.create(
                order=order1, product=iphone,
                quantity=1, price=iphone.price,
            )
        if macbook:
            OrderItem.objects.create(
                order=order1, product=macbook,
                quantity=1, price=macbook.price,
            )

        self.stdout.write(f'  📋 Created Order #{order1.pk} (total: ${order1.total_amount})')

        # Order 2 — Books order
        order2 = Order.objects.create(
            user=john,
            status=Order.STATUS_DELIVERED,
            shipping_address='456 Oak Avenue, Springfield, IL 62701',
        )

        django_book = Product.objects.filter(name='Django for Beginners').first()
        clean_code = Product.objects.filter(name='Clean Code').first()

        if django_book:
            OrderItem.objects.create(
                order=order2, product=django_book,
                quantity=2, price=django_book.price,
            )
        if clean_code:
            OrderItem.objects.create(
                order=order2, product=clean_code,
                quantity=1, price=clean_code.price,
            )

        self.stdout.write(f'  📋 Created Order #{order2.pk} (total: ${order2.total_amount})')

    # ──── Cart ─────────────────────────────────────────────────────

    def _create_cart(self):
        """Create a test cart with items for jane_smith."""

        try:
            jane = User.objects.get(username='jane_smith')
        except User.DoesNotExist:
            self.stdout.write(self.style.ERROR('  ❌ jane_smith not found, skipping cart'))
            return

        cart, created = Cart.objects.get_or_create(user=jane)

        if not created and cart.items.exists():
            self.stdout.write('  🛒 Cart already has items for jane_smith, skipping')
            return

        yoga_pants = Product.objects.filter(name='High-Waist Yoga Pants').first()
        yoga_mat = Product.objects.filter(name='Yoga Mat Premium').first()
        dress = Product.objects.filter(name='Floral Wrap Dress').first()

        if yoga_pants:
            CartItem.objects.get_or_create(cart=cart, product=yoga_pants, defaults={'quantity': 2})
        if yoga_mat:
            CartItem.objects.get_or_create(cart=cart, product=yoga_mat, defaults={'quantity': 1})
        if dress:
            CartItem.objects.get_or_create(cart=cart, product=dress, defaults={'quantity': 1})

        self.stdout.write(f'  🛒 Cart for jane_smith: {cart.get_item_count()} items, ${cart.get_total()}')
