"""
Django management command to create a superuser
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()


class Command(BaseCommand):
    help = 'Create a superuser for the university management system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--email',
            type=str,
            default='enoch.mbuga@gmail.com',
            help='Admin email address'
        )
        parser.add_argument(
            '--password',
            type=str,
            default='poppush123',
            help='Admin password'
        )
        parser.add_argument(
            '--first-name',
            type=str,
            default='Enoch',
            help='Admin first name'
        )
        parser.add_argument(
            '--last-name',
            type=str,
            default='Mbuga',
            help='Admin last name'
        )
        parser.add_argument(
            '--phone-number',
            type=str,
            default='256784794197',
            help='Admin phone number'
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force creation even if user exists'
        )

    def handle(self, *args, **options):
        email = options['email']
        password = options['password']
        first_name = options['first_name']
        last_name = options['last_name']
        phone_number = options['phone_number']
        force = options['force']

        try:
            # Check if user already exists
            if User.objects.filter(email=email).exists():
                if force:
                    user = User.objects.get(email=email)
                    user.is_superuser = True
                    user.is_staff = True
                    user.is_active = True
                    user.first_name = first_name
                    user.last_name = last_name
                    user.phone_number = phone_number
                    user.set_password(password)
                    user.save()
                    
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✅ Successfully updated existing superuser: {email}'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(
                            f'⚠️  User with email {email} already exists. Use --force to update.'
                        )
                    )
                    return
            else:
                # Create new superuser
                user = User.objects.create_superuser(
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    phone_number=phone_number
                )
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✅ Successfully created superuser: {email}'
                    )
                )

            self.stdout.write(
                self.style.SUCCESS(
                    f'📧 Email: {email}\n'
                    f'🔑 Password: {password}\n'
                    f'👤 Name: {first_name} {last_name}\n'
                    f'📱 Phone: {phone_number}\n'
                    f'🌐 Admin URL: http://localhost:8000/admin/'
                )
            )

        except ValidationError as e:
            self.stdout.write(
                self.style.ERROR(
                    f'❌ Validation error: {str(e)}'
                )
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(
                    f'❌ Error creating superuser: {str(e)}'
                )
            )
