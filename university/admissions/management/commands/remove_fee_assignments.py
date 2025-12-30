"""
Management command to remove fee structure assignments from ProgramIntakes, MinimumReportingRequirements, and StudentReportingRequirements.
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from admissions.models import ProgramIntake, MinimumReportingRequirement, StudentReportingRequirement
from finance.models import FeeStructure


class Command(BaseCommand):
    help = 'Remove fee structure assignments from ProgramIntakes, MinimumReportingRequirements, or StudentReportingRequirements'

    def add_arguments(self, parser):
        parser.add_argument(
            '--type',
            type=str,
            choices=['program_intake', 'reporting_requirement', 'student_requirement'],
            help='Type of object to remove fee structure assignments from',
            required=True
        )
        parser.add_argument(
            '--object-id',
            type=str,
            help='ID of the object to remove fee structure assignments from',
            required=True
        )
        parser.add_argument(
            '--fee-structure-ids',
            type=str,
            nargs='+',
            help='List of fee structure IDs to remove (optional - removes all if not provided)',
            required=False
        )
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Confirm removal without prompting',
            default=False
        )

    def handle(self, *args, **options):
        object_type = options['type']
        object_id = options['object_id']
        fee_structure_ids = options.get('fee_structure_ids', [])
        confirm = options['confirm']

        try:
            # Get the target object
            if object_type == 'program_intake':
                target_object = ProgramIntake.objects.get(id=object_id)
            elif object_type == 'reporting_requirement':
                target_object = MinimumReportingRequirement.objects.get(id=object_id)
            elif object_type == 'student_requirement':
                target_object = StudentReportingRequirement.objects.get(id=object_id)
            else:
                raise CommandError(f'Invalid object type: {object_type}')

            # Get current fee structure assignments
            current_assignments = target_object.fee_structures.all()
            
            if not current_assignments.exists():
                self.stdout.write(
                    self.style.WARNING(f'No fee structure assignments found for {object_type} {object_id}')
                )
                return

            # Filter assignments to remove
            if fee_structure_ids:
                # Remove specific fee structures
                fee_structures_to_remove = FeeStructure.objects.filter(id__in=fee_structure_ids)
                assignments_to_remove = current_assignments.filter(fee_structure__in=fee_structures_to_remove)
                
                if assignments_to_remove.count() != len(fee_structure_ids):
                    found_ids = [str(a.fee_structure.id) for a in assignments_to_remove]
                    missing_ids = [fsid for fsid in fee_structure_ids if fsid not in found_ids]
                    self.stdout.write(
                        self.style.WARNING(f'Fee structure assignments not found: {missing_ids}')
                    )
            else:
                # Remove all fee structures
                assignments_to_remove = current_assignments

            if not assignments_to_remove.exists():
                self.stdout.write(
                    self.style.WARNING(f'No fee structure assignments to remove for {object_type} {object_id}')
                )
                return

            # Show what will be removed
            self.stdout.write(f'\nFee structure assignments to remove from {object_type} {object_id}:')
            self.stdout.write('=' * 60)
            
            for assignment in assignments_to_remove:
                self.stdout.write(f'- {assignment.fee_structure.fee_name} ({assignment.fee_structure.fee_type.name})')
            
            # Confirm removal
            if not confirm:
                response = input(f'\nAre you sure you want to remove {assignments_to_remove.count()} fee structure assignment(s)? (yes/no): ')
                if response.lower() not in ['yes', 'y']:
                    self.stdout.write('Operation cancelled.')
                    return

            # Remove assignments
            with transaction.atomic():
                removed_count = 0
                for assignment in assignments_to_remove:
                    fee_name = assignment.fee_structure.fee_name
                    assignment.delete()
                    removed_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(f'Removed fee structure "{fee_name}" from {object_type} {object_id}')
                    )

                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully removed {removed_count} fee structure assignment(s) from {object_type} {object_id}'
                    )
                )
                    
        except ProgramIntake.DoesNotExist:
            raise CommandError(f'ProgramIntake with ID "{object_id}" does not exist')
        except MinimumReportingRequirement.DoesNotExist:
            raise CommandError(f'MinimumReportingRequirement with ID "{object_id}" does not exist')
        except StudentReportingRequirement.DoesNotExist:
            raise CommandError(f'StudentReportingRequirement with ID "{object_id}" does not exist')
        except Exception as e:
            raise CommandError(f'Error removing fee structure assignments: {str(e)}')
