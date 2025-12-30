"""
Management command to list fee structure assignments for ProgramIntakes, MinimumReportingRequirements, and StudentReportingRequirements.
"""
from django.core.management.base import BaseCommand, CommandError
from core.models import University
from admissions.models import ProgramIntake, MinimumReportingRequirement, StudentReportingRequirement
from finance.models import FeeStructure


class Command(BaseCommand):
    help = 'List fee structure assignments for ProgramIntakes, MinimumReportingRequirements, or StudentReportingRequirements'

    def add_arguments(self, parser):
        parser.add_argument(
            '--type',
            type=str,
            choices=['program_intake', 'reporting_requirement', 'student_requirement'],
            help='Type of object to list fee structure assignments for',
            required=True
        )
        parser.add_argument(
            '--object-id',
            type=str,
            help='ID of the object to list fee structure assignments for',
            required=True
        )
        parser.add_argument(
            '--active-only',
            action='store_true',
            help='Show only active fee structure assignments',
            default=False
        )

    def handle(self, *args, **options):
        object_type = options['type']
        object_id = options['object_id']
        active_only = options['active_only']

        try:
            # Get the target object
            if object_type == 'program_intake':
                target_object = ProgramIntake.objects.get(id=object_id)
                fee_assignments = target_object.fee_structures.all()
            elif object_type == 'reporting_requirement':
                target_object = MinimumReportingRequirement.objects.get(id=object_id)
                fee_assignments = target_object.fee_structures.all()
            elif object_type == 'student_requirement':
                target_object = StudentReportingRequirement.objects.get(id=object_id)
                fee_assignments = target_object.fee_structures.all()
            else:
                raise CommandError(f'Invalid object type: {object_type}')

            if active_only:
                fee_assignments = fee_assignments.filter(is_active=True)

            self.stdout.write(f'\nFee Structure Assignments for {object_type}: {target_object}')
            self.stdout.write('=' * 80)
            
            if fee_assignments.exists():
                for assignment in fee_assignments:
                    if object_type == 'program_intake':
                        self.stdout.write(f'Fee: {assignment.fee_structure.fee_name}')
                        self.stdout.write(f'  Type: {assignment.fee_structure.fee_type.name}')
                        self.stdout.write(f'  Amount: {assignment.get_effective_amount()} {assignment.fee_structure.currency}')
                        self.stdout.write(f'  Payment Timing: {assignment.get_payment_timing_display()}')
                        self.stdout.write(f'  Mandatory: {"Yes" if assignment.is_mandatory else "No"}')
                        self.stdout.write(f'  Waivable: {"Yes" if assignment.is_waivable else "No"}')
                        if assignment.amount_override:
                            self.stdout.write(f'  Amount Override: {assignment.amount_override}')
                        if assignment.discount_percentage > 0:
                            self.stdout.write(f'  Discount: {assignment.discount_percentage}%')
                        if assignment.due_date_override:
                            self.stdout.write(f'  Due Date Override: {assignment.due_date_override}')
                        self.stdout.write(f'  Status: {"Active" if assignment.is_active else "Inactive"}')
                        
                    elif object_type == 'reporting_requirement':
                        self.stdout.write(f'Fee: {assignment.fee_structure.fee_name}')
                        self.stdout.write(f'  Type: {assignment.fee_structure.fee_type.name}')
                        self.stdout.write(f'  Amount: {assignment.get_effective_amount()} {assignment.fee_structure.currency}')
                        self.stdout.write(f'  Mandatory: {"Yes" if assignment.is_mandatory else "No"}')
                        self.stdout.write(f'  Waivable: {"Yes" if assignment.is_waivable else "No"}')
                        if assignment.amount_override:
                            self.stdout.write(f'  Amount Override: {assignment.amount_override}')
                        if assignment.discount_percentage > 0:
                            self.stdout.write(f'  Discount: {assignment.discount_percentage}%')
                        self.stdout.write(f'  Status: {"Active" if assignment.is_active else "Inactive"}')
                        
                    elif object_type == 'student_requirement':
                        self.stdout.write(f'Fee: {assignment.fee_structure.fee_name}')
                        self.stdout.write(f'  Type: {assignment.fee_structure.fee_type.name}')
                        self.stdout.write(f'  Required Amount: {assignment.required_amount} {assignment.fee_structure.currency}')
                        self.stdout.write(f'  Paid Amount: {assignment.paid_amount} {assignment.fee_structure.currency}')
                        self.stdout.write(f'  Balance: {assignment.balance_amount} {assignment.fee_structure.currency}')
                        self.stdout.write(f'  Payment Status: {assignment.get_payment_status_display()}')
                        if assignment.payment_due_date:
                            self.stdout.write(f'  Due Date: {assignment.payment_due_date}')
                        if assignment.payment_reference:
                            self.stdout.write(f'  Payment Reference: {assignment.payment_reference}')
                        if assignment.is_waived:
                            self.stdout.write(f'  Waived: Yes (Reason: {assignment.waiver_reason})')
                        if assignment.is_exempted:
                            self.stdout.write(f'  Exempted: Yes (Reason: {assignment.exemption_reason})')
                    
                    self.stdout.write('-' * 80)
                
                # Summary
                if object_type == 'student_requirement':
                    total_required = sum(a.required_amount for a in fee_assignments)
                    total_paid = sum(a.paid_amount for a in fee_assignments)
                    total_balance = sum(a.balance_amount for a in fee_assignments)
                    
                    self.stdout.write(f'\nSummary:')
                    self.stdout.write(f'Total Required: {total_required} {target_object.student.university.currency or "UGX"}')
                    self.stdout.write(f'Total Paid: {total_paid} {target_object.student.university.currency or "UGX"}')
                    self.stdout.write(f'Total Balance: {total_balance} {target_object.student.university.currency or "UGX"}')
                
            else:
                self.stdout.write('No fee structure assignments found.')
                    
        except ProgramIntake.DoesNotExist:
            raise CommandError(f'ProgramIntake with ID "{object_id}" does not exist')
        except MinimumReportingRequirement.DoesNotExist:
            raise CommandError(f'MinimumReportingRequirement with ID "{object_id}" does not exist')
        except StudentReportingRequirement.DoesNotExist:
            raise CommandError(f'StudentReportingRequirement with ID "{object_id}" does not exist')
        except Exception as e:
            raise CommandError(f'Error listing fee structure assignments: {str(e)}')
