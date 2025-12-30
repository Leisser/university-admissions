"""
Management command to setup default fee types for universities.
"""
from django.core.management.base import BaseCommand, CommandError
from core.models import University
from finance.models import FeeType


class Command(BaseCommand):
    help = 'Setup default fee types for universities'

    def add_arguments(self, parser):
        parser.add_argument(
            '--university',
            type=str,
            help='University code to setup fee types for (optional - sets up for all if not provided)',
            required=False
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force creation even if fee types already exist',
            default=False
        )

    def handle(self, *args, **options):
        university_code = options.get('university')
        force = options['force']

        try:
            if university_code:
                # Setup for specific university
                university = University.objects.get(code=university_code)
                universities = [university]
            else:
                # Setup for all universities
                universities = University.objects.filter(is_active=True)
            
            total_created = 0
            
            for university in universities:
                self.stdout.write(f'\nSetting up fee types for {university.name}...')
                
                if not force:
                    # Check if fee types already exist
                    existing_count = FeeType.objects.filter(university=university).count()
                    if existing_count > 0:
                        self.stdout.write(
                            self.style.WARNING(
                                f'  Skipping {university.name} - {existing_count} fee types already exist. Use --force to override.'
                            )
                        )
                        continue
                
                # Create default fee types
                created_count = FeeType.get_default_fee_types(university)
                total_created += created_count
                
                if created_count > 0:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'  Created {created_count} default fee types for {university.name}'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(
                            f'  No new fee types created for {university.name} (may already exist)'
                        )
                    )
            
            self.stdout.write(f'\nTotal fee types created: {total_created}')
            
        except University.DoesNotExist:
            raise CommandError(f'University with code "{university_code}" does not exist')
        except Exception as e:
            raise CommandError(f'Error setting up fee types: {str(e)}')
