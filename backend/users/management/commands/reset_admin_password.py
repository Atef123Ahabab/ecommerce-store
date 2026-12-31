from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    help = "Reset ALL user passwords to 12345 for demonstration"

    def handle(self, *args, **options):
        U = get_user_model()
        count = 0
        for u in U.objects.all():
            u.set_password("12345")
            u.save()
            count += 1
        self.stdout.write(self.style.SUCCESS(f"Reset {count} user passwords to 12345"))
