"""
pagination.py
Provides a custom pagination class for paginating API responses with standard
page size and configurable maximum page size.
"""
from rest_framework.pagination import PageNumberPagination


class DefaultPagination(PageNumberPagination):
    """
    A pagination class that sets the default page size to 10 and allows clients
    to adjust the page size via the 'page_size' query parameter, with a maximum
    limit of 100 items per page.
    """
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100
