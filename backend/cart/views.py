"""
cart/views.py - API Views for Shopping Cart

INTRODUCES: Custom Actions with @action decorator

A ViewSet gives us standard CRUD (list, create, retrieve, update, delete).
But a cart needs CUSTOM actions too:
    - "Add to cart" (not just create a cart — add an ITEM to it)
    - "Clear cart" (remove all items at once)

The @action decorator lets us add custom endpoints to a ViewSet.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from products.models import Product
from .models import Cart, CartItem
from .serializers import CartSerializer, AddToCartSerializer


class CartViewSet(viewsets.GenericViewSet):
    """
    API endpoint for Shopping Cart.

    WHY GenericViewSet instead of ModelViewSet?
    ModelViewSet gives us list/create/retrieve/update/delete.
    But a cart doesn't need all of those:
    - We don't "list" carts (each user has exactly ONE)
    - We don't "create" carts manually (auto-created on first add)
    - We don't "delete" carts (we "clear" them instead)

    GenericViewSet gives us the BASE (routing, permissions, etc.)
    and we define ONLY the actions we need. Less is more!
    """

    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        """
        Get or create the cart for the current user.

        get_or_create() is a Django ORM method that:
        1. Tries to GET the object matching the filter
        2. If it doesn't exist, CREATES it
        Returns a tuple: (object, was_created)

        This means carts are created LAZILY — not when the user
        signs up, but when they first try to use their cart.
        """
        cart, created = Cart.objects.prefetch_related(
            'items__product'
        ).get_or_create(user=self.request.user)
        # prefetch_related loads all cart items AND their products
        # in just 2 extra queries instead of N+1.
        return cart

    # ──── View My Cart ─────────────────────────────────────────────

    @action(detail=False, methods=['get'])
    def me(self, request):
        """
        GET /api/cart/me/ — View my cart

        @action is a DECORATOR that creates a custom endpoint.

        Parameters:
            detail=False → Not attached to a specific ID
                          URL: /api/cart/me/  (not /api/cart/<id>/me/)
            detail=True  → Attached to a specific ID
                          URL: /api/cart/<id>/something/

            methods=['get'] → Only responds to GET requests

        The endpoint name comes from the method name: 'me' → /api/cart/me/
        """
        cart = self.get_object()
        serializer = self.get_serializer(cart)
        return Response(serializer.data)

    # ──── Add Item to Cart ─────────────────────────────────────────

    @action(detail=False, methods=['post'])
    def add(self, request):
        """
        POST /api/cart/add/ — Add a product to my cart

        Request body: { "product": "<uuid>", "quantity": 1 }

        SMART BEHAVIOR:
        - If product is NOT in cart → create new CartItem
        - If product IS already in cart → increment quantity
        This prevents duplicate cart entries (enforced by unique_together too).
        """
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # is_valid() runs validation (is product a valid UUID? is quantity >= 1?)
        # raise_exception=True automatically returns a 400 error if invalid.

        product_id = serializer.validated_data['product']
        quantity = serializer.validated_data['quantity']

        # Verify the product exists and is active
        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            return Response(
                {'error': 'Product not found or is inactive.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        cart = self.get_object()

        # Add or update the cart item
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity},
            # defaults = values to use ONLY when CREATING (not when getting)
            # If the item exists, defaults is ignored.
        )

        if not created:
            # Item already existed → increment quantity
            cart_item.quantity += quantity
            cart_item.save()

        # Return the updated cart
        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data, status=status.HTTP_200_OK)

    # ──── Remove Item from Cart ────────────────────────────────────

    @action(detail=False, methods=['post'])
    def remove(self, request):
        """
        POST /api/cart/remove/ — Remove a product from my cart

        Request body: { "product": "<uuid>" }
        """
        product_id = request.data.get('product')
        if not product_id:
            return Response(
                {'error': 'Product ID is required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart = self.get_object()

        try:
            cart_item = CartItem.objects.get(cart=cart, product_id=product_id)
            cart_item.delete()
        except CartItem.DoesNotExist:
            return Response(
                {'error': 'Item not in cart.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data)

    # ──── Clear Entire Cart ────────────────────────────────────────

    @action(detail=False, methods=['post'])
    def clear(self, request):
        """
        POST /api/cart/clear/ — Remove ALL items from my cart

        Used after checkout to empty the cart.
        """
        cart = self.get_object()
        cart.items.all().delete()
        # cart.items.all() → all CartItems in this cart
        # .delete() → delete them all in one SQL query (efficient!)

        cart_serializer = CartSerializer(cart)
        return Response(cart_serializer.data)
