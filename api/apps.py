"""
App configuration for the API.
This class configures the api application within the Django project.
"""
from django.apps import AppConfig


class ApiConfig(AppConfig):
    """
    Configuration class for the api application.
    Sets the default auto field and application name for the tasks API.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'
