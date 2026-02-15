"""
products/admin.py - Register Product Catalog in Django Admin

This file makes our Category and Product models visible in the admin panel
at http://localhost:8000/admin/

WITHOUT this file: The admin panel would show nothing under "Products".
WITH this file:    You get a full CRUD interface (Create, Read, Update, Delete)
                   for categories and products — no frontend needed!

We use ModelAdmin classes to customize HOW data appears in the admin.
Think of ModelAdmin as a "skin" for your model in the admin panel.
"""

from django.contrib import admin
from .models import Category, Product

# NOTE: The dot in '.models' means "from the SAME directory (products/)".
# This is called a RELATIVE IMPORT.
#   from .models    → products/models.py (same app)
#   from models     → would look for a top-level models.py (WRONG!)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Admin configuration for Category model.

    @admin.register(Category) is a DECORATOR — a shortcut for:
        admin.site.register(Category, CategoryAdmin)

    It does the same thing we did in accounts/admin.py, just in a
    more modern, cleaner syntax. Both approaches are valid.
    """

    # ──── LIST VIEW (the table showing all categories) ─────────────

    list_display = ('name', 'parent', 'slug')
    # Columns shown in the category list table.
    # 'parent' will show the parent category (or None for top-level).

    search_fields = ('name',)
    # Adds a search bar. The trailing comma makes this a TUPLE.
    # Why a tuple? Because Django expects an iterable, and
    # ('name') without a comma is just a string in parentheses,
    # not a tuple. ('name',) IS a tuple. Python quirk!

    prepopulated_fields = {'slug': ('name',)}
    # MAGIC FEATURE: As you type the category name in the admin form,
    # the slug field auto-fills in real-time!
    # Type "Men's Clothing" → slug auto-fills "mens-clothing"
    # This works in the admin form ONLY (not via API).

    list_filter = ('parent',)
    # Adds a sidebar filter: click a parent category to see its children.


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """
    Admin configuration for Product model.

    This is more complex because Products have more fields and
    we want the admin to be powerful and easy to use.
    """

    # ──── LIST VIEW ────────────────────────────────────────────────

    list_display = ('name', 'category', 'price', 'stock', 'is_active', 'created_at')
    # Shows a table with these columns. Notice how 'category' automatically
    # displays the category NAME (because of Category's __str__ method).

    list_filter = ('category', 'is_active', 'created_at')
    # Sidebar filters: filter by category, active status, or creation date.
    # Django auto-generates a date range picker for DateTimeField filters!

    search_fields = ('name', 'description')
    # Search bar searches across both name AND description.

    prepopulated_fields = {'slug': ('name',)}
    # Auto-generate slug from name, same as Category.

    # ──── LIST ACTIONS ─────────────────────────────────────────────

    list_editable = ('price', 'stock', 'is_active')
    # POWER FEATURE: Edit these fields DIRECTLY in the list view!
    # No need to click into each product — just change the value
    # in the table and hit Save. Great for bulk price updates.
    #
    # RULE: A field in list_editable CANNOT be the first field
    # in list_display (because the first field is the clickable link).

    list_per_page = 25
    # Show 25 products per page instead of the default 100.
    # Better for performance with large catalogs.

    # ──── DETAIL VIEW (editing a single product) ───────────────────

    readonly_fields = ('created_at', 'updated_at')
    # These fields are shown but NOT editable.
    # auto_now and auto_now_add fields are managed by Django,
    # so there's no reason to allow manual editing.

    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'category')
        }),
        # None = no section title (just shows the fields)

        ('Details', {
            'fields': ('description', 'image')
        }),
        # 'Details' = section title shown as a header

        ('Pricing & Inventory', {
            'fields': ('price', 'stock', 'is_active')
        }),

        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
            # 'collapse' makes this section COLLAPSIBLE in the admin.
            # Timestamps are rarely edited, so we tuck them away
            # to keep the form clean. Click to expand.
        }),
    )
