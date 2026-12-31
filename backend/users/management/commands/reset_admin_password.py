from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    def handle(self, *args, **options):
        U = get_user_model()
        u, _ = U.objects.get_or_create(username="atefahabab")
        u.set_password("admin12345")
        u.is_staff = True
        u.is_superuser = True
        u.save()
        self.stdout.write("PROD admin password reset OK")
