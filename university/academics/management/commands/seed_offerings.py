"""
Management command to seed Phase 4: Course Offering & Scheduling data
"""
from datetime import date, time, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import University, User
from academics.models import (
    # Phase 1
    Course,
    Faculty,
    Department,
    # Phase 3
    AcademicTerm,
    # Phase 4
    Building,
    Room,
    TimeBlock,
    CourseOffering,
    CourseSection,
    MeetingPattern,
    FacultyAssignment,
    RoomAssignment,
    SectionEnrollment,
    Waitlist,
    EnrollmentCapacity,
    ScheduleConflict,
)


class Command(BaseCommand):
    help = 'Seed Phase 4: Course Offering & Scheduling data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--university',
            type=str,
            help='University uni_id to seed data for',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing Phase 4 data before seeding',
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

        self.stdout.write(self.style.SUCCESS('Starting Phase 4 offering data seeding...'))
        self.stdout.write(f'Seeding data for: {university.name}')
        
        # Clear existing data if requested
        if clear_data:
            self.stdout.write(self.style.WARNING('Clearing existing Phase 4 data...'))
            ScheduleConflict.objects.filter(course_section__course_offering__academic_term__academic_year__university=university).delete()
            EnrollmentCapacity.objects.filter(course_section__course_offering__academic_term__academic_year__university=university).delete()
            Waitlist.objects.filter(course_section__course_offering__academic_term__academic_year__university=university).delete()
            SectionEnrollment.objects.filter(course_section__course_offering__academic_term__academic_year__university=university).delete()
            RoomAssignment.objects.filter(course_section__course_offering__academic_term__academic_year__university=university).delete()
            FacultyAssignment.objects.filter(course_section__course_offering__academic_term__academic_year__university=university).delete()
            MeetingPattern.objects.filter(course_section__course_offering__academic_term__academic_year__university=university).delete()
            CourseSection.objects.filter(course_offering__academic_term__academic_year__university=university).delete()
            CourseOffering.objects.filter(academic_term__academic_year__university=university).delete()
            TimeBlock.objects.filter(university=university).delete()
            Room.objects.filter(building__university=university).delete()
            Building.objects.filter(university=university).delete()
            self.stdout.write(self.style.SUCCESS('Existing data cleared!'))

        # Get admin user
        admin_user = User.objects.filter(is_superuser=True).first()

        # Get current term
        current_term = AcademicTerm.objects.filter(
            academic_year__university=university,
            is_current=True
        ).first()
        
        if not current_term:
            self.stdout.write(self.style.ERROR('No current academic term found. Please run seed_calendar first.'))
            return

        # Get some courses
        courses = list(Course.objects.filter(department__school__university=university)[:5])
        if not courses:
            self.stdout.write(self.style.ERROR('No courses found. Please run seed_academic first.'))
            return

        # Get some faculty
        faculty_members = list(Faculty.objects.all()[:3])
        if not faculty_members:
            self.stdout.write(self.style.ERROR('No faculty found. Please run seed_academic first.'))
            return

        # =====================================================================
        # 1. BUILDINGS
        # =====================================================================
        self.stdout.write('Creating buildings...')
        buildings = []
        
        building_data = [
            {'code': 'SCI', 'name': 'Science Building', 'floors': 4, 'has_elevator': True},
            {'code': 'ENG', 'name': 'Engineering Building', 'floors': 5, 'has_elevator': True},
            {'code': 'LIB', 'name': 'Library', 'floors': 3, 'has_elevator': True},
            {'code': 'BUS', 'name': 'Business Building', 'floors': 3, 'has_elevator': False},
        ]
        
        for data in building_data:
            bldg, created = Building.objects.get_or_create(
                university=university,
                code=data['code'],
                defaults={
                    'name': data['name'],
                    'short_name': data['code'],
                    'floors': data['floors'],
                    'has_elevator': data['has_elevator'],
                    'is_accessible': True,
                    'is_active': True,
                }
            )
            buildings.append(bldg)

        self.stdout.write(self.style.SUCCESS(f'  - {len(buildings)} buildings created'))

        # =====================================================================
        # 2. ROOMS
        # =====================================================================
        self.stdout.write('Creating rooms...')
        rooms = []
        
        # Create rooms for each building
        for building in buildings[:2]:  # Just first 2 buildings
            for floor in range(1, 4):
                for room_num in range(1, 4):
                    room_number = f"{floor}0{room_num}"
                    room, created = Room.objects.get_or_create(
                        building=building,
                        room_number=room_number,
                        defaults={
                            'name': f'Classroom {room_number}',
                            'room_type': 'classroom',
                            'floor': floor,
                            'capacity': 30 + (room_num * 5),
                            'exam_capacity': 25 + (room_num * 5),
                            'has_projector': True,
                            'has_whiteboard': True,
                            'is_schedulable': True,
                            'is_accessible': True,
                            'is_active': True,
                        }
                    )
                    rooms.append(room)

        self.stdout.write(self.style.SUCCESS(f'  - {len(rooms)} rooms created'))

        # =====================================================================
        # 3. TIME BLOCKS
        # =====================================================================
        self.stdout.write('Creating time blocks...')
        time_blocks = []

        time_block_data = [
            {'code': 'MWF-9AM', 'name': 'MWF 9:00-9:50 AM', 'start': time(9, 0), 'end': time(9, 50), 'days': 'monday,wednesday,friday', 'duration': 50},
            {'code': 'MWF-10AM', 'name': 'MWF 10:00-10:50 AM', 'start': time(10, 0), 'end': time(10, 50), 'days': 'monday,wednesday,friday', 'duration': 50},
            {'code': 'TR-2PM', 'name': 'TR 2:00-3:15 PM', 'start': time(14, 0), 'end': time(15, 15), 'days': 'tuesday,thursday', 'duration': 75},
            {'code': 'TR-3:30PM', 'name': 'TR 3:30-4:45 PM', 'start': time(15, 30), 'end': time(16, 45), 'days': 'tuesday,thursday', 'duration': 75},
        ]

        for data in time_block_data:
            tb, created = TimeBlock.objects.get_or_create(
                university=university,
                code=data['code'],
                defaults={
                    'name': data['name'],
                    'start_time': data['start'],
                    'end_time': data['end'],
                    'days_of_week': data['days'],
                    'duration_minutes': data['duration'],
                    'is_active': True,
                }
            )
            time_blocks.append(tb)

        self.stdout.write(self.style.SUCCESS(f'  - {len(time_blocks)} time blocks created'))

        # =====================================================================
        # 4. COURSE OFFERINGS
        # =====================================================================
        self.stdout.write('Creating course offerings...')
        offerings = []

        for idx, course in enumerate(courses[:3], 1):
            offering, created = CourseOffering.objects.get_or_create(
                course=course,
                academic_term=current_term,
                offering_number=f'OFF{idx:03d}',
                defaults={
                    'coordinator': faculty_members[0] if faculty_members else None,
                    'total_seats': 0,
                    'total_enrolled': 0,
                    'total_waitlisted': 0,
                    'status': 'open',
                    'is_active': True,
                    'is_online': False,
                    'is_hybrid': False,
                    'created_by': admin_user,
                }
            )
            offerings.append(offering)

        self.stdout.write(self.style.SUCCESS(f'  - {len(offerings)} course offerings created'))

        # =====================================================================
        # 5. COURSE SECTIONS
        # =====================================================================
        self.stdout.write('Creating course sections...')
        sections = []

        crn_counter = 10000  # Start CRN counter
        for offering in offerings:
            # Create 2 sections per offering
            for section_num in range(1, 3):
                crn_counter += 1
                section, created = CourseSection.objects.get_or_create(
                    course_offering=offering,
                    section_number=f'{section_num:03d}',
                    defaults={
                        'crn': f'{crn_counter}',
                        'delivery_mode': 'in_person',
                        'capacity': 30,
                        'enrolled_count': 0,
                        'waitlist_capacity': 10,
                        'waitlist_count': 0,
                        'requires_permission': False,
                        'requires_prerequisite_check': True,
                        'status': 'open',
                        'is_active': True,
                    }
                )
                sections.append(section)

                # Update offering total seats
                if created:
                    offering.total_seats += section.capacity
                    offering.save()

        self.stdout.write(self.style.SUCCESS(f'  - {len(sections)} course sections created'))

        # =====================================================================
        # 6. MEETING PATTERNS
        # =====================================================================
        self.stdout.write('Creating meeting patterns...')
        meeting_patterns = []

        for idx, section in enumerate(sections):
            # Alternate between MWF and TR patterns
            if idx % 2 == 0:
                days = 'monday,wednesday,friday'
                start = time(9, 0)
                end = time(9, 50)
            else:
                days = 'tuesday,thursday'
                start = time(14, 0)
                end = time(15, 15)

            mp, created = MeetingPattern.objects.get_or_create(
                course_section=section,
                meeting_type='lecture',
                defaults={
                    'start_time': start,
                    'end_time': end,
                    'days_of_week': days,
                    'room': rooms[idx % len(rooms)] if rooms else None,
                    'instructor': faculty_members[idx % len(faculty_members)] if faculty_members else None,
                    'is_active': True,
                }
            )
            meeting_patterns.append(mp)

        self.stdout.write(self.style.SUCCESS(f'  - {len(meeting_patterns)} meeting patterns created'))

        # =====================================================================
        # 7. FACULTY ASSIGNMENTS
        # =====================================================================
        self.stdout.write('Creating faculty assignments...')
        faculty_assignments = []

        for idx, section in enumerate(sections):
            fa, created = FacultyAssignment.objects.get_or_create(
                course_section=section,
                faculty=faculty_members[idx % len(faculty_members)],
                role='primary',
                defaults={
                    'credit_hours': Decimal('3.00'),
                    'percentage': 100,
                    'is_active': True,
                }
            )
            faculty_assignments.append(fa)

        self.stdout.write(self.style.SUCCESS(f'  - {len(faculty_assignments)} faculty assignments created'))

        # =====================================================================
        # SUMMARY
        # =====================================================================
        self.stdout.write(self.style.SUCCESS('\n✅ Phase 4 offering data seeding completed!'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(buildings)} buildings created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(rooms)} rooms created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(time_blocks)} time blocks created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(offerings)} course offerings created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(sections)} course sections created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(meeting_patterns)} meeting patterns created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(faculty_assignments)} faculty assignments created'))

