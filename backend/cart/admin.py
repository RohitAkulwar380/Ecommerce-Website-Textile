"""
cart/admin.py - Register Cart Models in Django Admin

Same inline pattern as Orders — CartItems are shown inside the Cart page.
This file is simpler than the Orders admin because Carts have fewer fields.
"""

from django.contrib import admin
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    """Show cart items as rows inside the Cart page."""

    model = CartItem
    extra = 0
    # No blank rows — carts are managed by the customer, not the admin.

    readonly_fields = ('product', 'quantity')
    # Admin can VIEW cart contents but shouldn't modify them.
    # Cart changes should happen through the storefront, not the admin.


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """Admin configuration for Cart model."""

    list_display = ('user', 'get_item_count', 'get_total', 'updated_at')
    # CALLING METHODS IN list_display:
    #
    # 'get_item_count' and 'get_total' are NOT database fields —
    # they're METHODS we defined on the Cart model.
    #
    # Django is smart enough to call them and display the return value.
    # So the admin list shows:
    #   | User     | Items | Total  | Last Updated |
    #   | john_doe | 3     | $99.97 | 2026-02-15   |
    #
    # NOTE: You can't SORT or FILTER by method-based columns
    # (only by actual database fields). That's because sorting
    # happens in SQL, and SQL doesn't know about Python methods.

    search_fields = ('user__username',)
    readonly_fields = ('user', 'created_at', 'updated_at')

    inlines = [CartItemInline]
