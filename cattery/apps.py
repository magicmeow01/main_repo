from django.apps import AppConfig


class CatteryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cattery'
    verbose_name = 'Magic Meow'

    def ready(self) -> None:
        from . import signals  # noqa: F401
