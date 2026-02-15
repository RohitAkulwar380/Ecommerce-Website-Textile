"""
orders/signals.py - Auto-calculate Order Total via Signals

WHAT ARE SIGNALS?

Signals are Django's way of letting different parts of your code
communicate WITHOUT being tightly coupled. Think of them as
"event listeners" or "webhooks within your own app."

THE PROBLEM:
When an OrderItem is created, updated, or deleted, the Order's
total_amount needs to be recalculated. We COULD do this manually
in every view that touches OrderItems, but that violates DRY —
we'd repeat the calculation logic in multiple places.

THE SIGNAL SOLUTION:
Django fires signals automatically when models are saved/deleted:
    post_save   → fired AFTER a model instance is saved
    post_delete → fired AFTER a model instance is deleted

We "listen" for these signals on OrderItem, and when they fire,
we recalculate the parent Order's total_amount.

    ┌──────────────┐         Signal!          ┌───────────────────┐
    │  OrderItem    │ ─── post_save ────────► │  update_order_total │
    │  saved/deleted│ ─── post_delete ──────► │  (recalculate)      │
    └──────────────┘                          └───────────────────┘

SOLID PRINCIPLE: Open/Closed
The Order model doesn't need to know about this signal.
We can add/remove this behavior without modifying Order's code.
"""

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db.models import Sum, F
from .models import OrderItem


@receiver(post_save, sender=OrderItem)
def update_order_total_on_save(sender, instance, **kwargs):
    """
    Recalculate the order total whenever an OrderItem is saved.

    PARAMETERS (provided by Django automatically):
        sender:   The model class (OrderItem)
        instance: The specific OrderItem that was just saved
        **kwargs: Extra info (created=True/False, etc.)

    EXAMPLE:
        1. Admin adds "2x iPhone at $999" to Order #42
        2. OrderItem.save() is called → Django fires post_save
        3. This function runs → recalculates Order #42's total
        4. Order #42.total_amount = $1,998.00

    @receiver is a DECORATOR that registers this function
    as a listener for the post_save signal on OrderItem.
    """
    recalculate_order_total(instance.order)


@receiver(post_delete, sender=OrderItem)
def update_order_total_on_delete(sender, instance, **kwargs):
    """
    Recalculate the order total whenever an OrderItem is deleted.

    Without this, deleting an item wouldn't update the total!
    Customer removes an item → total should decrease.
    """
    recalculate_order_total(instance.order)


def recalculate_order_total(order):
    """
    Calculate the order total from its items and save it.

    WHY A SEPARATE FUNCTION? (DRY Principle)
    Both post_save and post_delete need this logic.
    Instead of duplicating it, we extract it to one function.

    HOW IT WORKS:
        order.items.aggregate(
            total=Sum(F('price') * F('quantity'))
        )

    This is a DATABASE-LEVEL calculation (not Python):
        SQL: SELECT SUM(price * quantity) FROM order_items
             WHERE order_id = <this_order>

    F('price') * F('quantity'):
        F() expressions reference database columns directly.
        The multiplication happens IN THE DATABASE, not in Python.
        This is faster and avoids loading all items into memory.

    aggregate() returns a dictionary:
        {'total': Decimal('1998.00')}
    """
    total = order.items.aggregate(
        total=Sum(F('price') * F('quantity'))
    )['total'] or 0
    # 'or 0': If the order has NO items, Sum returns None.
    # We default to 0 instead of None.

    order.total_amount = total
    order.save(update_fields=['total_amount'])
    # update_fields=['total_amount'] tells Django:
    # "Only update this ONE column, not the entire row."
    #
    # Without it, Django would run:
    #   UPDATE orders SET user=..., status=..., total=..., address=..., ...
    # With it:
    #   UPDATE orders SET total_amount = 1998.00 WHERE id = X
    #
    # This is more efficient AND prevents race conditions
    # (another process might be updating the status at the same time).
