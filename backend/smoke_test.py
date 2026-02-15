"""
Smoke test script to verify all API components are working.
Run with: docker-compose run --rm backend python smoke_test.py
"""
import django
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from products.models import Category, Product
from orders.models import Order, OrderItem
from cart.models import Cart, CartItem
from django.contrib.auth import get_user_model

User = get_user_model()


def run_tests():
    print('=== API SMOKE TEST ===')
    print()

    # Test 1: Categories
    cats = Category.objects.all()
    print('1. Categories: {} total'.format(cats.count()))
    for c in cats.filter(parent=None):
        children = c.children.count()
        print('   - {} (slug: {}, children: {})'.format(c.name, c.slug, children))

    # Test 2: Products with select_related
    print()
    prods = Product.objects.filter(is_active=True).select_related('category')
    print('2. Active Products: {} total'.format(prods.count()))
    for p in prods[:5]:
        print('   - {} | {} | ${} | stock: {}'.format(p.name, p.category.name, p.price, p.stock))

    # Test 3: Orders with prefetch (signals test)
    print()
    john = User.objects.get(username='john_doe')
    orders = Order.objects.filter(user=john).prefetch_related('items__product')
    print('3. Orders for john_doe: {}'.format(orders.count()))
    for o in orders:
        print('   Order {}: ${}'.format(o.status, o.total_amount))
        for item in o.items.all():
            print('     - {}x {} @ ${}'.format(item.quantity, item.product.name, item.price))

    # Test 4: Cart
    print()
    jane = User.objects.get(username='jane_smith')
    cart = Cart.objects.prefetch_related('items__product').get(user=jane)
    print('4. Cart for jane_smith: {} items, ${}'.format(cart.get_item_count(), cart.get_total()))
    for item in cart.items.all():
        print('   - {}x {} @ ${}'.format(item.quantity, item.product.name, item.product.price))

    # Test 5: Users
    print()
    users = User.objects.all()
    print('5. Users: {} total'.format(users.count()))
    for u in users:
        print('   - {} (staff: {}, super: {})'.format(u.username, u.is_staff, u.is_superuser))

    # Test 6: Signal verification - delete an item and check total recalculates
    print()
    print('6. Signal Test - Delete an OrderItem and check total:')
    order = orders.first()
    old_total = order.total_amount
    first_item = order.items.first()
    print('   Before delete: Order total = ${}'.format(old_total))
    print('   Deleting: {}x {} (${})'.format(first_item.quantity, first_item.product.name, first_item.price))
    first_item.delete()
    order.refresh_from_db()
    print('   After delete:  Order total = ${}'.format(order.total_amount))
    signal_worked = order.total_amount < old_total
    print('   Signal worked: {}'.format(signal_worked))

    print()
    if signal_worked:
        print('=== ALL TESTS PASSED ===')
    else:
        print('=== SIGNAL TEST FAILED ===')


if __name__ == '__main__':
    run_tests()
