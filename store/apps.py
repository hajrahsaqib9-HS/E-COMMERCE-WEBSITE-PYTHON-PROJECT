"""Configuration for the store app."""
from django.apps import AppConfig
class StoreConfig(AppConfig):
    """Store application configuration."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'store'
