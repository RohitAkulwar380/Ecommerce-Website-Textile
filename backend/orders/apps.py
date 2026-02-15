from django.apps import AppConfig


class OrdersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'orders'

    def ready(self):
        """
        The ready() method is called once when Django starts up.

        This is WHERE you import signals. Why not at the top of the file?
        Because at module load time, models might not be ready yet.
        ready() guarantees all models are loaded and the app is fully set up.

        IMPORTANT: If you create signals but forget this line,
        they will NEVER fire! This is a common Django gotcha.
        """
        import orders.signals  # noqa: F401
        # noqa: F401 tells linters: "Yes, this import has no visible use,
        # but it's needed to register the signal handlers."

