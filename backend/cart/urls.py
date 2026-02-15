"""
cart/urls.py - URL Routing for Cart API
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CartViewSet

router = DefaultRouter()
router.register('cart', CartViewSet, basename='cart')
# Because we use @action decorators, the router creates:
#   /api/cart/me/      → GET  (view my cart)
#   /api/cart/add/     → POST (add item to cart)
#   /api/cart/remove/  → POST (remove item from cart)
#   /api/cart/clear/   → POST (empty entire cart)

urlpatterns = [
    path('', include(router.urls)),
]
