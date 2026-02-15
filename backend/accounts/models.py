"""
accounts/models.py - Custom User Model

WHY A CUSTOM USER MODEL?
Django has a built-in User model with fields like username, email, password.
But what if we need extra fields (phone, address) for our e-commerce site?

Django docs say: "If you're starting a new project, it's highly recommended
to set up a custom user model." Doing it later is extremely difficult.

HOW IT WORKS:
- AbstractUser is Django's built-in User model (username, email, password, etc.)
- We EXTEND it (inherit from it) to add our own fields
- This way we get all of Django's auth features FOR FREE (login, logout,
  password hashing, permissions) + our custom fields
- This follows the Open/Closed Principle (SOLID's "O"):
  We EXTEND the behavior without MODIFYING Django's source code
"""

import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser


class CustomUser(AbstractUser):
    """
    Custom User model extending Django's AbstractUser.

    NOTE: We can't inherit from BaseModel here because AbstractUser
    already inherits from models.Model (and defines its own 'id').
    So we add the UUID field directly. This is the ONE exception
    to our BaseModel pattern — Django's auth system requires it.

    INHERITED FIELDS (from AbstractUser - we get these for free):
    - username, email, password, first_name, last_name
    - is_active, is_staff, is_superuser
    - date_joined, last_login

    CUSTOM FIELDS (added by us for e-commerce):
    """

    # ──── UUID Primary Key ─────────────────────────────────────────────

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        # Same as BaseModel, but defined directly since we can't
        # inherit from both AbstractUser and BaseModel.
    )

    # ──── Our Custom Fields ────────────────────────────────────────────

    phone = models.CharField(
        max_length=15,        # Phone numbers are max ~15 digits internationally
        blank=True,           # blank=True  → The FORM field is optional (user doesn't HAVE to fill it)
        null=True,            # null=True   → The DATABASE column allows NULL (empty value in DB)
        # Why both? blank = form validation, null = database level. They solve different problems.
    )

    address = models.TextField(
        blank=True,           # Optional field
        null=True,
        # TextField vs CharField:
        # CharField = single line, requires max_length (e.g., name, email)
        # TextField = multi-line, no max_length needed (e.g., address, description)
    )

    # ──── The __str__ Method ───────────────────────────────────────────

    def __str__(self):
        """
        What gets displayed when you print a User object or see it in the admin panel.

        Without this: you'd see "CustomUser object (1)" — not very helpful!
        With this:    you see "john_doe" — much better.

        This is called a "dunder method" (double underscore method).
        Python calls it automatically whenever it needs a string representation.
        """
        return self.username
