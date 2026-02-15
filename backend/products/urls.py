"""
products/urls.py - URL Routing for Product API

WHAT IS A URL ROUTE?
It maps a URL pattern to a view (request handler).

    URL Pattern              →  View                →  Action
    GET /api/products/       →  ProductViewSet      →  list all products
    GET /api/products/iphone →  ProductViewSet      →  get one product (by slug)

DRF ROUTERS:
With regular Django, you'd write each URL pattern manually:
    path('products/', ProductListView.as_view()),
    path('products/<slug>/', ProductDetailView.as_view()),
    path('products/<slug>/update/', ProductUpdateView.as_view()),
    ...

DRF Routers AUTO-GENERATE all these URLs from a ViewSet:
    router.register('products', ProductViewSet)
    # This ONE line creates ALL the URLs above!

This is the DRY principle again — ViewSets + Routers = minimal code.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet, ProductViewSet


# ──── Router Setup ─────────────────────────────────────────────

router = DefaultRouter()
# DefaultRouter auto-generates URLs for registered ViewSets.
# It also creates an API ROOT page at /api/ that lists all
# available endpoints — very handy for exploration!

router.register('categories', CategoryViewSet, basename='category')
router.register('products', ProductViewSet, basename='product')
# register(prefix, viewset, basename)
#   prefix:   URL prefix ('products' → /api/products/)
#   viewset:  Which ViewSet handles these URLs
#   basename: Used for URL naming (e.g., 'product-list', 'product-detail')
#             Needed when ViewSet uses get_queryset() instead of queryset

# This creates these URLs:
#   /api/categories/                → CategoryViewSet (list / create)
#   /api/categories/<slug>/         → CategoryViewSet (retrieve / update / delete)
#   /api/products/                  → ProductViewSet  (list / create)
#   /api/products/<slug>/           → ProductViewSet  (retrieve / update / delete)


# ──── URL Patterns ─────────────────────────────────────────────

urlpatterns = [
    path('', include(router.urls)),
    # include(router.urls) injects all the auto-generated URLs.
    # The empty string '' means "no extra prefix here" — the prefix
    # is added in the main core/urls.py file.
]
