"""
core/urls.py - Main URL Configuration (the "table of contents")

This is the ENTRY POINT for all URLs in the project.
When Django receives a request, it starts HERE and follows includes.

URL HIERARCHY:
    core/urls.py                      ← You are here
    ├── admin/           → Django Admin
    └── api/             → REST API
        ├── products/urls.py
        │   ├── categories/  → CategoryViewSet
        │   └── products/    → ProductViewSet
        ├── orders/urls.py
        │   └── orders/      → OrderViewSet
        ├── cart/urls.py
        │   └── cart/        → CartViewSet (me/add/remove/clear)
        └── accounts/urls.py
            ├── register/    → RegisterViewSet
            ├── profile/     → ProfileViewSet
            ├── token/       → JWT Login
            └── token/refresh/ → JWT Refresh
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    # Django's built-in admin panel at http://localhost:8000/admin/

    path('api/', include('products.urls')),
    # Products API:
    #   /api/categories/    → list/create categories
    #   /api/products/      → list/create products

    path('api/', include('orders.urls')),
    # Orders API:
    #   /api/orders/        → list/create orders

    path('api/', include('cart.urls')),
    # Cart API:
    #   /api/cart/me/       → view my cart
    #   /api/cart/add/      → add item to cart
    #   /api/cart/remove/   → remove item from cart
    #   /api/cart/clear/    → empty entire cart

    path('api/auth/', include('accounts.urls')),
    # Accounts API (under /api/auth/ for clarity):
    #   /api/auth/register/     → create account
    #   /api/auth/profile/me/   → view/update profile
    #   /api/auth/token/        → login (get JWT tokens)
    #   /api/auth/token/refresh/ → refresh expired access token
]


# ──── Serve Media Files in Development ─────────────────────────────
#
# In development (DEBUG=True), Django doesn't serve media files by default.
# We add URL patterns to serve them from MEDIA_ROOT.
#
# HOW THIS WORKS:
#   static(MEDIA_URL, document_root=MEDIA_ROOT) creates a URL pattern:
#   /media/<path>  →  serve file from /app/media/<path>
#
# Example:
#   Request:  GET /media/products/iphone.jpg
#   Django:   Opens /app/media/products/iphone.jpg and streams it back
#
# IN PRODUCTION: This block is SKIPPED (DEBUG=False).
# A web server like nginx or a CDN serves media files instead.
# Django should NOT serve files in production (too slow).

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
