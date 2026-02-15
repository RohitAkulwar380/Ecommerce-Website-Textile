"""
accounts/serializers.py - User Serializers

IMPORTANT SECURITY CONCEPT: Never expose the password in API responses.

Serializers control exactly what data goes IN and what comes OUT.
For users, we need TWO serializers:
1. UserSerializer     — for VIEWING user data (excludes password)
2. RegisterSerializer — for CREATING new users (accepts password, hashes it)
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()
# get_user_model() is the function-version of settings.AUTH_USER_MODEL.
# It returns the actual MODEL CLASS (not a string).
# Use this in Python code, use settings.AUTH_USER_MODEL in model definitions.


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for READING user data.

    Used when viewing a user profile. Excludes password entirely —
    it shouldn't even appear in the JSON response.
    """

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'phone', 'address', 'is_staff']
        read_only_fields = ['id', 'username', 'is_staff']
        # username is read_only because changing usernames can break things
        # (URLs, mentions, references). If you want to allow it, remove this.


class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for user REGISTRATION (sign up).

    This is separate from UserSerializer because registration
    needs special handling:
    1. Accept password (but DON'T return it in responses)
    2. Hash the password before saving (never store plain text!)
    3. Validate password confirmation
    """

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        # write_only=True → Accept in input, NEVER include in output.
        # This is the opposite of read_only.
        #
        #   read_only  = show in GET responses, ignore in POST/PUT
        #   write_only = accept in POST/PUT, hide in GET responses
        #
        # The password should NEVER appear in any API response.
    )

    password_confirm = serializers.CharField(write_only=True)
    # Not a model field — just for validation.

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'password_confirm',
                  'first_name', 'last_name', 'phone', 'address']
        read_only_fields = ['id']

    def validate(self, attrs):
        """
        Custom validation: ensure passwords match.

        validate() is called after individual field validations pass.
        It receives ALL fields as a dict, so we can compare them.

        DRF validation order:
        1. Field-level validation (max_length, required, etc.)
        2. validate_<fieldname>() for individual fields
        3. validate() for cross-field validation ← we use this
        """
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': 'Passwords do not match.'
            })
        return attrs

    def create(self, validated_data):
        """
        Create a new user with a HASHED password.

        WHY OVERRIDE create()?
        The default create() would do:
            User.objects.create(**validated_data)
        This stores the password as PLAIN TEXT in the database! 😱

        We use create_user() instead, which HASHES the password:
            "mypassword123" → "pbkdf2_sha256$…" (irreversible hash)
        """
        validated_data.pop('password_confirm')
        # Remove password_confirm — it's not a model field.

        password = validated_data.pop('password')
        # Remove password from the dict — we'll set it separately.

        user = User.objects.create_user(**validated_data)
        # create_user() is a special method on Django's UserManager.
        # It handles password hashing automatically.

        user.set_password(password)
        # set_password() hashes the password and saves it.
        user.save()

        return user
