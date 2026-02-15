"""
accounts/views.py - API Views for User Accounts

INTRODUCES: Two different ViewSet types for different needs.

1. RegisterViewSet — Anyone can register (no auth needed)
2. ProfileViewSet  — View/update your own profile (auth required)
"""

from rest_framework import viewsets, status, mixins
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import action
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, RegisterSerializer

User = get_user_model()


class RegisterViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    """
    API endpoint for user registration.

    POST /api/auth/register/ — Create a new account

    WHAT ARE MIXINS?
    A mixin is a class that provides ONE specific behavior:
    - CreateModelMixin → adds create() action (POST)
    - ListModelMixin   → adds list() action (GET all)
    - RetrieveModelMixin → adds retrieve() action (GET one)
    - UpdateModelMixin → adds update() action (PUT/PATCH)
    - DestroyModelMixin → adds destroy() action (DELETE)

    ModelViewSet = ALL mixins combined (full CRUD).
    Here we only want CREATE — so we pick just CreateModelMixin.

    This follows the Interface Segregation Principle (SOLID's "I"):
    Don't expose actions you don't need.
    """

    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    # AllowAny = No authentication needed.
    # Anyone should be able to create an account — that's the point!


class ProfileViewSet(viewsets.GenericViewSet):
    """
    API endpoint for viewing/updating your own profile.

    GET   /api/auth/profile/me/ — View your profile
    PATCH /api/auth/profile/me/ — Update your profile
    """

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get', 'patch'])
    def me(self, request):
        """
        View or update the current user's profile.

        methods=['get', 'patch'] — This ONE endpoint handles BOTH:
        - GET  → return user data
        - PATCH → update user data (partial update)

        WHY 'me' instead of using the user's ID?
        Because the user shouldn't need to know their own UUID.
        '/api/auth/profile/me/' is more intuitive than
        '/api/auth/profile/a8098c1a-f86e-.../'
        """
        user = request.user

        if request.method == 'PATCH':
            serializer = self.get_serializer(
                user,
                data=request.data,
                partial=True,
                # partial=True → only update fields that are sent.
                # Without it, ALL fields would be required in the request.
                # PATCH = partial update, PUT = full update.
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)

        # GET request
        serializer = self.get_serializer(user)
        return Response(serializer.data)
