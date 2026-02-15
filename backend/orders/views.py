"""
orders/views.py - API Views for Order Processing

INTRODUCES: perform_create() — Auto-setting the user on creation.

When a customer creates an order, we don't want them to send their
user ID in the request body (that's a security risk — they could
pretend to be someone else!). Instead, we grab it from the auth token.
"""

from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from .models import Order
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Orders.

    PERMISSIONS: IsAuthenticated (not IsAuthenticatedOrReadOnly)
    Orders are PRIVATE — you must be logged in to see/create them.
    No anonymous browsing of orders!

    Each user only sees THEIR OWN orders, not everyone's.
    """

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    # IsAuthenticated = Must be logged in for ANY action (read or write).
    # Compare with products which used IsAuthenticatedOrReadOnly
    # (anyone can browse products, but orders are private).

    def get_queryset(self):
        """
        Return only the current user's orders.

        WITHOUT this: User A could see User B's orders (security hole!)
        WITH this:    Each user only sees their own orders.

        This is ROW-LEVEL SECURITY — filtering data by who's asking.
        """
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related('items__product')
        # self.request.user = the currently logged-in user.
        # SQL: SELECT * FROM orders WHERE user_id = <current_user>
        #
        # prefetch_related('items__product') — QUERY OPTIMIZATION!
        #
        # An Order has MANY items, and each item has a product.
        # Without prefetch_related:
        #   Query 1: SELECT * FROM orders (get 10 orders)
        #   Query 2-11: SELECT * FROM order_items WHERE order_id = ...
        #   Query 12-31: SELECT * FROM products WHERE id = ...
        #   Total: 31 queries for 10 orders! 😱
        #
        # With prefetch_related:
        #   Query 1: SELECT * FROM orders WHERE user_id = X
        #   Query 2: SELECT * FROM order_items WHERE order_id IN (...)
        #   Query 3: SELECT * FROM products WHERE id IN (...)
        #   Total: 3 queries! 🎉
        #
        # select_related vs prefetch_related:
        #   select_related:  for FK/OneToOne (does a SQL JOIN)
        #   prefetch_related: for reverse FK/ManyToMany (separate query + Python merge)
        #   Use select_related for "going forward" and prefetch for "going backward"

    def perform_create(self, serializer):
        """
        Auto-set the user when creating an order.

        perform_create() is a HOOK that DRF calls right before saving.
        We use it to inject the current user into the order.

            Frontend sends: { "shipping_address": "123 Main St" }
            We add:         user = request.user (from auth token)
            Saved to DB:    Order(user=john, shipping_address="123 Main St")

        WHY HERE and not in the serializer?
        Because the serializer shouldn't know about HTTP requests.
        The VIEW is the right place to access request.user.
        This follows Single Responsibility (SOLID's "S").
        """
        serializer.save(user=self.request.user)
