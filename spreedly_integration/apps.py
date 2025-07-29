from django.apps import AppConfig


class SpreedlyIntegrationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'spreedly_integration'
    verbose_name = "Spreedly Integration"
    verbose_name_plural = "Spreedly Integrations"

    def ready(self):
        import spreedly_integration.signals
