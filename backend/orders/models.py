"""
orders/models.py - Order Processing Models

This file defines TWO models:
1. Order     - A single purchase by a customer (the "receipt")
2. OrderItem - Each line on the receipt (one product + quantity)

WHY TWO MODELS? (Not just one "Order" with everything?)
Think of a real receipt:

    ┌──────────────────────────────────────┐
    │  ORDER #1042                         │  ← This is the Order model
    │  Customer: John Doe                  │
    │  Date: 2026-02-15                    │
    │  Status: Processing                  │
    │──────────────────────────────────────│
    │  1x iPhone 15 Pro      $999.00       │  ← These are OrderItem models
    │  2x USB-C Cable         $29.98       │  ← Each line = one OrderItem
    │  1x Phone Case          $49.00       │
    │──────────────────────────────────────│
    │  TOTAL:               $1,077.98      │
    └──────────────────────────────────────┘

The ORDER holds the overall info (who, when, status).
Each ORDER ITEM holds the product-specific info (what, how many, price).

DATABASE RELATIONSHIPS:
    User ──< Order ──< OrderItem >── Product

    One user has MANY orders.
    One order has MANY items.
    Each item points to ONE product.
"""

from django.db import models
from django.conf import settings
from core.base_models import BaseModel

# WHY settings.AUTH_USER_MODEL instead of importing CustomUser directly?
#
#   from accounts.models import CustomUser  ← ❌ FRAGILE
#   settings.AUTH_USER_MODEL                ← ✅ FLEXIBLE
#
# If we ever rename CustomUser or move it, the import breaks.
# settings.AUTH_USER_MODEL always points to whatever user model
# is configured in settings.py (AUTH_USER_MODEL = 'accounts.CustomUser').
#
# This follows the Dependency Inversion Principle (SOLID's "D"):
# We depend on an ABSTRACTION (the setting), not a CONCRETE class.


class Order(BaseModel):
    """
    Represents a customer's order — the "receipt" as a whole.

    An Order doesn't know WHICH products were bought (that's OrderItem's job).
    It only knows WHO bought, WHEN, and the CURRENT STATUS.
    This is Single Responsibility: Order manages order-level info only.
    """

    # ──── Status Choices ───────────────────────────────────────────
    # These are the possible states an order can be in.
    # We define them as class constants so they can be reused everywhere.

    STATUS_PENDING = 'pending'
    STATUS_PROCESSING = 'processing'
    STATUS_SHIPPED = 'shipped'
    STATUS_DELIVERED = 'delivered'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_SHIPPED, 'Shipped'),
        (STATUS_DELIVERED, 'Delivered'),
        (STATUS_CANCELLED, 'Cancelled'),
        # Each tuple is (database_value, human_readable_label)
        #
        # In the DATABASE:  status = 'pending' (stored as a short string)
        # In the ADMIN:     shows a dropdown with "Pending", "Processing", etc.
        # In PYTHON code:   order.get_status_display() → "Pending"
        #
        # WHY NOT store "Pending" directly?
        # 1. "Pending" might be translated to "En attente" in French
        # 2. Short strings use less storage
        # 3. Code should never depend on display text
    ]

    # ──── Fields ───────────────────────────────────────────────────

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        # The customer who placed this order.
        #
        # related_name='orders' means you can do:
        #   user.orders.all()  → All orders by this user
        #
        # on_delete=CASCADE: If a user is deleted, their orders go too.
        # (In production, you might use PROTECT or SET_NULL to keep
        #  order history even if a user account is deleted.)
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        # Every new order starts as 'pending'.
        # The 'choices' parameter:
        # 1. Restricts the admin form to a DROPDOWN (not free text)
        # 2. Adds form validation (only listed values are accepted)
        # 3. Does NOT restrict at the database level (that would need
        #    a database constraint — Django's validation is app-level)
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        # The final order total. We store it rather than calculating
        # it every time because:
        # 1. Product prices may CHANGE after the order is placed
        # 2. Discounts/coupons may have been applied
        # 3. Avoids expensive recalculation on every page load
    )

    shipping_address = models.TextField()
    # Where to deliver the order. Required field (no blank=True).

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        # Most recent orders first (the minus sign = descending).

        indexes = [
            models.Index(fields=['user', 'status'], name='idx_order_user_status'),
            models.Index(fields=['-created_at'], name='idx_order_created'),
        ]
        # idx_order_user_status (COMPOSITE):
        #   "Show me all pending orders for user #42"
        #   WHERE user_id = 42 AND status = 'pending'
        #   This is the most common order query — user's order history
        #   filtered by status.
        #
        # idx_order_created:
        #   Ordering by date is the default — the index pre-sorts rows.

    def __str__(self):
        return f"Order #{self.pk} by {self.user.username}"
        # f-string with self.pk (primary key = the auto-generated ID).
        # Shows: "Order #42 by john_doe"


class OrderItem(BaseModel):
    """
    Represents ONE line item in an order (one product + quantity).

    WHY STORE THE PRICE HERE?
    You might think: "Just look up product.price when needed!"
    But what if the product price changes AFTER the order is placed?

    Customer bought iPhone at $999. Next week, price drops to $899.
    The order should still show $999 (what they actually paid).

    This is called "snapshotting" or "denormalization" — storing a copy
    of data that might change, to preserve historical accuracy.
    """

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        # Which order this item belongs to.
        #
        # related_name='items' means you can do:
        #   order.items.all()  → All items in this order
        #
        # CASCADE: If the order is deleted, its items are deleted too.
        # An OrderItem without an Order makes no sense.
    )

    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='order_items',
        # Which product was purchased.
        #
        # 'products.Product' — a STRING reference instead of an import.
        # This is called a "lazy reference" and it's useful because:
        # 1. Avoids circular imports (if Product also references Order)
        # 2. Works even if the Product model hasn't been loaded yet
        #
        # Django resolves the string to the actual model at runtime.
    )

    quantity = models.PositiveIntegerField(default=1)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        # The price AT THE TIME OF PURCHASE (snapshotted).
        # This might differ from product.price if there was a
        # sale, coupon, or if the price changed later.
    )

    def get_total(self):
        """
        Calculate the total for this line item.
        Example: 2x USB-C Cable at $14.99 = $29.98

        This is a regular Python METHOD, not a database field.
        It computes a value on-the-fly rather than storing it.

        WHY a method and not a field?
        Because it's derived from quantity × price. Storing it
        would violate DRY — we'd have the same data in two places
        and risk them getting out of sync.
        """
        return self.quantity * self.price

    def __str__(self):
        return f"{self.quantity}x {self.product.name} in Order #{self.order.pk}"
        # Shows: "2x USB-C Cable in Order #42"
