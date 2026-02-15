"""
core/permissions.py - Custom Permission Classes

WHAT ARE PERMISSIONS?

Permissions control WHO can do WHAT on your API endpoints.
Think of them as bouncers at a club:

    "Are you on the list? Can you come in? Can you touch that?"

DRF has built-in permissions:
    - AllowAny:            Everyone can access (no bouncer)
    - IsAuthenticated:     Must be logged in
    - IsAdminUser:         Must be staff/admin
    - IsAuthenticatedOrReadOnly:  Logged in = full access, anonymous = read only

But we need a CUSTOM one:

    IsAdminOrReadOnly:
    - Admin/staff users → full CRUD (Create, Read, Update, Delete)
    - Everyone else     → Read only (can browse, can't modify)

WHY?
Without this, ANY logged-in user could:
    POST /api/products/  → Create fake products!
    DELETE /api/products/5/  → Delete someone else's product!

With IsAdminOrReadOnly:
    Admin:   POST, PUT, DELETE → ✅ Allowed
    Customer: GET             → ✅ Allowed
    Customer: POST, DELETE    → ❌ 403 Forbidden


SOLID PRINCIPLE: Single Responsibility
This file ONLY handles permissions. It doesn't know about products,
orders, or users. Any view can import and use these permissions.
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrReadOnly(BasePermission):
    """
    Custom permission:
    - Read access (GET, HEAD, OPTIONS) → allowed for everyone
    - Write access (POST, PUT, PATCH, DELETE) → admins/staff only

    HOW IT WORKS:
    DRF calls has_permission() before every request.
    If it returns True → proceed to the view.
    If it returns False → return 403 Forbidden.
    """

    def has_permission(self, request, view):
        # SAFE_METHODS = ('GET', 'HEAD', 'OPTIONS')
        # These are "read-only" methods — they don't change any data.
        #
        # request.method: The HTTP method of the current request.
        # request.user.is_staff: True if the user has admin privileges.

        if request.method in SAFE_METHODS:
            # It's a read request (GET) → allow everyone
            return True

        # It's a write request (POST, PUT, DELETE) → only allow staff
        return request.user and request.user.is_staff
