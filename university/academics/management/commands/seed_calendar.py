"""
Management command to seed Phase 3: Academic Calendar & Terms data
"""
from datetime import date, time, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import University, User
from academics.models import (
    AcademicYear,
    AcademicTerm,
    AcademicCalendar,
    Holiday,
    ImportantDate,
    RegistrationPeriod,
    AddDropPeriod,
    WithdrawalPeriod,
    ExamPeriod,
    GradingPeriod,
    EnrollmentWindow,
    AcademicEvent,
)


class Command(BaseCommand):
    help = 'Seed Phase 3: Academic Calendar & Terms data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--university',
            type=str,
            help='University uni_id to seed data for',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing Phase 3 data before seeding',
        )

    def handle(self, *args, **options):
        university_id = options.get('university')
        clear_data = options.get('clear', False)
        
        if university_id:
            try:
                university = University.objects.get(uni_id=university_id)
            except University.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'University with uni_id {university_id} not found'))
                return
        else:
            university = University.objects.first()
            if not university:
                self.stdout.write(self.style.ERROR('No university found'))
                return

        self.stdout.write(self.style.SUCCESS('Starting Phase 3 calendar data seeding...'))
        self.stdout.write(f'Seeding data for: {university.name}')
        
        # Clear existing data if requested
        if clear_data:
            self.stdout.write(self.style.WARNING('Clearing existing Phase 3 data...'))
            AcademicEvent.objects.filter(academic_term__academic_year__university=university).delete()
            EnrollmentWindow.objects.filter(academic_term__academic_year__university=university).delete()
            GradingPeriod.objects.filter(academic_term__academic_year__university=university).delete()
            ExamPeriod.objects.filter(academic_term__academic_year__university=university).delete()
            WithdrawalPeriod.objects.filter(academic_term__academic_year__university=university).delete()
            AddDropPeriod.objects.filter(academic_term__academic_year__university=university).delete()
            RegistrationPeriod.objects.filter(academic_term__academic_year__university=university).delete()
            ImportantDate.objects.filter(academic_term__academic_year__university=university).delete()
            AcademicCalendar.objects.filter(academic_term__academic_year__university=university).delete()
            Holiday.objects.filter(university=university).delete()
            AcademicTerm.objects.filter(academic_year__university=university).delete()
            AcademicYear.objects.filter(university=university).delete()
            self.stdout.write(self.style.SUCCESS('Existing data cleared!'))

        # Get admin user
        admin_user = User.objects.filter(is_superuser=True).first()

        # =====================================================================
        # 1. ACADEMIC YEARS
        # =====================================================================
        self.stdout.write('Creating academic years...')
        academic_years = []
        
        # Current year 2024-2025
        ay1, created = AcademicYear.objects.get_or_create(
            university=university,
            year_code='2024-2025',
            defaults={
                'name': 'Academic Year 2024-2025',
                'start_date': date(2024, 9, 1),
                'end_date': date(2025, 8, 31),
                'is_current': True,
                'is_active': True,
                'created_by': admin_user,
            }
        )
        academic_years.append(ay1)
        
        # Previous year 2023-2024
        ay2, created = AcademicYear.objects.get_or_create(
            university=university,
            year_code='2023-2024',
            defaults={
                'name': 'Academic Year 2023-2024',
                'start_date': date(2023, 9, 1),
                'end_date': date(2024, 8, 31),
                'is_current': False,
                'is_active': False,
                'created_by': admin_user,
            }
        )
        academic_years.append(ay2)

        self.stdout.write(self.style.SUCCESS(f'  - {len(academic_years)} academic years created'))

        # =====================================================================
        # 2. ACADEMIC TERMS
        # =====================================================================
        self.stdout.write('Creating academic terms...')
        academic_terms = []
        
        # Fall 2024 (current)
        term1, created = AcademicTerm.objects.get_or_create(
            academic_year=ay1,
            term_code='FALL2024',
            defaults={
                'name': 'Fall 2024',
                'term_type': 'fall',
                'term_number': 1,
                'start_date': date(2024, 9, 1),
                'end_date': date(2024, 12, 20),
                'weeks_count': 16,
                'is_summer_term': False,
                'is_intersession': False,
                'max_credits_full_time': 18,
                'min_credits_full_time': 12,
                'max_credits_part_time': 11,
                'is_current': True,
                'is_active': True,
                'created_by': admin_user,
            }
        )
        academic_terms.append(term1)
        
        # Spring 2025
        term2, created = AcademicTerm.objects.get_or_create(
            academic_year=ay1,
            term_code='SPRING2025',
            defaults={
                'name': 'Spring 2025',
                'term_type': 'spring',
                'term_number': 2,
                'start_date': date(2025, 1, 15),
                'end_date': date(2025, 5, 15),
                'weeks_count': 16,
                'is_summer_term': False,
                'is_intersession': False,
                'max_credits_full_time': 18,
                'min_credits_full_time': 12,
                'max_credits_part_time': 11,
                'is_current': False,
                'is_active': True,
                'created_by': admin_user,
            }
        )
        academic_terms.append(term2)

        self.stdout.write(self.style.SUCCESS(f'  - {len(academic_terms)} academic terms created'))

        # =====================================================================
        # 3. ACADEMIC CALENDARS
        # =====================================================================
        self.stdout.write('Creating academic calendars...')
        calendars = []

        # Fall 2024 Calendar
        cal1, created = AcademicCalendar.objects.get_or_create(
            academic_term=term1,
            defaults={
                'name': 'Fall 2024 Academic Calendar',
                'description': 'Complete calendar for Fall 2024 semester',
                'classes_begin': date(2024, 9, 1),
                'classes_end': date(2024, 12, 15),
                'finals_begin': date(2024, 12, 16),
                'finals_end': date(2024, 12, 20),
                'registration_opens': date(2024, 4, 1),
                'registration_closes': date(2024, 8, 25),
                'late_registration_deadline': date(2024, 9, 8),
                'add_deadline': date(2024, 9, 15),
                'drop_deadline': date(2024, 10, 15),
                'withdrawal_deadline': date(2024, 11, 15),
                'grade_submission_deadline': date(2024, 12, 22),
                'final_grade_deadline': date(2024, 12, 23),
                'is_published': True,
                'is_active': True,
                'created_by': admin_user,
            }
        )
        calendars.append(cal1)

        self.stdout.write(self.style.SUCCESS(f'  - {len(calendars)} academic calendars created'))

        # =====================================================================
        # 4. HOLIDAYS
        # =====================================================================
        self.stdout.write('Creating holidays...')
        holidays = []

        holiday_data = [
            {'name': 'Thanksgiving Break', 'type': 'university', 'start': date(2024, 11, 28), 'end': date(2024, 11, 29)},
            {'name': 'Christmas Break', 'type': 'university', 'start': date(2024, 12, 21), 'end': date(2025, 1, 14)},
        ]

        for data in holiday_data:
            hol, created = Holiday.objects.get_or_create(
                university=university,
                name=data['name'],
                start_date=data['start'],
                defaults={
                    'academic_term': term1,
                    'holiday_type': data['type'],
                    'description': f'{data["name"]} - No classes',
                    'end_date': data['end'],
                    'classes_suspended': True,
                    'offices_closed': True,
                    'is_recurring': False,
                    'is_active': True,
                }
            )
            holidays.append(hol)

        self.stdout.write(self.style.SUCCESS(f'  - {len(holidays)} holidays created'))

        # =====================================================================
        # 5. IMPORTANT DATES
        # =====================================================================
        self.stdout.write('Creating important dates...')
        important_dates = []

        date_data = [
            {'title': 'First Day of Classes', 'category': 'registration', 'date': date(2024, 9, 1)},
            {'title': 'Add/Drop Deadline', 'category': 'add_drop', 'date': date(2024, 9, 15), 'is_deadline': True},
            {'title': 'Midterm Exams', 'category': 'exam', 'date': date(2024, 10, 15)},
            {'title': 'Withdrawal Deadline', 'category': 'withdrawal', 'date': date(2024, 11, 15), 'is_deadline': True},
            {'title': 'Final Exams Begin', 'category': 'exam', 'date': date(2024, 12, 16)},
        ]

        for data in date_data:
            imp_date, created = ImportantDate.objects.get_or_create(
                academic_term=term1,
                title=data['title'],
                date=data['date'],
                defaults={
                    'category': data['category'],
                    'description': f'Important date: {data["title"]}',
                    'time': None,
                    'end_date': None,
                    'show_to_students': True,
                    'show_to_faculty': True,
                    'show_to_staff': True,
                    'is_deadline': data.get('is_deadline', False),
                    'priority': 5 if data.get('is_deadline', False) else 3,
                    'send_reminder': data.get('is_deadline', False),
                    'reminder_days_before': 7 if data.get('is_deadline', False) else None,
                    'is_active': True,
                }
            )
            important_dates.append(imp_date)

        self.stdout.write(self.style.SUCCESS(f'  - {len(important_dates)} important dates created'))

        # =====================================================================
        # 6. REGISTRATION PERIODS
        # =====================================================================
        self.stdout.write('Creating registration periods...')
        reg_periods = []

        reg_data = [
            {'name': 'Senior Registration', 'type': 'priority', 'start': date(2024, 4, 1), 'end': date(2024, 4, 7), 'level': 'Senior'},
            {'name': 'Junior Registration', 'type': 'priority', 'start': date(2024, 4, 8), 'end': date(2024, 4, 14), 'level': 'Junior'},
            {'name': 'Regular Registration', 'type': 'regular', 'start': date(2024, 4, 15), 'end': date(2024, 8, 25), 'level': ''},
        ]

        for data in reg_data:
            reg, created = RegistrationPeriod.objects.get_or_create(
                academic_term=term1,
                name=data['name'],
                defaults={
                    'registration_type': data['type'],
                    'description': f'{data["name"]} for Fall 2024',
                    'start_date': data['start'],
                    'start_time': time(8, 0),
                    'end_date': data['end'],
                    'end_time': time(17, 0),
                    'student_level': data['level'],
                    'min_credits_earned': None,
                    'max_credits_earned': None,
                    'has_late_fee': False,
                    'late_fee_amount': None,
                    'is_active': True,
                }
            )
            reg_periods.append(reg)

        self.stdout.write(self.style.SUCCESS(f'  - {len(reg_periods)} registration periods created'))

        # =====================================================================
        # 7. ADD/DROP PERIODS
        # =====================================================================
        self.stdout.write('Creating add/drop periods...')
        add_drop_periods = []

        adp1, created = AddDropPeriod.objects.get_or_create(
            academic_term=term1,
            name='Add/Drop Period',
            defaults={
                'description': 'Period to add or drop courses without penalty',
                'start_date': date(2024, 9, 1),
                'end_date': date(2024, 9, 15),
                'can_add_courses': True,
                'can_drop_courses': True,
                'can_swap_courses': True,
                'requires_advisor_approval': False,
                'requires_instructor_approval': False,
                'max_credits_allowed': None,
                'has_add_fee': False,
                'add_fee_amount': None,
                'has_drop_fee': False,
                'drop_fee_amount': None,
                'refund_percentage': 100,
                'is_active': True,
            }
        )
        add_drop_periods.append(adp1)

        self.stdout.write(self.style.SUCCESS(f'  - {len(add_drop_periods)} add/drop periods created'))

        # =====================================================================
        # SUMMARY
        # =====================================================================
        self.stdout.write(self.style.SUCCESS('\n✅ Phase 3 calendar data seeding completed!'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(academic_years)} academic years created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(academic_terms)} academic terms created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(calendars)} academic calendars created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(holidays)} holidays created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(important_dates)} important dates created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(reg_periods)} registration periods created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(add_drop_periods)} add/drop periods created'))

