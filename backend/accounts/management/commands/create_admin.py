"""Management command that creates an admin, or promotes an existing user."""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email

User = get_user_model()


class Command(BaseCommand):
    help = (
        "Create an admin (is_staff) user, or promote an existing user. "
        "A password is required only when creating a new user."
    )

    def add_arguments(self, parser):
        parser.add_argument("--email", help="Email address of the admin.")
        parser.add_argument("--password", help="Password for a new admin.")

    def handle(self, *args, **options):
        email = (options.get("email") or "").strip().lower()
        if not email:
            raise CommandError("An email address is required (--email).")
        self._check_email(email)

        existing = User.objects.filter(email__iexact=email).first()
        if existing:
            self._promote(existing)
        else:
            self._create(email, options.get("password"))

    @staticmethod
    def _check_email(email):
        try:
            validate_email(email)
        except ValidationError:
            raise CommandError(f"Invalid email address: {email}")

    def _promote(self, user):
        user.is_staff = True
        user.save(update_fields=["is_staff"])
        self.stdout.write(self.style.SUCCESS(f"{user.email} is now an admin."))

    def _create(self, email, password):
        if not password:
            raise CommandError("A password is required to create a new admin (--password).")
        try:
            validate_password(password)
        except ValidationError as error:
            raise CommandError("Invalid password: " + " ".join(error.messages))

        User.objects.create_user(email=email, password=password, is_staff=True)
        self.stdout.write(self.style.SUCCESS(f"Created admin {email}."))
