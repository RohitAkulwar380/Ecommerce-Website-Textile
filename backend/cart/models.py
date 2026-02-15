"""
cart/models.py - Shopping Cart Models

This file defines TWO models:
1. Cart     - A container that belongs to one user
2. CartItem - Each product sitting in the cart (product + quantity)

CART vs ORDER — What's the difference?

    ┌──────────────────┐              ┌──────────────────┐
    │      CART         │   checkout   │      ORDER        │
    │  (temporary)      │  ────────►  │  (permanent)      │
    │                   │              │                   │
    │  "I'm browsing"   │              │  "I've paid"      │
    │  Can add/remove   │              │  Can't change     │
    │  No payment yet   │              │  Payment done     │
    │  One per user     │              │  Many per user    │
    └──────────────────┘              └──────────────────┘

The Cart is like a physical shopping cart in a store:
- You walk around, add items, remove items, change quantities
- At checkout, the cart becomes an Order (and the cart is emptied)

WHY NOT just use the Order model with a "draft" status?
Because Cart and Order have DIFFERENT behaviors:
- Cart: quantities change frequently, items come and go
- Order: frozen in time, tracks shipping, has payment info

Combining them would violate Single Responsibility (SOLID's "S").
"""

from django.db import models
from django.conf import settings
from core.base_models import BaseModel


class Cart(BaseModel):
    """
    A shopping cart belonging to one user.

    ONE-TO-ONE vs FOREIGN KEY:
    We use OneToOneField instead of ForeignKey because each user
    should have only ONE active cart (not multiple carts).

    ForeignKey     = One user → MANY carts    (one-to-many)
    OneToOneField  = One user → ONE cart      (one-to-one)

    It's like ForeignKey but with a UNIQUE constraint built in.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cart',
        # OneToOneField means:
        #   user.cart  → returns the Cart object (not a queryset!)
        #
        # Compare with ForeignKey (like in Order):
        #   user.orders  → returns a queryset (because there are MANY)
        #   user.orders.all()  → [Order #1, Order #2, ...]
        #
        # With OneToOne:
        #   user.cart  → Cart object directly (no .all() needed)
        #   user.cart.items.all()  → all items in the cart
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def get_total(self):
        """
        Calculate the total price of all items in the cart.

        self.items.all() gets ALL CartItems related to this cart
        (thanks to related_name='items' on CartItem's ForeignKey).

        We use a generator expression inside sum():
          sum(item.get_subtotal() for item in self.items.all())

        This is like:
          total = 0
          for item in self.items.all():
              total += item.get_subtotal()
          return total

        But written in one clean line (Pythonic style).
        """
        return sum(item.get_subtotal() for item in self.items.all())

    def get_item_count(self):
        """
        Get the total NUMBER of items in the cart.

        Why a method and not a field?
        Because it changes every time items are added/removed.
        Storing it would require updating it on every cart change.
        Computing it is fast and always accurate (DRY principle).
        """
        return sum(item.quantity for item in self.items.all())

    def __str__(self):
        return f"Cart of {self.user.username}"


class CartItem(BaseModel):
    """
    One product in the cart with a quantity.

    Very similar to OrderItem, but:
    - CartItem does NOT store the price (uses the LIVE product price)
    - OrderItem DOES store the price (snapshots it at time of purchase)

    Why? Cart items use live prices because the customer hasn't paid yet.
    If a product goes on sale, their cart should show the new price!
    """

    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items',
        # related_name='items' → cart.items.all()
    )

    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='cart_items',
    )

    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'product')
        # UNIQUE CONSTRAINT on the combination of cart + product.
        #
        # This prevents DUPLICATE entries:
        #   ❌ Cart has TWO separate rows for "iPhone" (qty: 1 each)
        #   ✅ Cart has ONE row for "iPhone" (qty: 2)
        #
        # If you try to add the same product again, Django will raise
        # an IntegrityError. Instead, your code should INCREMENT the
        # quantity of the existing CartItem.
        #
        # This is a DATABASE-LEVEL constraint — even if your code has
        # a bug, the database will prevent duplicate entries.
        #
        # BONUS: unique_together automatically creates a database INDEX
        # on (cart_id, product_id), so lookups like
        #   CartItem.objects.get(cart=cart, product=product)
        # are already fast. No need for a separate index!

    def get_subtotal(self):
        """
        Calculate subtotal for this cart item using the LIVE product price.

        Unlike OrderItem.price (which is snapshotted), we read directly
        from self.product.price — so the cart always shows current prices.
        """
        return self.product.price * self.quantity

    def __str__(self):
        return f"{self.quantity}x {self.product.name} in {self.cart}"
        # Shows: "2x iPhone 15 in Cart of john_doe"
