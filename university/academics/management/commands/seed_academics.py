"""
Management command to seed academic data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import University, User
from admissions.models import Program
from academics.models import (
    School, Department, FacultyRank, Faculty, FacultyAppointment,
    DepartmentLeadership, ResearchGroup, Course, CoursePrerequisite,
    PrerequisiteRule, CoursePrerequisiteGroup, CoursePrerequisiteItem,
    Corequisite, CourseLearningOutcome, CourseMaterial
)
from datetime import date


class Command(BaseCommand):
    help = 'Seed academic data (schools, departments, faculty, courses)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--university',
            type=str,
            help='University uni_id to seed data for',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting academic data seeding...'))
        
        # Get university
        university_id = options.get('university')
        if university_id:
            try:
                university = University.objects.get(uni_id=university_id)
            except University.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'University {university_id} not found'))
                return
        else:
            university = University.objects.first()
            if not university:
                self.stdout.write(self.style.ERROR('No universities found'))
                return
        
        self.stdout.write(f'Seeding data for: {university.name}')
        
        # Create Faculty Ranks
        self.stdout.write('Creating faculty ranks...')
        ranks = self._create_faculty_ranks(university)
        
        # Create Schools
        self.stdout.write('Creating schools...')
        schools = self._create_schools(university)
        
        # Create Departments
        self.stdout.write('Creating departments...')
        departments = self._create_departments(schools)
        
        # Create Faculty
        self.stdout.write('Creating faculty members...')
        faculty_members = self._create_faculty(ranks, departments)
        
        # Create Research Groups
        self.stdout.write('Creating research groups...')
        self._create_research_groups(departments, faculty_members)
        
        # Create Courses
        self.stdout.write('Creating courses...')
        courses = self._create_courses(departments)
        
        # Create Prerequisites
        self.stdout.write('Creating prerequisites...')
        self._create_prerequisites(courses)
        
        # Create Learning Outcomes
        self.stdout.write('Creating learning outcomes...')
        self._create_learning_outcomes(courses)
        
        # Create Course Materials
        self.stdout.write('Creating course materials...')
        self._create_course_materials(courses)
        
        self.stdout.write(self.style.SUCCESS('✅ Academic data seeding completed!'))
        self.stdout.write(f'  - {len(schools)} schools created')
        self.stdout.write(f'  - {len(departments)} departments created')
        self.stdout.write(f'  - {len(faculty_members)} faculty members created')
        self.stdout.write(f'  - {len(courses)} courses created')

    def _create_faculty_ranks(self, university):
        """Create faculty rank definitions"""
        ranks_data = [
            {'name': 'Professor', 'rank_type': 'tenured', 'level': 1, 'requires_phd': True, 'requires_tenure': True},
            {'name': 'Associate Professor', 'rank_type': 'tenured', 'level': 2, 'requires_phd': True, 'requires_tenure': True},
            {'name': 'Assistant Professor', 'rank_type': 'tenure_track', 'level': 3, 'requires_phd': True, 'requires_tenure': False},
            {'name': 'Lecturer', 'rank_type': 'non_tenure', 'level': 4, 'requires_phd': False, 'requires_tenure': False},
            {'name': 'Senior Lecturer', 'rank_type': 'non_tenure', 'level': 4, 'requires_phd': False, 'requires_tenure': False},
            {'name': 'Adjunct Professor', 'rank_type': 'adjunct', 'level': 5, 'requires_phd': False, 'requires_tenure': False},
        ]
        
        ranks = []
        for rank_data in ranks_data:
            rank, created = FacultyRank.objects.get_or_create(
                university=university,
                name=rank_data['name'],
                defaults=rank_data
            )
            ranks.append(rank)
        
        return ranks

    def _create_schools(self, university):
        """Create schools/colleges"""
        schools_data = [
            {'code': 'ENG', 'name': 'School of Engineering', 'description': 'Engineering and Technology'},
            {'code': 'SCI', 'name': 'School of Science', 'description': 'Natural and Physical Sciences'},
            {'code': 'BUS', 'name': 'School of Business', 'description': 'Business and Management'},
            {'code': 'ART', 'name': 'School of Arts', 'description': 'Arts and Humanities'},
        ]
        
        schools = []
        for school_data in schools_data:
            school, created = School.objects.get_or_create(
                university=university,
                code=school_data['code'],
                defaults={
                    'name': school_data['name'],
                    'description': school_data['description'],
                    'established_date': date(2000, 1, 1),
                    'is_active': True,
                }
            )
            schools.append(school)
        
        return schools

    def _create_departments(self, schools):
        """Create departments within schools"""
        # Assuming schools = [Engineering, Science, Business, Arts]
        departments_data = [
            # Engineering
            {'school_idx': 0, 'code': 'CS', 'name': 'Computer Science'},
            {'school_idx': 0, 'code': 'EE', 'name': 'Electrical Engineering'},
            {'school_idx': 0, 'code': 'ME', 'name': 'Mechanical Engineering'},
            # Science
            {'school_idx': 1, 'code': 'MATH', 'name': 'Mathematics'},
            {'school_idx': 1, 'code': 'PHYS', 'name': 'Physics'},
            {'school_idx': 1, 'code': 'CHEM', 'name': 'Chemistry'},
            # Business
            {'school_idx': 2, 'code': 'ACCT', 'name': 'Accounting'},
            {'school_idx': 2, 'code': 'FIN', 'name': 'Finance'},
            # Arts
            {'school_idx': 3, 'code': 'ENG', 'name': 'English'},
            {'school_idx': 3, 'code': 'HIST', 'name': 'History'},
        ]

        departments = []
        for dept_data in departments_data:
            school = schools[dept_data['school_idx']]
            dept, created = Department.objects.get_or_create(
                school=school,
                code=dept_data['code'],
                defaults={
                    'name': dept_data['name'],
                    'established_date': date(2000, 1, 1),
                    'is_active': True,
                }
            )
            departments.append(dept)

        return departments

    def _create_faculty(self, ranks, departments):
        """Create sample faculty members"""
        # Create some users first
        faculty_data = [
            {'first_name': 'John', 'last_name': 'Smith', 'email': 'john.smith@university.edu', 'dept_idx': 0, 'rank_idx': 0},
            {'first_name': 'Jane', 'last_name': 'Doe', 'email': 'jane.doe@university.edu', 'dept_idx': 0, 'rank_idx': 1},
            {'first_name': 'Robert', 'last_name': 'Johnson', 'email': 'robert.johnson@university.edu', 'dept_idx': 1, 'rank_idx': 2},
            {'first_name': 'Mary', 'last_name': 'Williams', 'email': 'mary.williams@university.edu', 'dept_idx': 3, 'rank_idx': 1},
        ]

        faculty_members = []
        for idx, fac_data in enumerate(faculty_data):
            # Create user
            user, created = User.objects.get_or_create(
                email=fac_data['email'],
                defaults={
                    'first_name': fac_data['first_name'],
                    'last_name': fac_data['last_name'],
                }
            )
            if created:
                user.set_password('password123')  # Default password
                user.save()

            # Create faculty profile
            faculty, created = Faculty.objects.get_or_create(
                email=fac_data['email'],
                defaults={
                    'user': user,
                    'faculty_id': f'FAC{idx+1:04d}',
                    'first_name': fac_data['first_name'],
                    'last_name': fac_data['last_name'],
                    'current_rank': ranks[fac_data['rank_idx']],
                    'employment_type': 'full_time',
                    'hire_date': date(2015, 9, 1),
                    'is_tenured': fac_data['rank_idx'] < 2,
                    'status': 'active',
                }
            )

            # Create appointment
            if created:
                FacultyAppointment.objects.create(
                    faculty=faculty,
                    department=departments[fac_data['dept_idx']],
                    appointment_type='primary',
                    percentage=100,
                    start_date=date(2015, 9, 1),
                    is_active=True,
                )

            faculty_members.append(faculty)

        return faculty_members

    def _create_research_groups(self, departments, faculty_members):
        """Create research groups"""
        if len(departments) > 0 and len(faculty_members) > 0:
            ResearchGroup.objects.get_or_create(
                department=departments[0],
                name='AI and Machine Learning Lab',
                defaults={
                    'code': 'AIML',
                    'description': 'Research in artificial intelligence and machine learning',
                    'director': faculty_members[0] if faculty_members else None,
                    'is_active': True,
                }
            )

    def _create_courses(self, departments):
        """Create sample courses"""
        courses_data = [
            # CS Department
            {'dept_idx': 0, 'code': 'CS101', 'title': 'Introduction to Programming', 'level': '100', 'credits': 3},
            {'dept_idx': 0, 'code': 'CS102', 'title': 'Data Structures', 'level': '100', 'credits': 3},
            {'dept_idx': 0, 'code': 'CS201', 'title': 'Algorithms', 'level': '200', 'credits': 3},
            {'dept_idx': 0, 'code': 'CS301', 'title': 'Database Systems', 'level': '300', 'credits': 3},
            # Math Department
            {'dept_idx': 3, 'code': 'MATH101', 'title': 'Calculus I', 'level': '100', 'credits': 4},
            {'dept_idx': 3, 'code': 'MATH102', 'title': 'Calculus II', 'level': '100', 'credits': 4},
            {'dept_idx': 3, 'code': 'MATH201', 'title': 'Linear Algebra', 'level': '200', 'credits': 3},
        ]

        courses = []
        for course_data in courses_data:
            course, created = Course.objects.get_or_create(
                department=departments[course_data['dept_idx']],
                code=course_data['code'],
                defaults={
                    'title': course_data['title'],
                    'description': f'Course description for {course_data["title"]}',
                    'level': course_data['level'],
                    'credits': course_data['credits'],
                    'typical_delivery_mode': 'in_person',
                    'is_active': True,
                }
            )
            courses.append(course)

        return courses

    def _create_prerequisites(self, courses):
        """Create course prerequisites"""
        if len(courses) >= 4:
            # CS102 requires CS101
            CoursePrerequisite.objects.get_or_create(
                course=courses[1],  # CS102
                prerequisite_course=courses[0],  # CS101
                defaults={'min_grade': 'C', 'is_active': True}
            )

            # CS201 requires CS102
            CoursePrerequisite.objects.get_or_create(
                course=courses[2],  # CS201
                prerequisite_course=courses[1],  # CS102
                defaults={'min_grade': 'C', 'is_active': True}
            )

    def _create_learning_outcomes(self, courses):
        """Create learning outcomes for courses"""
        if len(courses) > 0:
            course = courses[0]  # CS101
            outcomes = [
                'Understand basic programming concepts',
                'Write simple programs in Python',
                'Debug and test code effectively',
            ]

            for idx, outcome in enumerate(outcomes, 1):
                CourseLearningOutcome.objects.get_or_create(
                    course=course,
                    outcome_number=idx,
                    defaults={
                        'description': outcome,
                        'outcome_type': 'skill',
                        'bloom_level': 'apply',
                        'display_order': idx,
                        'is_active': True,
                    }
                )

    def _create_course_materials(self, courses):
        """Create course materials"""
        if len(courses) > 0:
            course = courses[0]  # CS101
            CourseMaterial.objects.get_or_create(
                course=course,
                title='Python Programming: An Introduction to Computer Science',
                defaults={
                    'material_type': 'textbook',
                    'author': 'John Zelle',
                    'edition': '3rd',
                    'publisher': 'Franklin, Beedle & Associates',
                    'publication_year': 2016,
                    'isbn': '978-1590282755',
                    'requirement_level': 'required',
                    'estimated_cost': 75.00,
                    'is_active': True,
                }
            )

