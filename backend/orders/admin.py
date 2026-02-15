"""
orders/admin.py - Register Order Models in Django Admin

This introduces a POWERFUL admin feature: INLINE EDITING.

Normally, Order and OrderItem are separate pages in the admin.
But an OrderItem only makes sense in the context of its Order.

With inlines, we show OrderItems INSIDE the Order edit page:

    ┌─────── Order #42 ─────────────────────────────┐
    │ User: john_doe                                 │
    │ Status: [Processing ▾]                         │
    │ Shipping: 123 Main St                          │
    │                                                │
    │ ──── Items (inline) ────────────────────────── │
    │ | Product      | Qty | Price   |               │
    │ | iPhone 15    | 1   | $999.00 |  [Delete]     │
    │ | USB-C Cable  | 2   | $14.99  |  [Delete]     │
    │ | [+ Add another item]         |               │
    └────────────────────────────────────────────────┘

This is MUCH better than editing them on separate pages!
"""

from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """
    Display OrderItems as an INLINE TABLE inside the Order page.

    TabularInline vs StackedInline:
    - TabularInline = compact TABLE layout (one row per item) ← we use this
    - StackedInline = VERTICAL layout (each item as a full form)

    TabularInline is better for simple models with few fields.
    StackedInline is better for complex models with many fields.
    """

    model = OrderItem
    # Tell Django: "This inline displays OrderItem records."

    extra = 0
    # How many BLANK rows to show for adding new items.
    # extra=0 means: don't show empty rows — just show existing items.
    # extra=3 (the default) would show 3 blank rows ready to fill in.
    # We set 0 because orders are usually created by the customer,
    # not manually in the admin.

    readonly_fields = ('product', 'quantity', 'price')
    # Make these read-only in admin because order items shouldn't
    # be modified after the order is placed.
    # (The customer bought what they bought — don't change it!)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin configuration for Order model."""

    # ──── LIST VIEW ────────────────────────────────────────────────

    list_display = ('id', 'user', 'status', 'total_amount', 'created_at')
    # Notice we include 'id' — this becomes the order number.
    # "Order #42" is much more useful than "Order object (42)".

    list_filter = ('status', 'created_at')
    # Filter orders by status: show me all "Shipped" orders.
    # Filter by date: show me orders from last week.

    search_fields = ('user__username', 'user__email')
    # Double underscore __ means "follow the relationship."
    # user__username → Go to the User model, search by username.
    # This lets you search for orders by customer name/email.
    #
    # WHY __ (double underscore)?
    # It's Django's ORM syntax for traversing relationships:
    #   user__username  = SQL: JOIN user ON ... WHERE user.username LIKE ...
    # Single underscore is for field names (first_name).
    # Double underscore is for relationships AND lookups.

    list_per_page = 25

    readonly_fields = ('created_at', 'updated_at')

    # ──── INLINE: Show OrderItems inside the Order page ────────────

    inlines = [OrderItemInline]
    # This line adds the OrderItem table INSIDE the Order edit page.
    # Without this, you'd have to navigate to a separate OrderItem
    # page and manually link it to an Order. Much less convenient!

    # ──── DETAIL VIEW ──────────────────────────────────────────────

    fieldsets = (
        ('Order Info', {
            'fields': ('user', 'status', 'total_amount')
        }),
        ('Shipping', {
            'fields': ('shipping_address',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
