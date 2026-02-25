from django.core.management.base import BaseCommand
from django.contrib.sessions.models import Session

class Command(BaseCommand):
    help = 'Clear all sessions to fix CSRF token issues'

    def handle(self, *args, **kwargs):
        count = Session.objects.all().count()
        Session.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f'Successfully cleared {count} sessions'))
        self.stdout.write(self.style.SUCCESS('All users will need to login again'))
        self.stdout.write(self.style.WARNING('Please clear your browser cache or use incognito mode'))
