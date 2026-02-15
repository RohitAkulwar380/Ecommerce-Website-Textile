"""
accounts/admin.py - Register CustomUser in Django Admin

WHY THIS FILE?
Django's admin panel (localhost:8000/admin) is a powerful built-in tool
that lets you view, create, edit, and delete database records through
a web interface — no code needed.

But Django doesn't automatically show your models in the admin.
You must REGISTER each model here to make it visible.

HOW IT WORKS:
- UserAdmin is Django's built-in admin configuration for the User model
  (it knows how to display password fields, permissions, etc.)
- We extend it with UserAdmin to inherit all that smart behavior
- Then we customize which fields appear in the admin interface
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


class CustomUserAdmin(UserAdmin):
    """
    Customize how our CustomUser appears in the admin panel.

    We inherit from UserAdmin (not plain ModelAdmin) because:
    - It handles password hashing correctly
    - It provides the "change password" link
    - It groups fields into logical sections

    'fieldsets' controls what you see when EDITING an existing user.
    'add_fieldsets' controls what you see when CREATING a new user.
    """

    # ──── What columns appear in the USER LIST page ────────────────
    list_display = ('username', 'email', 'phone', 'is_staff', 'is_active')
    #                 ↑ These show as columns in the admin user list table

    # ──── What fields you can SEARCH by ────────────────────────────
    search_fields = ('username', 'email', 'phone')
    #                 ↑ Adds a search bar that searches these fields

    # ──── What fields you can FILTER by (sidebar) ──────────────────
    list_filter = ('is_staff', 'is_active')
    #               ↑ Adds filter buttons in the sidebar

    # ──── Fields shown when EDITING an existing user ───────────────
    # UserAdmin.fieldsets is Django's default layout: username, password,
    # personal info, permissions, dates. We ADD our custom fields to it.
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {  # Section title shown in the admin form
            'fields': ('phone', 'address'),
        }),
    )

    # ──── Fields shown when CREATING a new user ────────────────────
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': ('phone', 'address'),
        }),
    )


# Register the model with its admin configuration
# This line says: "Show CustomUser in the admin, using CustomUserAdmin's layout"
admin.site.register(CustomUser, CustomUserAdmin)
