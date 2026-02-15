"""
orders/urls.py - URL Routing for Order API
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OrderViewSet

router = DefaultRouter()
router.register('orders', OrderViewSet, basename='order')
# basename is REQUIRED here because OrderViewSet uses get_queryset()
# instead of queryset (DRF can't auto-detect the model name).
#
# Creates:
#   /api/orders/         → list user's orders / create new order
#   /api/orders/<uuid>/  → view / update specific order

urlpatterns = [
    path('', include(router.urls)),
]
