"""
core/base_models.py - Shared Abstract Base Model

THE DRY PROBLEM:
If we add a UUID field to every model separately, we'd repeat the same
3 lines of code in Category, Product, Order, OrderItem, Cart, CartItem...

THE DRY SOLUTION:
Create ONE abstract base model with the UUID field, and have ALL our
models inherit from it.

WHAT IS AN ABSTRACT MODEL?
    class Meta:
        abstract = True

This tells Django: "Don't create a database table for this model.
It's just a TEMPLATE that other models inherit fields from."

    BaseModel (abstract — NO table)
        ├── Category     (HAS a table, inherits UUID from BaseModel)
        ├── Product      (HAS a table, inherits UUID from BaseModel)
        ├── Order        (HAS a table, inherits UUID from BaseModel)
        ├── OrderItem    (HAS a table, inherits UUID from BaseModel)
        ├── Cart         (HAS a table, inherits UUID from BaseModel)
        └── CartItem     (HAS a table, inherits UUID from BaseModel)

One definition → shared by all. That's DRY.
"""

import uuid
from django.db import models


class BaseModel(models.Model):
    """
    Abstract base model that gives every model a UUID primary key.

    WHY UUID INSTEAD OF AUTO-INCREMENT (1, 2, 3...)?

    1. SECURITY:
       Auto-increment: /api/products/1, /api/products/2  ← Easy to guess!
       UUID: /api/products/a8098c1a-f86e-...             ← Impossible to guess

    2. SCALABILITY:
       If you have two databases and merge them, auto-increment IDs
       will collide (both have product #1). UUIDs never collide.

    3. PRIVACY:
       Auto-increment leaks business info: if the latest order is #5000,
       competitors know you've had ~5000 orders. UUID reveals nothing.

    TRADE-OFFS:
    - UUIDs use more storage (16 bytes vs 4-8 bytes for integers)
    - Slightly slower for database joins (longer comparisons)
    - Less human-readable ("Order a8098c..." vs "Order #42")
    For most applications, the security benefits outweigh these costs.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        # primary_key=True → Replaces Django's auto-generated integer ID
        # default=uuid.uuid4 → Auto-generates a unique UUID on creation
        #   NOTE: uuid.uuid4 (no parentheses!) — we pass the FUNCTION,
        #   not the RESULT. Django calls it each time a new object is created.
        #   uuid.uuid4()  ← WRONG: same UUID for every object!
        #   uuid.uuid4    ← RIGHT: generates a new UUID each time
        # editable=False → Can't be changed in forms/admin
    )

    class Meta:
        abstract = True
        # CRITICAL: Without this, Django would create a 'core_basemodel'
        # table in the database. With abstract=True, no table is created —
        # the fields are just copied into each child model's table.
