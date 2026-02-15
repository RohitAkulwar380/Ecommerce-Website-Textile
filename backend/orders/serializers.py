"""
orders/serializers.py - Serializers for Order Processing

This file introduces a new concept: NESTED WRITABLE SERIALIZERS.

When creating an order, the frontend sends:
    {
        "shipping_address": "123 Main St",
        "items": [
            { "product": "<uuid>", "quantity": 2, "price": "999.00" },
            { "product": "<uuid>", "quantity": 1, "price": "49.00" }
        ]
    }

A basic serializer can't handle creating Order + OrderItems in one request.
We override the create() method to handle both in a single API call.
"""

from rest_framework import serializers
from .models import Order, OrderItem
from products.serializers import ProductSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    """
    Serializer for OrderItem — one line item in an order.

    Two modes:
    - READING (GET): Shows full product details via nested serializer
    - WRITING (POST): Accepts just a product UUID + quantity + price
    """

    product_detail = ProductSerializer(source='product', read_only=True)
    # For READING: embed full product info (name, image, etc.)
    # Same pattern as ProductSerializer's category_detail.

    total = serializers.SerializerMethodField()
    # Computed field: quantity × price

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_detail', 'quantity', 'price', 'total']
        read_only_fields = ['id']

    def get_total(self, obj):
        """Return the line item total (quantity × price)."""
        return str(obj.get_total())
        # Convert Decimal to string for consistent JSON output.
        # DRF handles Decimal → string for model fields automatically,
        # but for SerializerMethodField we do it manually.


class OrderSerializer(serializers.ModelSerializer):
    """
    Serializer for Order — the complete order with nested items.

    KEY CONCEPT: Nested Writable Serializer
    When we POST an order, we want to create the Order AND its
    OrderItems in a SINGLE request. This requires overriding create().
    """

    items = OrderItemSerializer(many=True, read_only=True)
    # For READING: shows all items in the order.
    # many=True because an order has MULTIPLE items.
    # read_only=True because we handle writing in create() below.

    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True,
    )
    # Calls Order.get_status_display() to show "Pending" instead of "pending".
    # Django auto-creates get_<field>_display() for any field with choices.

    class Meta:
        model = Order
        fields = [
            'id', 'user', 'status', 'status_display',
            'total_amount', 'shipping_address',
            'items', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'user', 'total_amount', 'created_at', 'updated_at']
        # 'user' is read_only because it's set automatically from the
        # logged-in user (request.user), not from the request body.
        # 'total_amount' is calculated from items, not sent manually.
