from django.apps import AppConfig


class LegacyConfig(AppConfig):
    """Historical migrations only; do not add application code here."""
    name = 'apps.legacy'
    label = 'EIS'
    verbose_name = 'История миграций EIS'
    default_auto_field = 'django.db.models.BigAutoField'
