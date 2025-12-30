"""
Seed data for Phase 5: Student Course Registration System
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from academics.models import (
    RegistrationCart,
    CartItem,
    RegistrationHold,
    CoursePermission,
    RegistrationAppointment,
    RegistrationStatus,
    RegistrationHistory,
    RegistrationAttempt,
    StudentSchedule,
    ScheduleValidation,
    DegreeProgress,
    EnrollmentVerification,
    AcademicTerm,
    CourseSection,
    ProgramVersion,
)
from core.models import User


class Command(BaseCommand):
    help = 'Seed Phase 5: Student Course Registration System data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing Phase 5 data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing Phase 5 data...')
            # Delete in reverse dependency order
            CartItem.objects.all().delete()
            RegistrationCart.objects.all().delete()
            RegistrationHold.objects.all().delete()
            CoursePermission.objects.all().delete()
            RegistrationAppointment.objects.all().delete()
            RegistrationStatus.objects.all().delete()
            RegistrationHistory.objects.all().delete()
            RegistrationAttempt.objects.all().delete()
            StudentSchedule.objects.all().delete()
            ScheduleValidation.objects.all().delete()
            DegreeProgress.objects.all().delete()
            EnrollmentVerification.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('✓ Cleared existing data'))

        # Get current term
        current_term = AcademicTerm.objects.filter(is_current=True).first()
        if not current_term:
            self.stdout.write(self.style.ERROR('No current term found. Run seed_calendar first.'))
            return

        # Get students (users with student profiles)
        students = User.objects.filter(student_profiles__isnull=False).distinct()[:5]
        if not students.exists():
            # If no students with profiles, just get any users
            students = User.objects.all()[:5]
        if not students.exists():
            self.stdout.write(self.style.ERROR('No users found.'))
            return

        # Get course sections
        sections = CourseSection.objects.filter(
            course_offering__academic_term=current_term
        )[:6]
        if not sections:
            self.stdout.write(self.style.ERROR('No course sections found. Run seed_offerings first.'))
            return

        # Get program version
        program_version = ProgramVersion.objects.first()
        if not program_version:
            self.stdout.write(self.style.ERROR('No program version found. Run seed_curriculum first.'))
            return

        self.stdout.write('Creating Phase 5 data...')

        # 1. Registration Appointments
        self.stdout.write('Creating registration appointments...')
        now = timezone.now()
        for i, student in enumerate(students):
            appointment, created = RegistrationAppointment.objects.get_or_create(
                student=student,
                academic_term=current_term,
                defaults={
                    'appointment_start': now - timedelta(days=7-i),
                    'appointment_end': now + timedelta(days=30),
                    'priority_group': 'Seniors' if i < 2 else 'Juniors',
                    'priority_level': 100 - (i * 10),
                    'assigned_reason': f'Based on class standing and credits earned',
                    'notification_sent': True,
                    'notification_sent_date': now - timedelta(days=10),
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created appointment for {student}')

        # 2. Registration Holds
        self.stdout.write('Creating registration holds...')
        if len(students) >= 2:
            hold, created = RegistrationHold.objects.get_or_create(
                student=students[1],
                hold_type='advising',
                defaults={
                    'severity': 'critical',
                    'title': 'Advising Hold',
                    'description': 'Must meet with academic advisor before registering',
                    'effective_date': now.date(),
                    'contact_office': 'Academic Advising Center',
                    'contact_phone': '555-0100',
                    'contact_email': 'advising@university.edu',
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created advising hold for {students[1]}')

        # 3. Registration Carts
        self.stdout.write('Creating registration carts...')
        for student in students[:3]:
            cart, created = RegistrationCart.objects.get_or_create(
                student=student,
                academic_term=current_term,
            )
            if created:
                self.stdout.write(f'  ✓ Created cart for {student}')
                
                # Add items to cart
                for j, section in enumerate(sections[:2]):
                    item, item_created = CartItem.objects.get_or_create(
                        cart=cart,
                        course_section=section,
                        defaults={
                            'credits': Decimal('3.00'),
                            'grading_option': 'letter',
                            'status': 'validated',
                            'priority': 10 - j,
                        }
                    )
                    if item_created:
                        self.stdout.write(f'    ✓ Added {section} to cart')

        # 4. Course Permissions
        self.stdout.write('Creating course permissions...')
        if len(students) >= 1 and len(sections) >= 1:
            permission, created = CoursePermission.objects.get_or_create(
                student=students[0],
                course_section=sections[0],
                defaults={
                    'permission_type': 'instructor',
                    'permission_number': f'PERM-{now.strftime("%Y%m%d")}-001',
                    'reason': 'Student has completed equivalent coursework',
                    'granted_by': students[0],  # In real scenario, would be instructor
                    'valid_from': now.date(),
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created permission for {students[0]}')

        # 5. Registration Status
        self.stdout.write('Creating registration statuses...')
        for student in students[:3]:
            status, created = RegistrationStatus.objects.get_or_create(
                student=student,
                academic_term=current_term,
                defaults={
                    'status': 'in_progress',
                    'total_credits_registered': Decimal('6.00'),
                    'total_courses_registered': 2,
                    'first_registration_date': now - timedelta(days=3),
                    'last_registration_date': now - timedelta(days=1),
                    'is_full_time': False,
                    'is_part_time': True,
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created status for {student}')

        # 6. Student Schedules
        self.stdout.write('Creating student schedules...')
        for student in students[:3]:
            schedule, created = StudentSchedule.objects.get_or_create(
                student=student,
                academic_term=current_term,
                defaults={
                    'total_credits': Decimal('6.00'),
                    'total_courses': 2,
                    'is_validated': True,
                    'last_validated': now,
                    'has_conflicts': False,
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created schedule for {student}')

        # 7. Degree Progress
        self.stdout.write('Creating degree progress...')
        for student in students[:3]:
            progress, created = DegreeProgress.objects.get_or_create(
                student=student,
                program_version=program_version,
                defaults={
                    'total_credits_earned': Decimal('45.00'),
                    'total_credits_required': Decimal('120.00'),
                    'credits_remaining': Decimal('75.00'),
                    'cumulative_gpa': Decimal('3.450'),
                    'major_gpa': Decimal('3.600'),
                    'percent_complete': Decimal('37.50'),
                    'requirements_met': 8,
                    'requirements_total': 20,
                    'requirements_in_progress': 3,
                    'is_on_track': True,
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created degree progress for {student}')

        # 8. Registration History
        self.stdout.write('Creating registration history...')
        for student in students[:2]:
            for section in sections[:2]:
                history, created = RegistrationHistory.objects.get_or_create(
                    student=student,
                    academic_term=current_term,
                    action_type='add',
                    course_section=section,
                    defaults={
                        'description': f'Added {section.course_offering.course.code} to schedule',
                        'credits': Decimal('3.00'),
                        'was_successful': True,
                        'performed_by': student,
                        'ip_address': '127.0.0.1',
                    }
                )
                if created:
                    self.stdout.write(f'  ✓ Created history entry for {student}')

        # 9. Registration Attempts
        self.stdout.write('Creating registration attempts...')
        for i, student in enumerate(students[:2]):
            attempt, created = RegistrationAttempt.objects.get_or_create(
                student=student,
                academic_term=current_term,
                attempt_number=1,
                defaults={
                    'status': 'success',
                    'courses_attempted': 2,
                    'courses_successful': 2,
                    'courses_failed': 0,
                    'credits_attempted': Decimal('6.00'),
                    'credits_registered': Decimal('6.00'),
                    'start_time': now - timedelta(hours=2),
                    'end_time': now - timedelta(hours=1, minutes=55),
                    'duration_seconds': 300,
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created attempt for {student}')

        # 10. Enrollment Verifications
        self.stdout.write('Creating enrollment verifications...')
        for i, student in enumerate(students[:2]):
            verification, created = EnrollmentVerification.objects.get_or_create(
                student=student,
                academic_term=current_term,
                verification_type='full_time',
                defaults={
                    'verification_number': f'VER-{now.strftime("%Y%m%d")}-{i+1:03d}',
                    'credits_enrolled': Decimal('12.00'),
                    'is_full_time': True,
                    'enrollment_status': 'Full-Time Undergraduate',
                    'requested_by': 'Financial Aid Office',
                    'purpose': 'Verification for financial aid eligibility',
                    'valid_until': (now + timedelta(days=90)).date(),
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created verification for {student}')

        # Summary
        self.stdout.write(self.style.SUCCESS('\n=== Phase 5 Seeding Complete ==='))
        self.stdout.write(f'Registration Appointments: {RegistrationAppointment.objects.count()}')
        self.stdout.write(f'Registration Holds: {RegistrationHold.objects.count()}')
        self.stdout.write(f'Registration Carts: {RegistrationCart.objects.count()}')
        self.stdout.write(f'Cart Items: {CartItem.objects.count()}')
        self.stdout.write(f'Course Permissions: {CoursePermission.objects.count()}')
        self.stdout.write(f'Registration Statuses: {RegistrationStatus.objects.count()}')
        self.stdout.write(f'Registration History: {RegistrationHistory.objects.count()}')
        self.stdout.write(f'Registration Attempts: {RegistrationAttempt.objects.count()}')
        self.stdout.write(f'Student Schedules: {StudentSchedule.objects.count()}')
        self.stdout.write(f'Schedule Validations: {ScheduleValidation.objects.count()}')
        self.stdout.write(f'Degree Progress: {DegreeProgress.objects.count()}')
        self.stdout.write(f'Enrollment Verifications: {EnrollmentVerification.objects.count()}')

