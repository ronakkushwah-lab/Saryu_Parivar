from django.core.management.base import BaseCommand

from administration.models import CustomUser

DEFAULT_PASSWORD = 'Saryu@1234'


class Command(BaseCommand):
    help = f'Set password "{DEFAULT_PASSWORD}" for all existing users (skips unusable-password invitees unless --include-invitees).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--include-invitees',
            action='store_true',
            help='Also set the default password for users with unusable passwords (invited members).',
        )

    def handle(self, *args, **options):
        users = CustomUser.objects.all()
        updated = 0
        skipped = 0

        for user in users:
            if not options['include_invitees'] and not user.has_usable_password():
                # Keep first-time OTP flow for invited members who never set a password.
                skipped += 1
                continue
            user.set_password(DEFAULT_PASSWORD)
            user.save(update_fields=['password'])
            updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Default password set for {updated} user(s). Skipped {skipped} invitee(s) without a password.'
            )
        )
