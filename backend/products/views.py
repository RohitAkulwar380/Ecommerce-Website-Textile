"""
products/views.py - API Request Handlers

WHAT IS A VIEW?
A view is a Python function (or class) that receives an HTTP request
and returns an HTTP response. It's the "controller" in MVC architecture.

    Browser/React                Django View               Database
    ────────────►  GET /api/products/  ────────────►  SELECT * FROM products
                                      ◄────────────  [rows]
    ◄────────────  JSON response      

THE EVOLUTION OF DJANGO VIEWS:
1. Function-based views (FBV): Manual, verbose, full control
2. Class-based views (CBV): Django's built-in, less boilerplate
3. DRF ViewSets: The most powerful — one class handles ALL CRUD operations

We use ViewSets because they follow DRY:

    WITHOUT ViewSets (you'd write 5 separate views):
        def product_list(request):     ...  # GET    /products/
        def product_create(request):   ...  # POST   /products/
        def product_detail(request):   ...  # GET    /products/<id>/
        def product_update(request):   ...  # PUT    /products/<id>/
        def product_delete(request):   ...  # DELETE /products/<id>/

    WITH ViewSets (one class does it all):
        class ProductViewSet(ModelViewSet):
            queryset = Product.objects.all()
            serializer_class = ProductSerializer
        # That's it! 3 lines = full CRUD API!
"""

from rest_framework import viewsets, filters
from core.permissions import IsAdminOrReadOnly
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Categories.

    ModelViewSet provides these actions automatically:
        GET    /api/categories/         → list()    → All categories
        POST   /api/categories/         → create()  → Create a category
        GET    /api/categories/<id>/    → retrieve() → One category
        PUT    /api/categories/<id>/    → update()  → Full update
        PATCH  /api/categories/<id>/    → partial_update() → Partial update
        DELETE /api/categories/<id>/    → destroy() → Delete

    All of this from just 3 lines of configuration below!
    """

    queryset = Category.objects.all()
    # QUERYSET: "Which records should this API return?"
    # Category.objects.all() → all categories in the database.
    #
    # .objects is Django's MODEL MANAGER — it's the gateway to the DB.
    # Think of it as: Category.objects = "the categories table"
    #   .all()    → SELECT * FROM products_category
    #   .filter() → SELECT * FROM products_category WHERE ...
    #   .get()    → SELECT * FROM products_category WHERE ... LIMIT 1

    serializer_class = CategorySerializer
    # SERIALIZER: "How should the data be formatted?"
    # This tells DRF to use our CategorySerializer to convert
    # Category objects ↔ JSON.

    permission_classes = [IsAdminOrReadOnly]
    # PERMISSIONS: Our custom permission class.
    #   - Anyone can READ (GET requests) — browse categories freely
    #   - Only ADMIN/STAFF can WRITE (POST, PUT, DELETE)
    #
    # IsAuthenticatedOrReadOnly would let ANY logged-in user create
    # categories — but a customer shouldn't do that!

    lookup_field = 'slug'
    # LOOKUP FIELD: "How to find a specific category?"
    # Default is 'pk' (primary key / UUID), but slugs are more readable:
    #   /api/categories/a8098c1a-f86e-11da.../  ← ugly UUID
    #   /api/categories/electronics/             ← readable slug
    # This tells DRF to look up categories by slug, not by id.


class ProductViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Products.

    Same as CategoryViewSet, but with extra features:
    - Filtering by category
    - Search
    - Only shows active products
    """

    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    # Same as Category — only admins can create/edit products.
    lookup_field = 'slug'

    # ──── Search & Filtering ───────────────────────────────────────

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # FILTER BACKENDS: Add search and ordering capabilities to the API.
    # These are DRF's built-in filters — no extra packages needed.

    search_fields = ['name', 'description']
    # SEARCH: Allow searching products by name or description.
    # Usage: GET /api/products/?search=iphone
    # This generates SQL: WHERE name ILIKE '%iphone%' OR description ILIKE '%iphone%'

    ordering_fields = ['price', 'created_at', 'name']
    # ORDERING: Allow sorting by these fields.
    # Usage: GET /api/products/?ordering=price        (cheapest first)
    #        GET /api/products/?ordering=-price       (most expensive first)
    #        GET /api/products/?ordering=-created_at  (newest first)

    ordering = ['-created_at']
    # DEFAULT ordering when no ?ordering= parameter is provided.

    # ──── Custom Queryset ──────────────────────────────────────────

    def get_queryset(self):
        """
        Override get_queryset() to add custom filtering logic.
        """
        # 1. Base Queryset
        if self.request.user.is_staff:
            # Admins can see EVERYTHING (even inactive products)
            queryset = Product.objects.all().select_related('category')
        else:
            # Public users only see ACTIVE products
            queryset = Product.objects.filter(is_active=True).select_related('category')

        # 2. Filter by Category
        category_slug = self.request.query_params.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        # 3. Filter by Flags (New Arrival / Best Seller)
        is_new_arrival = self.request.query_params.get('is_new_arrival')
        if is_new_arrival == 'true':
            queryset = queryset.filter(is_new_arrival=True)
            
        is_best_seller = self.request.query_params.get('is_best_seller')
        if is_best_seller == 'true':
            queryset = queryset.filter(is_best_seller=True)

        return queryset
