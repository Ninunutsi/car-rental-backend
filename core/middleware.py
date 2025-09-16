# pylint: disable=W0718
"""
Custom Middleware to handle access and refresh tokens from cookies
"""
import logging
import json
from django.utils.deprecation import MiddlewareMixin


class JWTAuthCookieMiddleware(MiddlewareMixin):
    """
    Custom Middleware to handle JWT authentication via cookies.
    This middleware checks for access and refresh tokens in cookies and adds them
    to the Authorization header for JWT-based authentication. It also modifies
    requests to the JWT refresh endpoint to include the refresh token from cookies.
    """
    def __init__(self, get_response=None):
        super().__init__(get_response)
        self.logger = logging.getLogger('django')
        self.exempt_paths = [
            '/auth/jwt/refresh/',
            '/auth/jwt/create/',
            '/auth/token/login/'
        ]

    def __call__(self, request):
        if request.path not in self.exempt_paths:
            self._set_access_token(request)

        if request.path == '/auth/jwt/refresh/' and request.method == 'POST':
            self._handle_refresh_token(request)

        response = self.get_response(request)
        return response

    def _set_access_token(self, request):
        """
        Sets the Authorization header using the access token from cookies
        if it's not already present in the request headers.
        """
        auth_header = request.headers.get('Authorization', '')

        if auth_header.startswith('Token '):
            return
        
        access_token = request.COOKIES.get('access_token')
        if access_token:
            request.META['HTTP_AUTHORIZATION'] = f'Bearer {access_token}'
        else:
            scheme = auth_header.split()[0] if auth_header else 'None'
            self.logger.error(
                'Invalid Authorization header or no access token in cookies (detected: %s);', scheme
            )

    def _handle_refresh_token(self, request):
        """
        Modifies the request body to include the refresh token from cookies
        when accessing the JWT refresh endpoint.
        """
        refresh_token = request.COOKIES.get('refresh_token')
        if refresh_token:
            try:
                body = json.loads(request.body.decode('utf-8')) if request.body else {}
            except (json.JSONDecodeError, UnicodeDecodeError):
                self.logger.error('Invalid JSON in request body or decoding issue.')
                body = {}

            body['refresh'] = refresh_token
            request._body = json.dumps(body).encode('utf-8')
            request.META['CONTENT_TYPE'] = 'application/json'
        else:
            self.logger.error('No refresh token found in cookies.')
