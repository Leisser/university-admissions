"""
Management command to seed Phase 2 curriculum data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import University, User
from admissions.models import Program, Student
from academics.models import (
    # Phase 1
    School, Department, Course,
    # Phase 2
    ProgramVersion, Concentration, ProgramConcentration, AcademicPlan, PlanCourse,
    RequirementCategory, DegreeRequirement, CourseRequirement, CreditRequirement,
    GPARequirement, SpecialRequirement,
    TransferInstitution, CourseArticulation, TransferCredit,
    DegreeAudit, AuditRequirementStatus, WhatIfAnalysis,
)
from datetime import date, timedelta
from decimal import Decimal


class Command(BaseCommand):
    help = 'Seed Phase 2 curriculum management data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--university',
            type=str,
            help='University uni_id to seed data for',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing Phase 2 data before seeding',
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

        self.stdout.write(self.style.SUCCESS('Starting Phase 2 curriculum data seeding...'))
        self.stdout.write(f'Seeding data for: {university.name}')

        # Clear existing data if requested
        if clear_data:
            self.stdout.write(self.style.WARNING('Clearing existing Phase 2 data...'))
            ProgramConcentration.objects.all().delete()
            PlanCourse.objects.all().delete()
            AcademicPlan.objects.all().delete()
            Concentration.objects.all().delete()
            CourseArticulation.objects.all().delete()
            TransferInstitution.objects.all().delete()
            CourseRequirement.objects.all().delete()
            CreditRequirement.objects.all().delete()
            GPARequirement.objects.all().delete()
            SpecialRequirement.objects.all().delete()
            DegreeRequirement.objects.all().delete()
            RequirementCategory.objects.all().delete()
            ProgramVersion.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Existing data cleared!'))

        # Get or create admin user
        admin_user = User.objects.filter(is_superuser=True).first()
        
        # Get existing data from Phase 1
        programs = Program.objects.filter(university=university)
        if not programs.exists():
            self.stdout.write(self.style.WARNING('No programs found. Please run seed_academics first.'))
            return
        
        courses = Course.objects.filter(department__school__university=university)
        if not courses.exists():
            self.stdout.write(self.style.WARNING('No courses found. Please run seed_academics first.'))
            return

        # =====================================================================
        # 1. PROGRAM VERSIONS
        # =====================================================================
        self.stdout.write('Creating program versions...')
        program_versions = []
        
        for program in programs[:3]:  # First 3 programs
            # Current version
            pv1, created = ProgramVersion.objects.get_or_create(
                program=program,
                version_number='2024.1',
                defaults={
                    'version_name': 'Current Curriculum',
                    'effective_date': date(2024, 1, 1),
                    'total_credits_required': 120 if program.degree_type == 'bachelor' else 60,
                    'minimum_gpa': Decimal('2.0'),
                    'maximum_years_to_complete': 6 if program.degree_type == 'bachelor' else 3,
                    'catalog_description': f'Current curriculum for {program.name}',
                    'learning_outcomes': 'Students will demonstrate proficiency in core concepts and practical applications.',
                    'is_active': True,
                    'is_current': True,
                    'approved_by': admin_user,
                    'approved_date': date(2024, 1, 1),
                    'created_by': admin_user,
                }
            )
            program_versions.append(pv1)

            # Previous version
            pv2, created = ProgramVersion.objects.get_or_create(
                program=program,
                version_number='2023.1',
                defaults={
                    'version_name': 'Previous Curriculum',
                    'effective_date': date(2023, 1, 1),
                    'end_date': date(2023, 12, 31),
                    'total_credits_required': 120 if program.degree_type == 'bachelor' else 60,
                    'minimum_gpa': Decimal('2.0'),
                    'maximum_years_to_complete': 6 if program.degree_type == 'bachelor' else 3,
                    'is_active': False,
                    'is_current': False,
                    'created_by': admin_user,
                }
            )
            program_versions.append(pv2)

        self.stdout.write(self.style.SUCCESS(f'  - {len(program_versions)} program versions created'))

        # =====================================================================
        # 2. CONCENTRATIONS
        # =====================================================================
        self.stdout.write('Creating concentrations...')
        concentrations = []
        
        concentration_data = [
            {'code': 'AI', 'name': 'Artificial Intelligence', 'min_credits': 18},
            {'code': 'CYBER', 'name': 'Cybersecurity', 'min_credits': 18},
            {'code': 'DATA', 'name': 'Data Science', 'min_credits': 18},
            {'code': 'WEB', 'name': 'Web Development', 'min_credits': 15},
        ]
        
        for data in concentration_data:
            conc, created = Concentration.objects.get_or_create(
                code=data['code'],
                defaults={
                    'name': data['name'],
                    'description': f'Specialization in {data["name"]}',
                    'minimum_credits': data['min_credits'],
                    'maximum_credits': 24,
                    'is_active': True,
                }
            )
            concentrations.append(conc)

        self.stdout.write(self.style.SUCCESS(f'  - {len(concentrations)} concentrations created'))

        # =====================================================================
        # 3. PROGRAM CONCENTRATIONS
        # =====================================================================
        self.stdout.write('Creating program concentrations...')
        program_concentrations = []
        
        for pv in program_versions[:2]:  # Only current versions
            if pv.is_current:
                for i, conc in enumerate(concentrations[:2]):
                    pc = ProgramConcentration.objects.create(
                        program_version=pv,
                        concentration=conc,
                        is_required=False,
                        is_default=(i == 0),
                        max_students=50,
                        prerequisite_gpa=Decimal('2.5'),
                        prerequisite_credits=30,
                        is_active=True,
                    )
                    program_concentrations.append(pc)

        self.stdout.write(self.style.SUCCESS(f'  - {len(program_concentrations)} program concentrations created'))

        # =====================================================================
        # 4. ACADEMIC PLANS
        # =====================================================================
        self.stdout.write('Creating academic plans...')
        academic_plans = []

        for pv in program_versions[:1]:  # Only first current version
            if pv.is_current:
                # Standard 4-year plan
                plan1 = AcademicPlan.objects.create(
                    program_version=pv,
                    name='Standard 4-Year Plan',
                    plan_type='standard',
                    description='Traditional 4-year completion path',
                    total_terms=8,
                    years_to_complete=Decimal('4.0'),
                    total_credits=120,
                    recommended_for='Full-time students',
                    is_active=True,
                    is_default=True,
                    created_by=admin_user,
                )
                academic_plans.append(plan1)

                # Add some courses to the plan
                available_courses = list(courses[:6])
                for i, course in enumerate(available_courses):
                    year = (i // 2) + 1
                    term = (i % 2) + 1
                    PlanCourse.objects.create(
                        academic_plan=plan1,
                        course=course,
                        term_number=term,
                        year_number=year,
                        course_type='required' if i < 4 else 'elective',
                        is_required=(i < 4),
                        sequence_order=i,
                    )

        self.stdout.write(self.style.SUCCESS(f'  - {len(academic_plans)} academic plans created'))

        # =====================================================================
        # 5. REQUIREMENT CATEGORIES
        # =====================================================================
        self.stdout.write('Creating requirement categories...')
        categories = []

        category_data = [
            {'code': 'CORE', 'name': 'Core Requirements', 'type': 'core'},
            {'code': 'MAJOR', 'name': 'Major Requirements', 'type': 'major'},
            {'code': 'GENED', 'name': 'General Education', 'type': 'general_ed'},
            {'code': 'ELEC', 'name': 'Electives', 'type': 'elective'},
        ]

        for i, data in enumerate(category_data):
            cat = RequirementCategory.objects.create(
                code=data['code'],
                name=data['name'],
                category_type=data['type'],
                description=f'{data["name"]} for degree completion',
                display_order=i,
                is_active=True,
            )
            categories.append(cat)

        self.stdout.write(self.style.SUCCESS(f'  - {len(categories)} requirement categories created'))

        # =====================================================================
        # 6. DEGREE REQUIREMENTS
        # =====================================================================
        self.stdout.write('Creating degree requirements...')
        degree_requirements = []

        for pv in program_versions[:1]:  # Only first current version
            if pv.is_current:
                for cat in categories:
                    # Course requirement
                    dr1 = DegreeRequirement.objects.create(
                        program_version=pv,
                        category=cat,
                        name=f'{cat.name} Courses',
                        requirement_type='course',
                        description=f'Complete required courses in {cat.name}',
                        is_required=True,
                        can_waive=False,
                        is_active=True,
                    )
                    degree_requirements.append(dr1)

                    # Add course requirement details
                    CourseRequirement.objects.create(
                        degree_requirement=dr1,
                        selection_type='choose_credits',
                        credits_required=30 if cat.code == 'MAJOR' else 15,
                    )

                    # Credit requirement
                    dr2 = DegreeRequirement.objects.create(
                        program_version=pv,
                        category=cat,
                        name=f'{cat.name} Credits',
                        requirement_type='credit',
                        description=f'Minimum credits in {cat.name}',
                        is_required=True,
                        can_waive=False,
                        is_active=True,
                    )
                    degree_requirements.append(dr2)

                    CreditRequirement.objects.create(
                        degree_requirement=dr2,
                        credit_type='category',
                        minimum_credits=30 if cat.code == 'MAJOR' else 15,
                        category=cat,
                    )

                # GPA requirement
                dr_gpa = DegreeRequirement.objects.create(
                    program_version=pv,
                    category=categories[0],
                    name='Minimum GPA',
                    requirement_type='gpa',
                    description='Maintain minimum GPA for graduation',
                    is_required=True,
                    can_waive=False,
                    is_active=True,
                )
                degree_requirements.append(dr_gpa)

                GPARequirement.objects.create(
                    degree_requirement=dr_gpa,
                    gpa_type='overall',
                    minimum_gpa=Decimal('2.0'),
                )

        self.stdout.write(self.style.SUCCESS(f'  - {len(degree_requirements)} degree requirements created'))

        # =====================================================================
        # 7. TRANSFER INSTITUTIONS
        # =====================================================================
        self.stdout.write('Creating transfer institutions...')
        transfer_institutions = []

        institution_data = [
            {'code': 'MUK', 'name': 'Makerere University', 'type': 'university', 'country': 'Uganda'},
            {'code': 'KYU', 'name': 'Kyambogo University', 'type': 'university', 'country': 'Uganda'},
        ]

        for data in institution_data:
            inst = TransferInstitution.objects.create(
                code=data['code'],
                name=data['name'],
                institution_type=data['type'],
                country=data['country'],
                city='Kampala',
                is_accredited=True,
                has_articulation_agreement=True,
                agreement_start_date=date(2023, 1, 1),
                is_active=True,
            )
            transfer_institutions.append(inst)

        self.stdout.write(self.style.SUCCESS(f'  - {len(transfer_institutions)} transfer institutions created'))

        # =====================================================================
        # 8. COURSE ARTICULATIONS
        # =====================================================================
        self.stdout.write('Creating course articulations...')
        articulations = []

        if transfer_institutions and courses.exists():
            for inst in transfer_institutions[:1]:
                for i, course in enumerate(courses[:3]):
                    art = CourseArticulation.objects.create(
                        transfer_institution=inst,
                        external_course_code=f'EXT{100+i}',
                        external_course_name=f'External {course.title}',
                        external_credits=Decimal('3.0'),
                        internal_course=course,
                        is_exact_equivalent=True,
                        credit_percentage=100,
                        effective_date=date(2023, 1, 1),
                        approved_by=admin_user,
                        approved_date=date(2023, 1, 1),
                        is_active=True,
                    )
                    articulations.append(art)

        self.stdout.write(self.style.SUCCESS(f'  - {len(articulations)} course articulations created'))

        # =====================================================================
        # SUMMARY
        # =====================================================================
        self.stdout.write(self.style.SUCCESS('\n✅ Phase 2 curriculum data seeding completed!'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(program_versions)} program versions created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(concentrations)} concentrations created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(program_concentrations)} program concentrations created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(academic_plans)} academic plans created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(categories)} requirement categories created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(degree_requirements)} degree requirements created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(transfer_institutions)} transfer institutions created'))
        self.stdout.write(self.style.SUCCESS(f'  - {len(articulations)} course articulations created'))

