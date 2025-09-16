import logging
from functools import wraps

from django.db import DatabaseError
from rest_framework.exceptions import APIException

logger = logging.getLogger('django')


def handle_database_error(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except DatabaseError as e:
            logger.error('Database error in %s: %s', func.__name__, e)
            raise APIException('A database error occurred. Please try again later.')
    return wrapper
