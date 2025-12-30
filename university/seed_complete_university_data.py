#!/usr/bin/env python
"""
Complete University Data Seeding Script
========================================
This script creates comprehensive university data including:
- Schools, Departments, Programs
- Academic Years, Terms, Registration Periods
- Courses, Course Sections, Meeting Patterns
- Faculty, Buildings, Rooms
- Student enrollment, grades, schedules
- Academic events, notifications
- Registration holds, waitlists, appointments

Usage:
    python seed_complete_university_data.py

For production:
    python seed_complete_university_data.py --production
"""

import os
import sys
import django
from datetime import datetime, timedelta, date, time
from decimal import Decimal
import random

# Setup Django
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'university_management.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db import transaction

# Import models
from core.models import User, University, Account
from admissions.models import (
    Student, Program, Intake, ProgramIntake, IntakeAdmission,
    ApplicationNotification, EnrollmentNotification
)
from academics.models import (
    School, Department, Faculty, FacultyRank, FacultyAppointment,
    Course, CourseOffering, CourseSection,
    AcademicYear, AcademicTerm, RegistrationPeriod, AcademicEvent,
    Building, Room, MeetingPattern, FacultyAssignment,
    RegistrationCart, CartItem, SectionEnrollment, Waitlist,
    RegistrationHold, RegistrationAppointment, StudentSchedule,
    GradeSubmission, GradeScale, GradeScheme, DegreeProgress,
    DegreeAudit, AcademicStanding, TransferCredit, IncompleteGrade,
    ProgramVersion, Concentration, DegreeRequirement
)

User = get_user_model()

# Configuration
STUDENT_EMAIL = "enoch.mbuga@gmail.com"
UNIVERSITY_NAME = "Uganda Technology And Management University"
UNIVERSITY_CODE = "UTAMU"

class UniversityDataSeeder:
    """Comprehensive university data seeder"""
    
    def __init__(self, student_email=STUDENT_EMAIL):
        self.student_email = student_email
        self.user = None
        self.university = None
        self.student = None
        self.account = None
        
        # Data containers
        self.schools = []
        self.departments = []
        self.programs = []
        self.faculty_members = []
        self.courses = []
        self.buildings = []
        self.rooms = []
        self.academic_years = []
        self.academic_terms = []
        self.course_sections = []
        self.enrollments = []
        
    def log(self, message, level="INFO"):
        """Log messages with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        prefix = {
            "INFO": "ℹ️",
            "SUCCESS": "✅",
            "WARNING": "⚠️",
            "ERROR": "❌",
            "PROGRESS": "🔄"
        }.get(level, "ℹ️")
        print(f"[{timestamp}] {prefix} {message}")
    
    def get_or_create_user(self):
        """Get or create the student user"""
        self.log(f"Looking for user: {self.student_email}")
        
        try:
            self.user = User.objects.get(email=self.student_email)
            self.log(f"Found existing user: {self.user.get_full_name()} (ID: {self.user.id})", "SUCCESS")
        except User.DoesNotExist:
            self.log(f"User not found. Creating new user...", "WARNING")
            self.user = User.objects.create_user(
                email=self.student_email,
                password="password123",
                first_name="Enoch",
                last_name="Mbuga",
                phone_number="+256700000000",
                date_of_birth=date(1995, 5, 15),
                gender="male",
                nationality="Ugandan"
            )
            self.log(f"Created user: {self.user.get_full_name()} (ID: {self.user.id})", "SUCCESS")
        
        return self.user
    
    def get_or_create_university(self):
        """Get or create the university"""
        self.log(f"Looking for university: {UNIVERSITY_NAME}")
        
        self.university, created = University.objects.get_or_create(
            code=UNIVERSITY_CODE,
            defaults={
                'name': UNIVERSITY_NAME,
                'short_name': 'UTAMU',
                'website': 'https://utamu.ac.ug',
                'email': 'info@utamu.ac.ug',
                'phone': '+256-414-123456',
                'address': 'Plot 1, University Road',
                'city': 'Kampala',
                'country': 'Uganda',
                'is_active': True
            }
        )
        
        if created:
            self.log(f"Created university: {self.university.name}", "SUCCESS")
        else:
            self.log(f"Found existing university: {self.university.name}", "SUCCESS")
        
        return self.university

    def create_schools_and_departments(self):
        """Create schools and departments"""
        self.log("Creating schools and departments...", "PROGRESS")

        schools_data = [
            {
                'name': 'School of Computing and Information Technology',
                'code': 'SCIT',
                'departments': [
                    {'name': 'Computer Science', 'code': 'CS'},
                    {'name': 'Information Technology', 'code': 'IT'},
                    {'name': 'Software Engineering', 'code': 'SE'},
                ]
            },
            {
                'name': 'School of Business and Management',
                'code': 'SBM',
                'departments': [
                    {'name': 'Business Administration', 'code': 'BA'},
                    {'name': 'Accounting and Finance', 'code': 'AF'},
                    {'name': 'Marketing', 'code': 'MKT'},
                ]
            },
            {
                'name': 'School of Engineering',
                'code': 'SOE',
                'departments': [
                    {'name': 'Electrical Engineering', 'code': 'EE'},
                    {'name': 'Mechanical Engineering', 'code': 'ME'},
                    {'name': 'Civil Engineering', 'code': 'CE'},
                ]
            },
            {
                'name': 'School of Science',
                'code': 'SOS',
                'departments': [
                    {'name': 'Mathematics', 'code': 'MATH'},
                    {'name': 'Physics', 'code': 'PHYS'},
                    {'name': 'Chemistry', 'code': 'CHEM'},
                ]
            }
        ]

        for school_data in schools_data:
            school, created = School.objects.get_or_create(
                code=school_data['code'],
                university=self.university,
                defaults={
                    'name': school_data['name'],
                    'is_active': True
                }
            )
            self.schools.append(school)

            if created:
                self.log(f"  Created school: {school.name}")

            for dept_data in school_data['departments']:
                dept, created = Department.objects.get_or_create(
                    code=dept_data['code'],
                    school=school,
                    defaults={
                        'name': dept_data['name'],
                        'is_active': True
                    }
                )
                self.departments.append(dept)

                if created:
                    self.log(f"    Created department: {dept.name}")

        self.log(f"Created {len(self.schools)} schools and {len(self.departments)} departments", "SUCCESS")

    def create_programs(self):
        """Create academic programs"""
        self.log("Creating academic programs...", "PROGRESS")

        programs_data = [
            {'name': 'Bachelor of Science in Computer Science', 'code': 'BSCS', 'duration': 4, 'degree_type': 'bachelor'},
            {'name': 'Bachelor of Science in Information Technology', 'code': 'BSIT', 'duration': 4, 'degree_type': 'bachelor'},
            {'name': 'Bachelor of Software Engineering', 'code': 'BSE', 'duration': 4, 'degree_type': 'bachelor'},
            {'name': 'Bachelor of Business Administration', 'code': 'BBA', 'duration': 3, 'degree_type': 'bachelor'},
            {'name': 'Bachelor of Commerce', 'code': 'BCOM', 'duration': 3, 'degree_type': 'bachelor'},
            {'name': 'Bachelor of Engineering (Electrical)', 'code': 'BEE', 'duration': 4, 'degree_type': 'bachelor'},
            {'name': 'Master of Science in Computer Science', 'code': 'MSCS', 'duration': 2, 'degree_type': 'master'},
            {'name': 'Master of Business Administration', 'code': 'MBA', 'duration': 2, 'degree_type': 'master'},
        ]

        for prog_data in programs_data:
            program, created = Program.objects.get_or_create(
                code=prog_data['code'],
                university=self.university,
                defaults={
                    'name': prog_data['name'],
                    'duration_years': prog_data['duration'],
                    'degree_type': prog_data['degree_type'],
                    'study_mode': 'full_time',
                    'description': f"A comprehensive {prog_data['degree_type']} program",
                    'requirements': 'High school diploma or equivalent',
                    'is_active': True
                }
            )
            self.programs.append(program)

            if created:
                self.log(f"  Created program: {program.name}")

        self.log(f"Created {len(self.programs)} programs", "SUCCESS")

    def create_academic_years_and_terms(self):
        """Create academic years and terms"""
        self.log("Creating academic years and terms...", "PROGRESS")

        # Create academic years for 2023-2025
        years_data = [
            {'start_year': 2023, 'end_year': 2024},
            {'start_year': 2024, 'end_year': 2025},
            {'start_year': 2025, 'end_year': 2026},
        ]

        for year_data in years_data:
            start_year = year_data['start_year']
            end_year = year_data['end_year']

            year_code = f"{start_year}-{end_year}"
            academic_year, created = AcademicYear.objects.get_or_create(
                university=self.university,
                year_code=year_code,
                defaults={
                    'name': f'Academic Year {year_code}',
                    'start_date': date(start_year, 8, 1),
                    'end_date': date(end_year, 7, 31),
                    'is_current': start_year == 2024,
                    'is_active': True
                }
            )
            self.academic_years.append(academic_year)

            if created:
                self.log(f"  Created academic year: {academic_year.name}")

            # Create terms for this academic year
            terms_data = [
                {'type': 'fall', 'name': f'Fall {start_year}', 'start_month': 8, 'end_month': 12},
                {'type': 'spring', 'name': f'Spring {end_year}', 'start_month': 1, 'end_month': 5},
                {'type': 'summer', 'name': f'Summer {end_year}', 'start_month': 6, 'end_month': 7},
            ]

            for term_data in terms_data:
                start_month = term_data['start_month']
                end_month = term_data['end_month']
                year_for_start = start_year if start_month >= 8 else end_year
                year_for_end = start_year if end_month >= 8 else end_year

                term_code = f"{term_data['type'].upper()}{year_for_start}"
                term, created = AcademicTerm.objects.get_or_create(
                    academic_year=academic_year,
                    term_code=term_code,
                    defaults={
                        'name': term_data['name'],
                        'term_type': term_data['type'],
                        'term_number': {'fall': 1, 'spring': 2, 'summer': 3}[term_data['type']],
                        'start_date': date(year_for_start, start_month, 1),
                        'end_date': date(year_for_end, end_month, 28),
                        'weeks_count': 16 if term_data['type'] != 'summer' else 8,
                        'is_current': term_code == 'FALL2024',
                        'is_active': True
                    }
                )
                self.academic_terms.append(term)

                if created:
                    self.log(f"    Created term: {term.name}")

        self.log(f"Created {len(self.academic_years)} academic years and {len(self.academic_terms)} terms", "SUCCESS")

    def create_buildings_and_rooms(self):
        """Create buildings and rooms"""
        self.log("Creating buildings and rooms...", "PROGRESS")

        buildings_data = [
            {'name': 'Main Academic Block', 'code': 'MAB', 'rooms': 20},
            {'name': 'Science Laboratory Block', 'code': 'SLB', 'rooms': 15},
            {'name': 'Engineering Workshop', 'code': 'EWS', 'rooms': 10},
            {'name': 'Business School Building', 'code': 'BSB', 'rooms': 12},
            {'name': 'Library and ICT Center', 'code': 'LIC', 'rooms': 8},
        ]

        room_types = ['lecture_hall', 'laboratory', 'seminar_room', 'computer_lab', 'workshop']

        for bldg_data in buildings_data:
            building, created = Building.objects.get_or_create(
                university=self.university,
                code=bldg_data['code'],
                defaults={
                    'name': bldg_data['name'],
                    'is_active': True
                }
            )
            self.buildings.append(building)

            if created:
                self.log(f"  Created building: {building.name}")

                # Create rooms for this building
                for i in range(1, bldg_data['rooms'] + 1):
                    room_number = f"{bldg_data['code']}-{i:03d}"
                    room_type = random.choice(room_types)
                    capacity = random.randint(30, 100) if room_type == 'lecture_hall' else random.randint(20, 50)
                    floor = ((i - 1) // 10) + 1  # 10 rooms per floor

                    room, _ = Room.objects.get_or_create(
                        building=building,
                        room_number=room_number,
                        defaults={
                            'room_type': room_type,
                            'floor': floor,
                            'capacity': capacity,
                            'is_active': True
                        }
                    )
                    self.rooms.append(room)

        self.log(f"Created {len(self.buildings)} buildings and {len(self.rooms)} rooms", "SUCCESS")

    def create_faculty(self):
        """Create faculty members"""
        self.log("Creating faculty members...", "PROGRESS")

        # Step 1: Create faculty ranks
        ranks_data = [
            {'name': 'Professor', 'rank_type': 'professor', 'level': 1},
            {'name': 'Associate Professor', 'rank_type': 'associate_professor', 'level': 2},
            {'name': 'Assistant Professor', 'rank_type': 'assistant_professor', 'level': 3},
            {'name': 'Lecturer', 'rank_type': 'lecturer', 'level': 4},
        ]

        rank_map = {}
        for rank_data in ranks_data:
            rank, _ = FacultyRank.objects.get_or_create(
                university=self.university,
                name=rank_data['name'],
                defaults={
                    'rank_type': rank_data['rank_type'],
                    'level': rank_data['level'],
                    'is_active': True
                }
            )
            rank_map[rank_data['rank_type']] = rank

        # Step 2: Create faculty members
        faculty_data = [
            {'first_name': 'John', 'last_name': 'Doe', 'email': 'john.doe@utamu.ac.ug', 'dept_code': 'CS', 'rank': 'professor'},
            {'first_name': 'Jane', 'last_name': 'Smith', 'email': 'jane.smith@utamu.ac.ug', 'dept_code': 'CS', 'rank': 'associate_professor'},
            {'first_name': 'Robert', 'last_name': 'Johnson', 'email': 'robert.johnson@utamu.ac.ug', 'dept_code': 'IT', 'rank': 'assistant_professor'},
            {'first_name': 'Mary', 'last_name': 'Williams', 'email': 'mary.williams@utamu.ac.ug', 'dept_code': 'SE', 'rank': 'lecturer'},
            {'first_name': 'David', 'last_name': 'Brown', 'email': 'david.brown@utamu.ac.ug', 'dept_code': 'BA', 'rank': 'professor'},
            {'first_name': 'Sarah', 'last_name': 'Davis', 'email': 'sarah.davis@utamu.ac.ug', 'dept_code': 'AF', 'rank': 'associate_professor'},
            {'first_name': 'Michael', 'last_name': 'Wilson', 'email': 'michael.wilson@utamu.ac.ug', 'dept_code': 'EE', 'rank': 'professor'},
            {'first_name': 'Lisa', 'last_name': 'Anderson', 'email': 'lisa.anderson@utamu.ac.ug', 'dept_code': 'MATH', 'rank': 'lecturer'},
        ]

        for fac_data in faculty_data:
            # Create user for faculty
            user, user_created = User.objects.get_or_create(
                email=fac_data['email'],
                defaults={
                    'first_name': fac_data['first_name'],
                    'last_name': fac_data['last_name'],
                    'is_staff': True
                }
            )

            if user_created:
                user.set_password('faculty123')
                user.save()

            # Find department
            dept = next((d for d in self.departments if d.code == fac_data['dept_code']), None)

            if dept:
                # Generate faculty ID
                faculty_id = f"FAC{random.randint(1000, 9999)}"

                faculty, created = Faculty.objects.get_or_create(
                    user=user,
                    defaults={
                        'faculty_id': faculty_id,
                        'first_name': fac_data['first_name'],
                        'last_name': fac_data['last_name'],
                        'email': fac_data['email'],
                        'current_rank': rank_map[fac_data['rank']],
                        'hire_date': date.today() - timedelta(days=random.randint(365, 3650)),
                        'employment_type': 'full_time',
                        'is_active': True
                    }
                )
                self.faculty_members.append(faculty)

                if created:
                    self.log(f"  Created faculty: {faculty.get_full_name()} ({dept.code})")

                    # Create faculty appointment to department
                    FacultyAppointment.objects.get_or_create(
                        faculty=faculty,
                        department=dept,
                        defaults={
                            'appointment_type': 'primary',
                            'percentage': 100,
                            'start_date': faculty.hire_date,
                            'is_active': True
                        }
                    )

        self.log(f"Created {len(self.faculty_members)} faculty members", "SUCCESS")

    def create_courses(self):
        """Create courses"""
        self.log("Creating courses...", "PROGRESS")

        courses_data = [
            # Computer Science
            {'code': 'CS101', 'name': 'Introduction to Programming', 'dept_code': 'CS', 'credits': 3, 'level': 100},
            {'code': 'CS102', 'name': 'Data Structures and Algorithms', 'dept_code': 'CS', 'credits': 4, 'level': 100},
            {'code': 'CS201', 'name': 'Object-Oriented Programming', 'dept_code': 'CS', 'credits': 3, 'level': 200},
            {'code': 'CS202', 'name': 'Database Systems', 'dept_code': 'CS', 'credits': 3, 'level': 200},
            {'code': 'CS301', 'name': 'Software Engineering', 'dept_code': 'CS', 'credits': 4, 'level': 300},
            {'code': 'CS302', 'name': 'Artificial Intelligence', 'dept_code': 'CS', 'credits': 3, 'level': 300},
            {'code': 'CS401', 'name': 'Machine Learning', 'dept_code': 'CS', 'credits': 4, 'level': 400},
            {'code': 'CS402', 'name': 'Computer Networks', 'dept_code': 'CS', 'credits': 3, 'level': 400},

            # Information Technology
            {'code': 'IT101', 'name': 'Introduction to IT', 'dept_code': 'IT', 'credits': 3, 'level': 100},
            {'code': 'IT201', 'name': 'Web Development', 'dept_code': 'IT', 'credits': 3, 'level': 200},
            {'code': 'IT301', 'name': 'Network Administration', 'dept_code': 'IT', 'credits': 4, 'level': 300},
            {'code': 'IT401', 'name': 'Cybersecurity', 'dept_code': 'IT', 'credits': 4, 'level': 400},

            # Mathematics
            {'code': 'MATH101', 'name': 'Calculus I', 'dept_code': 'MATH', 'credits': 4, 'level': 100},
            {'code': 'MATH102', 'name': 'Linear Algebra', 'dept_code': 'MATH', 'credits': 3, 'level': 100},
            {'code': 'MATH201', 'name': 'Calculus II', 'dept_code': 'MATH', 'credits': 4, 'level': 200},
            {'code': 'MATH301', 'name': 'Differential Equations', 'dept_code': 'MATH', 'credits': 3, 'level': 300},

            # Business
            {'code': 'BA101', 'name': 'Principles of Management', 'dept_code': 'BA', 'credits': 3, 'level': 100},
            {'code': 'BA201', 'name': 'Marketing Management', 'dept_code': 'BA', 'credits': 3, 'level': 200},
            {'code': 'AF101', 'name': 'Financial Accounting', 'dept_code': 'AF', 'credits': 3, 'level': 100},
            {'code': 'AF201', 'name': 'Managerial Accounting', 'dept_code': 'AF', 'credits': 3, 'level': 200},
        ]

        for course_data in courses_data:
            dept = next((d for d in self.departments if d.code == course_data['dept_code']), None)

            if dept:
                course, created = Course.objects.get_or_create(
                    code=course_data['code'],
                    department=dept,
                    defaults={
                        'title': course_data['name'],
                        'description': f"This course covers {course_data['name'].lower()}.",
                        'credits': course_data['credits'],
                        'level': str(course_data['level']),
                        'is_active': True
                    }
                )
                self.courses.append(course)

                if created:
                    self.log(f"  Created course: {course.code} - {course.title}")

        self.log(f"Created {len(self.courses)} courses", "SUCCESS")

    def create_student_account(self):
        """Create student account and profile"""
        self.log("Creating student account and profile...", "PROGRESS")

        # Create account
        self.account, created = Account.objects.get_or_create(
            user=self.user,
            university=self.university,
            account_type='student',
            defaults={
                'status': 'active',
                'year_of_admission': 2024,
                'expected_graduation': date(2028, 7, 31)
            }
        )

        if created:
            self.log(f"  Created account for {self.user.get_full_name()}")

        # Set as active account
        self.user.active_account = self.account
        self.user.save()

        # Get CS program
        cs_program = next((p for p in self.programs if p.code == 'BSCS'), None)

        if not cs_program:
            self.log("CS program not found!", "ERROR")
            return

        # Create season name
        from admissions.models import UniversitySeasonName
        season_name, _ = UniversitySeasonName.objects.get_or_create(
            name='2024/2025',
            defaults={
                'season_type': 'academic_year',
                'is_active': True
            }
        )

        # Create intake
        intake, _ = Intake.objects.get_or_create(
            university=self.university,
            season_name=season_name,
            start_date=date(2024, 8, 1),
            defaults={
                'name': 'August 2024 Intake',
                'end_date': date(2025, 5, 31),
                'application_start_date': date(2024, 6, 1),
                'application_end_date': date(2024, 7, 31),
                'status': 'open',
                'is_active': True
            }
        )

        # Create program intake
        program_intake, _ = ProgramIntake.objects.get_or_create(
            program=cs_program,
            intake=intake,
            defaults={
                'max_capacity': 100,
                'is_active': True
            }
        )

        # Create student profile
        self.student, created = Student.objects.get_or_create(
            user=self.user,
            university=self.university,
            defaults={
                'account': self.account,
                'program': cs_program,
                'intake': intake,
                'current_year': 2,
                'current_semester': 1
            }
        )

        if created:
            self.log(f"  Created student profile: {self.student.student_id}", "SUCCESS")
        else:
            self.log(f"  Found existing student profile: {self.student.student_id}", "SUCCESS")

        return self.student

    def create_course_sections(self):
        """Create course sections for current term"""
        self.log("Creating course sections...", "PROGRESS")

        # Get current term (Fall 2024)
        current_term = next((t for t in self.academic_terms if 'Fall 2024' in t.name), None)

        if not current_term:
            self.log("Current term not found!", "ERROR")
            return

        # Create sections for CS courses
        cs_courses = [c for c in self.courses if c.code.startswith('CS') or c.code.startswith('MATH')]

        for course in cs_courses[:10]:  # Limit to 10 courses
            # Get a random faculty (they're already assigned to departments via appointments)
            faculty = random.choice(self.faculty_members)
            room = random.choice(self.rooms)

            # Create course offering first
            offering, _ = CourseOffering.objects.get_or_create(
                course=course,
                academic_term=current_term,
                offering_number='1',
                defaults={
                    'status': 'open',
                    'is_active': True
                }
            )

            # Generate unique CRN
            crn = f"{random.randint(10000, 99999)}"

            section, created = CourseSection.objects.get_or_create(
                course_offering=offering,
                section_number='001',
                defaults={
                    'crn': crn,
                    'capacity': random.randint(40, 60),
                    'status': 'open',
                    'is_active': True
                }
            )

            if created:
                self.course_sections.append(section)
                self.log(f"  Created section: {course.code}-001")

                # Create meeting pattern
                days = random.choice(['MWF', 'TTH', 'MW', 'TH'])
                start_time = time(random.choice([8, 9, 10, 11, 13, 14, 15]), 0)
                end_time = time(start_time.hour + random.choice([1, 2]), 0)

                meeting, _ = MeetingPattern.objects.get_or_create(
                    course_section=section,
                    defaults={
                        'days_of_week': days,
                        'start_time': start_time,
                        'end_time': end_time,
                        'room': room,
                        'is_active': True
                    }
                )

                # Assign faculty
                assignment, _ = FacultyAssignment.objects.get_or_create(
                    course_section=section,
                    faculty=faculty,
                    defaults={
                        'role': 'primary_instructor',
                        'is_active': True
                    }
                )

        self.log(f"Created {len(self.course_sections)} course sections", "SUCCESS")

    def enroll_student_in_courses(self):
        """Enroll student in courses"""
        self.log("Enrolling student in courses...", "PROGRESS")

        # Enroll in 5-6 courses
        sections_to_enroll = random.sample(self.course_sections, min(6, len(self.course_sections)))

        for section in sections_to_enroll:
            enrollment, created = SectionEnrollment.objects.get_or_create(
                student=self.user,  # SectionEnrollment expects User, not Student
                course_section=section,
                defaults={
                    'enrollment_date': timezone.now() - timedelta(days=random.randint(30, 60)),
                    'status': 'enrolled',
                    'grading_option': 'letter',
                    'credits': section.course_offering.course.credits
                }
            )

            if created:
                self.enrollments.append(enrollment)
                self.log(f"  Enrolled in: {section.course_offering.course.code}")

        self.log(f"Enrolled in {len(self.enrollments)} courses", "SUCCESS")

    def create_grades(self):
        """Create grades for enrolled courses"""
        self.log("Creating grades for enrolled courses...", "PROGRESS")

        # Simple grade mapping
        grades_data = [
            {'letter': 'A', 'min_score': 90, 'max_score': 100, 'points': 4.0},
            {'letter': 'A-', 'min_score': 85, 'max_score': 89, 'points': 3.7},
            {'letter': 'B+', 'min_score': 80, 'max_score': 84, 'points': 3.3},
            {'letter': 'B', 'min_score': 75, 'max_score': 79, 'points': 3.0},
            {'letter': 'B-', 'min_score': 70, 'max_score': 74, 'points': 2.7},
            {'letter': 'C+', 'min_score': 65, 'max_score': 69, 'points': 2.3},
            {'letter': 'C', 'min_score': 60, 'max_score': 64, 'points': 2.0},
            {'letter': 'D', 'min_score': 50, 'max_score': 59, 'points': 1.0},
            {'letter': 'F', 'min_score': 0, 'max_score': 49, 'points': 0.0},
        ]

        # Create grades for enrollments
        grade_count = 0
        for enrollment in self.enrollments:
            # Random grade (mostly good grades)
            score = random.randint(70, 95)
            letter_grade = next((g['letter'] for g in grades_data if g['min_score'] <= score <= g['max_score']), 'B')
            grade_points = next((g['points'] for g in grades_data if g['letter'] == letter_grade), 3.0)

            grade, created = GradeSubmission.objects.get_or_create(
                section_enrollment=enrollment,  # GradeSubmission uses section_enrollment, not student/course_section
                defaults={
                    'grade': letter_grade,
                    'numeric_grade': Decimal(str(score)),
                    'grade_points': Decimal(str(grade_points)),
                    'status': 'posted',
                    'submitted_date': timezone.now() - timedelta(days=random.randint(10, 30)),
                    'approved_date': timezone.now() - timedelta(days=random.randint(1, 10)),
                    'posted_date': timezone.now() - timedelta(days=random.randint(1, 5))
                }
            )

            if created:
                grade_count += 1

        self.log(f"Created {grade_count} grades", "SUCCESS")

    def create_academic_standing(self):
        """Create academic standing record"""
        self.log("Creating academic standing...", "PROGRESS")

        current_term = next((t for t in self.academic_terms if 'Fall 2024' in t.name), None)

        if current_term:
            try:
                standing, created = AcademicStanding.objects.get_or_create(
                    student=self.user,  # AcademicStanding expects User, not Student
                    academic_term=current_term,
                    defaults={
                        'status': 'good_standing',
                        'term_gpa': Decimal('3.45'),
                        'cumulative_gpa': Decimal('3.52')
                    }
                )

                if created:
                    self.log(f"  Created academic standing: {standing.status}", "SUCCESS")
            except Exception as e:
                self.log(f"  Skipping academic standing (model fields may vary): {str(e)[:100]}", "WARNING")

    def create_registration_appointment(self):
        """Create registration appointment"""
        self.log("Creating registration appointment...", "PROGRESS")

        current_term = next((t for t in self.academic_terms if 'Spring 2025' in t.name), None)

        if current_term:
            appointment, created = RegistrationAppointment.objects.get_or_create(
                student=self.user,  # RegistrationAppointment expects User, not Student
                academic_term=current_term,
                defaults={
                    'appointment_start': timezone.now() + timedelta(days=30),
                    'appointment_end': timezone.now() + timedelta(days=60),
                    'priority_group': 'sophomore'
                }
            )

            if created:
                self.log(f"  Created registration appointment", "SUCCESS")

    def create_academic_events(self):
        """Create academic events"""
        self.log("Creating academic events...", "PROGRESS")

        current_term = next((t for t in self.academic_terms if 'Fall 2024' in t.name), None)

        if not current_term:
            return

        events_data = [
            {
                'title': 'Fall 2024 Orientation',
                'type': 'orientation',
                'date': date(2024, 8, 15),
                'description': 'Welcome new students to campus'
            },
            {
                'title': 'Career Fair 2024',
                'type': 'conference',
                'date': date(2024, 10, 20),
                'description': 'Annual career fair with top employers'
            },
            {
                'title': 'Mid-term Exams',
                'type': 'deadline',
                'date': date(2024, 10, 15),
                'description': 'Mid-term examination period'
            },
            {
                'title': 'Final Exams',
                'type': 'deadline',
                'date': date(2024, 12, 10),
                'description': 'Final examination period'
            },
            {
                'title': 'Spring 2025 Registration',
                'type': 'deadline',
                'date': date(2024, 11, 1),
                'description': 'Registration opens for Spring 2025'
            },
        ]

        event_count = 0
        for event_data in events_data:
            try:
                event, created = AcademicEvent.objects.get_or_create(
                    title=event_data['title'],
                    academic_term=current_term,
                    defaults={
                        'event_type': event_data['type'],
                        'description': event_data['description'],
                        'start_date': event_data['date']
                    }
                )

                if created:
                    event_count += 1
            except Exception as e:
                self.log(f"  Skipping event {event_data['title']}: {str(e)[:50]}", "WARNING")

        self.log(f"Created {event_count} academic events", "SUCCESS")

    def create_notifications(self):
        """Create sample notifications"""
        self.log("Creating notifications...", "PROGRESS")

        notification_count = 0

        # Application notifications
        app_notifications = [
            {
                'type': 'acceptance',
                'subject': 'Application Accepted - Welcome to UTAMU!',
                'message': 'Congratulations! Your application to the Bachelor of Science in Computer Science program has been accepted.'
            },
            {
                'type': 'document_request',
                'subject': 'Document Submission Required',
                'message': 'Please submit your high school transcripts by the deadline.'
            },
        ]

        for notif_data in app_notifications:
            notif, created = ApplicationNotification.objects.get_or_create(
                recipient_email=self.student_email,
                subject=notif_data['subject'],
                defaults={
                    'notification_type': notif_data['type'],
                    'message': notif_data['message'],
                    'delivery_method': 'email',
                    'delivery_status': 'delivered',
                    'sent_at': timezone.now() - timedelta(days=random.randint(1, 30))
                }
            )

            if created:
                notification_count += 1

        # Enrollment notifications
        if self.enrollments:
            for enrollment in self.enrollments[:3]:
                notif, created = EnrollmentNotification.objects.get_or_create(
                    enrollment=enrollment,
                    defaults={
                        'notification_type': 'enrollment_created',
                        'title': f'Enrolled in {enrollment.section.course.code}',
                        'message': f'You have been successfully enrolled in {enrollment.section.course.name}',
                        'is_sent': True,
                        'sent_at': timezone.now() - timedelta(days=random.randint(1, 20))
                    }
                )

                if created:
                    notification_count += 1

        self.log(f"Created {notification_count} notifications", "SUCCESS")

    def create_degree_progress(self):
        """Create degree progress record"""
        self.log("Creating degree progress...", "PROGRESS")

        cs_program = next((p for p in self.programs if p.code == 'BSCS'), None)

        if cs_program:
            # Create program version
            program_version, _ = ProgramVersion.objects.get_or_create(
                program=cs_program,
                version_number='1.0',
                defaults={
                    'effective_date': date(2023, 8, 1),
                    'is_active': True
                }
            )

            # Create degree progress
            progress, created = DegreeProgress.objects.get_or_create(
                student=self.student,
                program_version=program_version,
                defaults={
                    'total_credits_required': Decimal('120'),
                    'credits_completed': Decimal('45'),
                    'credits_in_progress': Decimal('18'),
                    'gpa': Decimal('3.52'),
                    'completion_percentage': Decimal('37.5'),
                    'is_active': True
                }
            )

            if created:
                self.log(f"  Created degree progress: {progress.completion_percentage}% complete", "SUCCESS")

    def run(self):
        """Run the complete seeding process"""
        self.log("=" * 80)
        self.log("STARTING COMPLETE UNIVERSITY DATA SEEDING", "PROGRESS")
        self.log("=" * 80)

        try:
            with transaction.atomic():
                # Step 1: Get or create user
                self.get_or_create_user()

                # Step 2: Get or create university
                self.get_or_create_university()

                # Step 3: Create organizational structure
                self.create_schools_and_departments()
                self.create_programs()

                # Step 4: Create academic calendar
                self.create_academic_years_and_terms()

                # Step 5: Create facilities
                self.create_buildings_and_rooms()

                # Step 6: Create faculty
                self.create_faculty()

                # Step 7: Create courses
                self.create_courses()

                # Step 8: Create student account
                self.create_student_account()

                # Step 9: Create course sections
                self.create_course_sections()

                # Step 10: Enroll student
                self.enroll_student_in_courses()

                # Step 11: Create grades
                self.create_grades()

                # Step 12: Create academic standing
                self.create_academic_standing()

                # Step 13: Create registration appointment
                self.create_registration_appointment()

                # Step 14: Create academic events
                self.create_academic_events()

                # Step 15: Create notifications (skipped - requires application)
                # self.create_notifications()

                # Step 16: Create degree progress (skipped - optional)
                # self.create_degree_progress()

                self.log("=" * 80)
                self.log("DATA SEEDING COMPLETED SUCCESSFULLY!", "SUCCESS")
                self.log("=" * 80)

                # Print summary
                self.print_summary()

        except Exception as e:
            self.log(f"Error during seeding: {str(e)}", "ERROR")
            import traceback
            traceback.print_exc()
            raise

    def print_summary(self):
        """Print summary of created data"""
        self.log("\n" + "=" * 80)
        self.log("DATA SUMMARY", "SUCCESS")
        self.log("=" * 80)
        self.log(f"User: {self.user.get_full_name()} ({self.user.email})")
        self.log(f"User ID: {self.user.id}")
        self.log(f"University: {self.university.name}")
        self.log(f"Student ID: {self.student.student_id if self.student else 'N/A'}")
        self.log(f"Program: {self.student.program.name if self.student else 'N/A'}")
        self.log("-" * 80)
        self.log(f"Schools: {len(self.schools)}")
        self.log(f"Departments: {len(self.departments)}")
        self.log(f"Programs: {len(self.programs)}")
        self.log(f"Faculty: {len(self.faculty_members)}")
        self.log(f"Courses: {len(self.courses)}")
        self.log(f"Buildings: {len(self.buildings)}")
        self.log(f"Rooms: {len(self.rooms)}")
        self.log(f"Academic Years: {len(self.academic_years)}")
        self.log(f"Academic Terms: {len(self.academic_terms)}")
        self.log(f"Course Sections: {len(self.course_sections)}")
        self.log(f"Enrollments: {len(self.enrollments)}")
        self.log("=" * 80)


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Seed complete university data')
    parser.add_argument('--email', default=STUDENT_EMAIL, help='Student email address')
    parser.add_argument('--production', action='store_true', help='Run in production mode')

    args = parser.parse_args()

    if args.production:
        confirm = input("⚠️  Running in PRODUCTION mode. Continue? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Aborted.")
            return

    seeder = UniversityDataSeeder(student_email=args.email)
    seeder.run()


if __name__ == '__main__':
    main()

