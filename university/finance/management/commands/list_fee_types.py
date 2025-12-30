"""
Management command to list fee types for universities.
"""
from django.core.management.base import BaseCommand, CommandError
from core.models import University
from finance.models import FeeType


class Command(BaseCommand):
    help = 'List fee types for universities'

    def add_arguments(self, parser):
        parser.add_argument(
            '--university',
            type=str,
            help='University code to list fee types for (optional - lists all if not provided)',
            required=False
        )
        parser.add_argument(
            '--active-only',
            action='store_true',
            help='Show only active fee types',
            default=False
        )

    def handle(self, *args, **options):
        university_code = options.get('university')
        active_only = options['active_only']

        try:
            if university_code:
                # List fee types for specific university
                university = University.objects.get(code=university_code)
                fee_types = FeeType.objects.filter(university=university)
                
                if active_only:
                    fee_types = fee_types.filter(is_active=True)
                
                self.stdout.write(f'\nFee Types for {university.name} ({university.code}):')
                self.stdout.write('=' * 60)
                
                if fee_types.exists():
                    for fee_type in fee_types:
                        status = 'Active' if fee_type.is_active else 'Inactive'
                        mandatory = 'Mandatory' if fee_type.is_mandatory else 'Optional'
                        self.stdout.write(
                            f'Code: {fee_type.code:<10} | '
                            f'Name: {fee_type.name:<25} | '
                            f'Status: {status:<8} | '
                            f'Type: {mandatory}'
                        )
                        if fee_type.description:
                            self.stdout.write(f'Description: {fee_type.description}')
                        self.stdout.write('-' * 60)
                else:
                    self.stdout.write('No fee types found.')
                    
            else:
                # List fee types for all universities
                universities = University.objects.filter(is_active=True)
                
                for university in universities:
                    fee_types = FeeType.objects.filter(university=university)
                    
                    if active_only:
                        fee_types = fee_types.filter(is_active=True)
                    
                    if fee_types.exists():
                        self.stdout.write(f'\n{university.name} ({university.code}):')
                        self.stdout.write('=' * 60)
                        
                        for fee_type in fee_types:
                            status = 'Active' if fee_type.is_active else 'Inactive'
                            mandatory = 'Mandatory' if fee_type.is_mandatory else 'Optional'
                            self.stdout.write(
                                f'  {fee_type.code:<10} | '
                                f'{fee_type.name:<25} | '
                                f'{status:<8} | '
                                f'{mandatory}'
                            )
                        self.stdout.write('')
                    
        except University.DoesNotExist:
            raise CommandError(f'University with code "{university_code}" does not exist')
        except Exception as e:
            raise CommandError(f'Error listing fee types: {str(e)}')
