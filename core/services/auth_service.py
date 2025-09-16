# pylint: disable=W0718
"""
This module handles User authentication via JWT.
It includes error handling, validation, and logging to
ensure proper functionality of the authentication system.
"""
import logging

from django.middleware.csrf import get_token
from django.conf import settings
from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.exceptions import ValidationError, AuthenticationFailed
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken


logger = logging.getLogger('django')

User = get_user_model()


class Authentication:
    """
    Authentication class that encapsulates static methods for token creation
    and refresh token blacklisting.
    """

    @classmethod
    def handle_token_creation(cls, request, response):
        """
        Orchestrates token creation and setting tokens and CSRF cookies.
        """
        try:
            access_token, refresh_token = cls._extract_tokens(response)
            user = cls._get_user_from_refresh_token(refresh_token)
            cls._update_access_token_with_user_info(user, refresh_token)
            cls._update_response_with_token_expiry(response)
            cls._set_cookies(response, request, access_token, refresh_token)
        except ValidationError as e:
            return cls._handle_authentication_error(response, str(e), status.HTTP_401_UNAUTHORIZED)
        except Exception:
            return cls._handle_authentication_error(
                response,
                "An unexpected error occurred.",
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        return response

    @staticmethod
    def _extract_tokens(response):
        """
        Extracts the access and refresh tokens from the response.
        Raises an error if tokens are missing.
        """
        access_token = response.data.get('access')
        refresh_token = response.data.get('refresh')

        if not access_token or not refresh_token:
            raise AuthenticationFailed("Tokens were not found in the response.")

        return access_token, refresh_token

    @staticmethod
    def _get_user_from_refresh_token(refresh_token):
        """
        Retrieves the user associated with the given refresh token.
        """
        refresh = RefreshToken(refresh_token)
        user_id = refresh.payload.get('user_id')
        return User.objects.get(id=user_id)

    @staticmethod
    def _update_access_token_with_user_info(user, refresh_token):
        """
        Updates the access token with user-related information like staff status.
        """
        refresh = RefreshToken(refresh_token)
        access_token = refresh.access_token
        access_token['is_staff'] = user.is_staff

    @classmethod
    def _update_response_with_token_expiry(cls, response):
        """
        Updates the response body to include token expiry times.
        """
        access_token_lifetime = cls._get_token_lifetime('ACCESS_TOKEN_LIFETIME')
        refresh_token_lifetime = cls._get_token_lifetime('REFRESH_TOKEN_LIFETIME')

        response.data = {
            'access_token_expires_in': int(access_token_lifetime),
            'refresh_token_expires_in': int(refresh_token_lifetime),
        }

    @staticmethod
    def _get_token_lifetime(lifetime_key):
        """
        Retrieves token lifetime from settings.
        """
        return settings.SIMPLE_JWT[lifetime_key].total_seconds()

    @staticmethod
    def _set_cookies(response, request, access_token, refresh_token):
        """
        Sets the JWT tokens and CSRF token in the response cookies.
        """
        response.set_cookie(
            key='access_token',
            value=access_token,
            httponly=settings.JWT_COOKIE_HTTPONLY,
            secure=settings.JWT_COOKIE_SECURE,
            samesite=settings.JWT_COOKIE_SAMESITE,
        )
        response.set_cookie(
            key='refresh_token',
            value=refresh_token,
            httponly=settings.JWT_COOKIE_HTTPONLY,
            secure=settings.JWT_COOKIE_SECURE,
            samesite=settings.JWT_COOKIE_SAMESITE,
        )
        csrf_token = get_token(request)
        response.set_cookie(
            key='csrftoken',
            value=csrf_token,
            httponly=settings.CSRF_COOKIE_HTTPONLY,
            secure=settings.CSRF_COOKIE_SECURE,
            samesite=settings.CSRF_COOKIE_SAMESITE,
        )

    @staticmethod
    def _handle_authentication_error(response, message, status_code):
        """
        Handles errors by logging and returning a standardized error response.
        """
        logger.error(message)
        return Response({"detail": message}, status=status_code)

    @staticmethod
    def logout_user(request):
        """
        Logs the user out by blacklisting the refresh token and clearing cookies.
        This method retrieves the refresh token from the request cookies, blacklists
        it, and clears the access_token, refresh_token, and csrftoken cookies.
        Args:
            request (HttpRequest): The incoming HTTP request containing cookies.
        Returns:
            Response: A success response upon successful logout or an error response
                      if there are issues with the token or an unexpected error occurs.
        Raises:
            TokenError: If there is an issue with token blacklisting.
            Exception: For any unexpected errors during the logout process.
        """
        try:
            refresh_token = request.COOKIES.get('refresh_token')
            if not refresh_token:
                logger.error("Error extracting refresh_token from cookies")
                return Response(
                    {"detail": "Refresh token not found."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            token = RefreshToken(refresh_token)
            token.blacklist()

            response = Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)

            # Delete the cookies including access_token, refresh_token, and csrftoken
            response.delete_cookie('access_token')
            response.delete_cookie('refresh_token')
            response.delete_cookie('csrftoken')

            return response
        except TokenError as e:
            logger.error("Token error: %s", e)
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error("Unexpected error: %s", e)
            return Response(
                {"detail": "An unexpected error occurred."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
