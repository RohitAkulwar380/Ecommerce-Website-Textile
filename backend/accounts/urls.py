"""
accounts/urls.py - URL Routing for Authentication

JWT ENDPOINTS:
These are the heart of authentication. Here's the complete flow:

    ┌─────────────────────────────────────────────────────────┐
    │  1. REGISTER                                            │
    │  POST /api/auth/register/                               │
    │  Body: { username, email, password, password_confirm }  │
    │  Response: { id, username, email, ... }                 │
    │                                                         │
    │  2. LOGIN (Get Tokens)                                  │
    │  POST /api/auth/token/                                  │
    │  Body: { username, password }                           │
    │  Response: { access: "eyJ...", refresh: "eyJ..." }      │
    │                                                         │
    │  3. USE API (Send Access Token)                         │
    │  GET /api/cart/me/                                      │
    │  Header: Authorization: Bearer eyJ...                   │
    │  Response: { items: [...], total: "99.99" }             │
    │                                                         │
    │  4. REFRESH (When Access Token Expires)                 │
    │  POST /api/auth/token/refresh/                          │
    │  Body: { refresh: "eyJ..." }                            │
    │  Response: { access: "new-eyJ...",                      │
    │              refresh: "new-eyJ..." }                    │
    │                                                         │
    │  5. Eventually refresh token expires → Login again      │
    └─────────────────────────────────────────────────────────┘
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from .views import RegisterViewSet, ProfileViewSet
from .throttles import LoginRateThrottle

router = DefaultRouter()
router.register('register', RegisterViewSet, basename='register')
router.register('profile', ProfileViewSet, basename='profile')

# Apply login throttle to the token endpoint
# We override the default throttle_classes on the view to use our custom
# LoginRateThrottle (5 attempts/minute) instead of the global throttle.
ThrottledTokenView = TokenObtainPairView.as_view(
    throttle_classes=[LoginRateThrottle],
)

urlpatterns = [
    path('', include(router.urls)),

    path('token/', ThrottledTokenView, name='token_obtain_pair'),
    # POST /api/auth/token/
    # Send: { "username": "john", "password": "mypass123" }
    # Get:  { "access": "eyJ...", "refresh": "eyJ..." }
    # RATE LIMITED: 5 attempts per minute (brute force protection)

    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # POST /api/auth/token/refresh/
    # Send: { "refresh": "eyJ..." }
    # Get:  { "access": "new-eyJ...", "refresh": "new-eyJ..." }
    #
    # When the access token expires (30 min), the frontend sends the
    # refresh token here to get a fresh access token WITHOUT re-logging in.
]
