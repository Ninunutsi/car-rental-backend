"""
App configuration for the core app.
This class configures the api application within the Django project.
"""
from django.apps import AppConfig


class CoreConfig(AppConfig):
    """
    Configuration class for the core application.
    Sets the default auto field and application name for the tasks API.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
