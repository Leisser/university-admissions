"""
Management command to create custom fee types for universities.
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from core.models import University
from finance.models import FeeType


class Command(BaseCommand):
    help = 'Create custom fee types for universities'

    def add_arguments(self, parser):
        parser.add_argument(
            '--university',
            type=str,
            help='University code to create fee type for',
            required=True
        )
        parser.add_argument(
            '--code',
            type=str,
            help='Fee type code (e.g., CUSTOM, SPECIAL)',
            required=True
        )
        parser.add_argument(
            '--name',
            type=str,
            help='Fee type name (e.g., Custom Processing Fee)',
            required=True
        )
        parser.add_argument(
            '--description',
            type=str,
            help='Fee type description',
            default=''
        )
        parser.add_argument(
            '--mandatory',
            action='store_true',
            help='Make this fee type mandatory',
            default=False
        )

    def handle(self, *args, **options):
        university_code = options['university']
        fee_code = options['code']
        fee_name = options['name']
        description = options['description']
        is_mandatory = options['mandatory']

        try:
            # Get university
            university = University.objects.get(code=university_code)
            
            with transaction.atomic():
                # Create fee type
                fee_type, created = FeeType.objects.get_or_create(
                    university=university,
                    code=fee_code.upper(),
                    defaults={
                        'name': fee_name,
                        'description': description,
                        'is_mandatory': is_mandatory,
                        'is_active': True
                    }
                )
                
                if created:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'Successfully created fee type "{fee_name}" ({fee_code}) for {university.name}'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Fee type "{fee_name}" ({fee_code}) already exists for {university.name}'
                        )
                    )
                    
        except University.DoesNotExist:
            raise CommandError(f'University with code "{university_code}" does not exist')
        except Exception as e:
            raise CommandError(f'Error creating fee type: {str(e)}')
