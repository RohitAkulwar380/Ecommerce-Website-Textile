"""
cart/serializers.py - Serializers for Shopping Cart

This demonstrates how to handle ADD/UPDATE logic in a serializer.
When adding to cart, we don't want duplicate entries — if the product
is already in the cart, we INCREMENT the quantity instead.
"""

from rest_framework import serializers
from .models import Cart, CartItem
from products.serializers import ProductSerializer


class CartItemSerializer(serializers.ModelSerializer):
    """
    Serializer for CartItem — one product in the cart.

    Note: Unlike OrderItem, we DON'T store price.
    The subtotal is computed from the LIVE product price.
    """

    product_detail = ProductSerializer(source='product', read_only=True)
    # Nested product info for display (name, image, price, etc.)

    subtotal = serializers.SerializerMethodField()
    # Computed: product.price × quantity

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_detail', 'quantity', 'subtotal']
        read_only_fields = ['id']

    def get_subtotal(self, obj):
        """Calculate subtotal using the live product price."""
        return str(obj.get_subtotal())


class CartSerializer(serializers.ModelSerializer):
    """
    Serializer for Cart — the complete shopping cart.

    Shows all items with their details and computed totals.
    """

    items = CartItemSerializer(many=True, read_only=True)
    # All items in the cart

    total = serializers.SerializerMethodField()
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'items', 'total', 'item_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_total(self, obj):
        """Cart total (sum of all item subtotals)."""
        return str(obj.get_total())

    def get_item_count(self, obj):
        """Total number of items in the cart."""
        return obj.get_item_count()


class AddToCartSerializer(serializers.Serializer):
    """
    Serializer for the "Add to Cart" action.

    WHY A SEPARATE SERIALIZER?
    This isn't tied to a model — it's a custom action that takes
    a product UUID and quantity, and either:
    - Creates a new CartItem, OR
    - Increments the quantity of an existing CartItem

    Using serializers.Serializer (not ModelSerializer) because
    we're not directly creating/updating a model — we have custom logic.
    """

    product = serializers.UUIDField()
    # The UUID of the product to add.

    quantity = serializers.IntegerField(default=1, min_value=1)
    # How many to add. min_value=1 prevents adding 0 or negative items.
    # This is VALIDATION — DRF checks this before our code runs.
