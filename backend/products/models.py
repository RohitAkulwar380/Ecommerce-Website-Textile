"""
products/models.py - Product Catalog Models

This file defines TWO models:
1. Category - Groups products together (e.g., "Electronics", "Clothing")
2. Product  - The actual items for sale

WHY TWO MODELS?
Imagine a shop without shelves or sections — all products dumped in a pile.
Categories are the "shelves" that organize products. A customer browsing
"Electronics" shouldn't see shoes mixed in.

DATABASE RELATIONSHIP:
Category ──< Product  (One-to-Many)
    ↑                     ↑
 One category         Has MANY products
 e.g. "Phones"        e.g. iPhone, Samsung, Pixel

This is called a Foreign Key relationship. Think of it as:
"Each product has a label saying which category shelf it belongs on."
"""

from django.db import models
from django.utils.text import slugify
from core.base_models import BaseModel


class Category(BaseModel):
    """
    Represents a product category (e.g., Electronics, Clothing, Books).

    NOW INHERITS FROM BaseModel (not models.Model):
    - Gets a UUID primary key automatically
    - BaseModel inherits from models.Model, so we still get all
      Django ORM features (save, delete, query, etc.)
    """

    name = models.CharField(
        max_length=200,
        unique=True,
        # unique=True → Two categories can't have the same name.
        # The database itself will reject duplicates — this isn't just
        # form validation, it's a DATABASE-LEVEL constraint.
        # Why? Because even if a bug in our code tries to insert a duplicate,
        # the database will refuse. Defense in depth!
    )

    slug = models.SlugField(
        max_length=200,
        unique=True,
        blank=True,
        # WHAT IS A SLUG?
        # A slug is a URL-friendly version of the name:
        #   "Men's Clothing" → "mens-clothing"
        #   "Electronics & Gadgets" → "electronics-gadgets"
        #
        # WHY USE SLUGS?
        # Compare these two URLs:
        #   ❌ /category/3              (meaningless number)
        #   ✅ /category/mens-clothing  (readable, better for SEO)
        #
        # blank=True because we'll auto-generate it from the name
        # in the save() method below. The user doesn't need to type it.
    )

    description = models.TextField(
        blank=True,
        # Optional field. A category might not need a description,
        # but it's nice to have for SEO and customer understanding.
        # "Browse our collection of premium electronics..."
    )

    image = models.ImageField(
        upload_to='categories/',
        blank=True,
        null=True,
        # upload_to = the subdirectory inside your MEDIA_ROOT where
        # uploaded images will be stored.
        # Example: if MEDIA_ROOT is '/app/media/', the image goes to
        #          '/app/media/categories/electronics.jpg'
        #
        # ImageField requires the 'Pillow' library (we'll add it later).
    )

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='children',
        # SELF-REFERENTIAL FOREIGN KEY — This is the "mind-bending" one!
        #
        # 'self' means this field points to ANOTHER Category.
        # This lets us create SUBCATEGORIES:
        #
        #   Electronics (parent=None)        ← Top-level category
        #     ├── Phones (parent=Electronics) ← Subcategory
        #     └── Laptops (parent=Electronics)
        #
        # on_delete=models.CASCADE:
        #   If "Electronics" is deleted, all its subcategories
        #   (Phones, Laptops) are ALSO deleted automatically.
        #
        # related_name='children':
        #   This creates a REVERSE relationship. So you can do:
        #     electronics.children.all()  → [Phones, Laptops]
        #   Without related_name, you'd have to use the ugly default:
        #     electronics.category_set.all()
    )

    class Meta:
        """
        Meta class = configuration that isn't a database field.
        It tells Django HOW to behave with this model, not WHAT data to store.
        """
        verbose_name_plural = 'Categories'
        # Without this, Django's admin would show "Categorys" (it just adds 's').
        # This fixes it to show "Categories" instead.

        ordering = ['name']
        # Default sort order when querying: Category.objects.all()
        # will return categories alphabetically by name.

        indexes = [
            models.Index(fields=['slug'], name='idx_category_slug'),
            models.Index(fields=['name'], name='idx_category_name'),
        ]
        # DATABASE INDEXES — make queries FAST.
        #
        # WHAT IS AN INDEX?
        # Think of the index at the back of a textbook:
        #   Without index: Flip through 500 pages to find "Django"
        #   With index:    Look up "D" → page 147   (instant!)
        #
        # A database index works the same way:
        #   Without index: Scan ALL 10,000 rows to find slug='electronics'
        #                  (Sequential Scan — O(n), slow)
        #   With index:    Jump directly to the matching row
        #                  (B-tree Lookup — O(log n), fast)
        #
        # We index 'slug' because EVERY detail request looks up by slug:
        #   GET /api/categories/electronics/  →  WHERE slug = 'electronics'
        # We index 'name' because ordering and searching use it.

    def save(self, *args, **kwargs):
        """
        Override the save() method to auto-generate the slug.

        WHAT IS save()?
        Every time you do category.save() or Category.objects.create(),
        Django calls this method to write data to the database.

        We override it to add our own logic BEFORE saving:
        1. Generate a slug from the name (if one isn't already set)
        2. Then call the ORIGINAL save() to actually write to the DB

        This is the DRY principle — we auto-generate the slug instead
        of requiring someone to manually type it every time.
        """
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
        # super().save() calls the PARENT class's save method (models.Model.save)
        # which actually writes to the database. Without this line,
        # nothing would be saved!

    def __str__(self):
        return self.name


class Product(BaseModel):
    """
    Represents an individual product for sale.

    This is the most important model in the entire e-commerce app.
    Every feature — cart, orders, search — revolves around this model.
    """

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products',
        # FOREIGN KEY — The "Categories → Products" relationship.
        #
        # What this creates in the DATABASE:
        #   A column called 'category_id' in the products table
        #   that stores the ID of the related Category.
        #
        # In PYTHON, you access the full Category object:
        #   product.category       → <Category: Electronics>
        #   product.category.name  → "Electronics"
        #
        # REVERSE: From a category, get all its products:
        #   electronics.products.all()  → [iPhone, Samsung, Pixel]
        #
        # on_delete=models.CASCADE:
        #   Delete a category → all its products are deleted too.
        #   (In a real production app, you might use PROTECT instead
        #    to prevent accidental mass deletion.)
    )

    name = models.CharField(max_length=200)

    slug = models.SlugField(max_length=200, unique=True, blank=True)

    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        # WHY DecimalField and not FloatField?
        #
        # FloatField uses binary floating point:
        #   0.1 + 0.2 = 0.30000000000000004  ← WRONG!
        #
        # DecimalField uses exact decimal arithmetic:
        #   0.1 + 0.2 = 0.30  ← CORRECT!
        #
        # For MONEY, you MUST use DecimalField. A rounding error of
        # $0.01 on 1 million transactions = $10,000 lost!
        #
        # max_digits=10: up to 99,999,999.99
        # decimal_places=2: always 2 decimal places (cents)
    )

    stock = models.PositiveIntegerField(
        default=0,
        # PositiveIntegerField → Only allows 0 or positive numbers.
        # You can't have -5 items in stock!
        # default=0 → New products start with 0 stock until restocked.
    )

    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True,
    )

    is_active = models.BooleanField(
        default=True,
        # Instead of DELETING products (which would break order history),
        # we DEACTIVATE them. This is called a "soft delete" pattern.
        #
        # Active products show up on the website.
        # Inactive products are hidden but still exist in the database,
        # so past orders can still reference them.
    )

    is_new_arrival = models.BooleanField(
        default=False,
        # Feature Flag: If True, show in "New Arrivals" section.
    )

    is_best_seller = models.BooleanField(
        default=False,
        # Feature Flag: If True, show in "Best Sellers" marquee.
    )

    created_at = models.DateTimeField(auto_now_add=True)
    # auto_now_add=True → Automatically set to the current date/time
    # when the product is FIRST CREATED. Never changes after that.
    # Think of it as a "birthday" for the product.

    updated_at = models.DateTimeField(auto_now=True)
    # auto_now=True → Automatically updated to NOW every time
    # the product is SAVED (edited). Always shows the last modification.
    # Think of it as a "last seen" timestamp.
    #
    # auto_now_add vs auto_now:
    #   created_at (auto_now_add) = set ONCE at creation
    #   updated_at (auto_now)     = updated EVERY save

    class Meta:
        ordering = ['-created_at']
        # The minus sign '-' means DESCENDING order.
        # Newest products appear first — just like any online store.

        indexes = [
            models.Index(fields=['slug'], name='idx_product_slug'),
            models.Index(fields=['category', 'is_active'], name='idx_product_cat_active'),
            models.Index(fields=['-created_at'], name='idx_product_created'),
            models.Index(fields=['is_active'], name='idx_product_active'),
        ]
        # Why THESE indexes?
        #
        # idx_product_slug:
        #   Every product detail view: WHERE slug = 'iphone-15'
        #
        # idx_product_cat_active (COMPOSITE INDEX):
        #   Browsing by category: WHERE category_id = X AND is_active = True
        #   A composite index covers queries that filter on BOTH fields.
        #   One index, two filter conditions — efficient!
        #
        # idx_product_created:
        #   Default ordering uses created_at. Without an index,
        #   ordering 10,000 products = sorting 10,000 rows every request.
        #   With an index, the DB already has them pre-sorted.
        #
        # idx_product_active:
        #   Every product list query: WHERE is_active = True

    def save(self, *args, **kwargs):
        """Auto-generate slug from name, same pattern as Category."""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
