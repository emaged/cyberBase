from django.apps import AppConfig


class FlawsConfig(AppConfig):
    name = 'flaws'

    def ready(self):
        # FLAW 5 FIX: enable authentication-event logging.
        # import flaws.signals
        pass
