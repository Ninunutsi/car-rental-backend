"""
This module defines custom authentication views for token generation and logout functionality.
It uses JWT token-based authentication, with custom handling for token creation and user logout.
"""
import logging

from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.views import APIView
from .services import Authentication

logger = logging.getLogger('django')


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Handles user login by generating JWT access and refresh tokens.
    Inherits from TokenObtainPairView and customizes the token creation process.
    """
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        return Authentication.handle_token_creation(request, response)


class CustomTokenRefreshView(TokenRefreshView):
    """
    Handles JWT token refresh to provide a new access token.
    Inherits from TokenRefreshView and customizes the token creation process.
    """
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        return Authentication.handle_token_creation(request, response)


class LogoutView(APIView):
    """
    Handles user logout by invalidating the user's token.
    Requires authentication and admin privileges.
    """
    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, *args, **kwargs):
        """
        Handles user logout by calling logout_user() function from service.py.
        """
        return Authentication.logout_user(request)
