from decouple import config
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Create initial admin user'

    def handle(self, *args, **options):
        username = config('ADMIN_USERNAME', default='admin')
        email = config('ADMIN_EMAIL', default='admin@example.com')
        password = config('ADMIN_PASSWORD', default='')
        if not password or password in {'ChangeMe123!', 'replace-with-a-unique-strong-password'}:
            raise CommandError('Set a unique strong ADMIN_PASSWORD in the environment before creating the admin user.')

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f'User "{username}" already exists.'))
            return

        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
            must_change_password=True,
            is_staff=True,
            is_superuser=True,
        )

        self.stdout.write(self.style.SUCCESS(
            f'Successfully created admin user: {username}\n'
            f'Email: {email}\n'
            f'MUST CHANGE PASSWORD ON FIRST LOGIN!'
        ))
