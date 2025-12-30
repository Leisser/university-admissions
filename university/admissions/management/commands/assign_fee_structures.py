"""
Management command to assign fee structures to ProgramIntakes, MinimumReportingRequirements, and StudentReportingRequirements.
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from core.models import University
from admissions.models import ProgramIntake, MinimumReportingRequirement, StudentReportingRequirement
from finance.models import FeeStructure


class Command(BaseCommand):
    help = 'Assign fee structures to ProgramIntakes, MinimumReportingRequirements, or StudentReportingRequirements'

    def add_arguments(self, parser):
        parser.add_argument(
            '--type',
            type=str,
            choices=['program_intake', 'reporting_requirement', 'student_requirement'],
            help='Type of object to assign fee structures to',
            required=True
        )
        parser.add_argument(
            '--object-id',
            type=str,
            help='ID of the object to assign fee structures to',
            required=True
        )
        parser.add_argument(
            '--fee-structure-ids',
            type=str,
            nargs='+',
            help='List of fee structure IDs to assign',
            required=True
        )
        parser.add_argument(
            '--payment-timing',
            type=str,
            choices=['before_application', 'after_acceptance', 'before_enrollment', 'after_enrollment', 'per_semester', 'per_year', 'on_demand'],
            help='Payment timing for program intake assignments',
            default='after_acceptance'
        )
        parser.add_argument(
            '--mandatory',
            action='store_true',
            help='Make the fee structures mandatory',
            default=True
        )
        parser.add_argument(
            '--amount-override',
            type=float,
            help='Override the default amount for these fee structures',
            default=None
        )
        parser.add_argument(
            '--discount-percentage',
            type=float,
            help='Discount percentage to apply',
            default=0.0
        )

    def handle(self, *args, **options):
        object_type = options['type']
        object_id = options['object_id']
        fee_structure_ids = options['fee_structure_ids']
        payment_timing = options['payment_timing']
        is_mandatory = options['mandatory']
        amount_override = options['amount_override']
        discount_percentage = options['discount_percentage']

        try:
            with transaction.atomic():
                # Get the target object
                if object_type == 'program_intake':
                    target_object = ProgramIntake.objects.get(id=object_id)
                elif object_type == 'reporting_requirement':
                    target_object = MinimumReportingRequirement.objects.get(id=object_id)
                elif object_type == 'student_requirement':
                    target_object = StudentReportingRequirement.objects.get(id=object_id)
                else:
                    raise CommandError(f'Invalid object type: {object_type}')

                # Get fee structures
                fee_structures = FeeStructure.objects.filter(id__in=fee_structure_ids)
                
                if fee_structures.count() != len(fee_structure_ids):
                    found_ids = [str(fs.id) for fs in fee_structures]
                    missing_ids = [fsid for fsid in fee_structure_ids if fsid not in found_ids]
                    raise CommandError(f'Fee structures not found: {missing_ids}')

                assigned_count = 0
                
                for fee_structure in fee_structures:
                    try:
                        if object_type == 'program_intake':
                            assignment = target_object.add_fee_structure(
                                fee_structure=fee_structure,
                                payment_timing=payment_timing,
                                is_mandatory=is_mandatory,
                                amount_override=amount_override,
                                discount_percentage=discount_percentage
                            )
                        elif object_type == 'reporting_requirement':
                            assignment = target_object.add_fee_structure(
                                fee_structure=fee_structure,
                                is_mandatory=is_mandatory,
                                amount_override=amount_override,
                                discount_percentage=discount_percentage
                            )
                        elif object_type == 'student_requirement':
                            assignment = target_object.add_fee_structure(
                                fee_structure=fee_structure,
                                required_amount=amount_override or fee_structure.amount
                            )
                        
                        assigned_count += 1
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'Assigned fee structure "{fee_structure.fee_name}" to {object_type} {object_id}'
                            )
                        )
                        
                    except Exception as e:
                        self.stdout.write(
                            self.style.WARNING(
                                f'Failed to assign fee structure "{fee_structure.fee_name}": {str(e)}'
                            )
                        )

                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully assigned {assigned_count} fee structures to {object_type} {object_id}'
                    )
                )
                    
        except ProgramIntake.DoesNotExist:
            raise CommandError(f'ProgramIntake with ID "{object_id}" does not exist')
        except MinimumReportingRequirement.DoesNotExist:
            raise CommandError(f'MinimumReportingRequirement with ID "{object_id}" does not exist')
        except StudentReportingRequirement.DoesNotExist:
            raise CommandError(f'StudentReportingRequirement with ID "{object_id}" does not exist')
        except Exception as e:
            raise CommandError(f'Error assigning fee structures: {str(e)}')
