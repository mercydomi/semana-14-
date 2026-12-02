from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection


class Command(BaseCommand):
    help = 'Run migrations while holding a PostgreSQL advisory lock.'
    lock_key = 706453218472

    def handle(self, *args, **options):
        if connection.vendor != 'postgresql':
            raise CommandError('migrate_locked requires PostgreSQL.')
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_advisory_lock(%s)', [self.lock_key])
        try:
            call_command('migrate', interactive=False, verbosity=options['verbosity'])
        finally:
            with connection.cursor() as cursor:
                cursor.execute('SELECT pg_advisory_unlock(%s)', [self.lock_key])
