"""
Django management command to seed FacultyOrganizational records
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from academics.models import FacultyOrganizational
from core.models import University
from datetime import date


class Command(BaseCommand):
    help = 'Seed FacultyOrganizational records (organizational units)'

    def handle(self, *args, **options):
        # Get or create a university
        university, created = University.objects.get_or_create(
            code='UTAMU',
            defaults={
                'name': 'Uganda Technology And Management University',
                'short_name': 'UTAMU',
                'is_active': True
            }
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Created university: {university.name}')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f'Using existing university: {university.name}')
            )

        # Define faculties to create
        faculties_data = [
            {
                'code': 'FOS',
                'name': 'Faculty of Science',
                'description': 'Faculty encompassing natural sciences, mathematics, and related disciplines.',
                'email': 'fos@university.edu',
                'phone': '+256 123 456 789',
                'website': 'https://university.edu/fos',
                'is_active': True,
                'established_date': date(2010, 1, 1)
            },
            {
                'code': 'FOE',
                'name': 'Faculty of Engineering',
                'description': 'Faculty covering all engineering disciplines including civil, mechanical, electrical, and computer engineering.',
                'email': 'foe@university.edu',
                'phone': '+256 123 456 790',
                'website': 'https://university.edu/foe',
                'is_active': True,
                'established_date': date(2011, 1, 1)
            },
            {
                'code': 'FOBM',
                'name': 'Faculty of Business and Management',
                'description': 'Faculty offering business administration, management, economics, and related programs.',
                'email': 'fobm@university.edu',
                'phone': '+256 123 456 791',
                'website': 'https://university.edu/fobm',
                'is_active': True,
                'established_date': date(2012, 1, 1)
            },
            {
                'code': 'FOCIT',
                'name': 'Faculty of Computing and Information Technology',
                'description': 'Faculty focused on computer science, information technology, and software engineering.',
                'email': 'focit@university.edu',
                'phone': '+256 123 456 792',
                'website': 'https://university.edu/focit',
                'is_active': True,
                'established_date': date(2013, 1, 1)
            },
            {
                'code': 'FOA',
                'name': 'Faculty of Arts',
                'description': 'Faculty covering humanities, social sciences, languages, and liberal arts.',
                'email': 'foa@university.edu',
                'phone': '+256 123 456 793',
                'website': 'https://university.edu/foa',
                'is_active': True,
                'established_date': date(2014, 1, 1)
            },
            {
                'code': 'FOSC',
                'name': 'Faculty of Social Sciences',
                'description': 'Faculty offering programs in psychology, sociology, political science, and related fields.',
                'email': 'fosc@university.edu',
                'phone': '+256 123 456 794',
                'website': 'https://university.edu/fosc',
                'is_active': True,
                'established_date': date(2015, 1, 1)
            },
            {
                'code': 'FOE',
                'name': 'Faculty of Education',
                'description': 'Faculty dedicated to teacher training and educational sciences.',
                'email': 'foe@university.edu',
                'phone': '+256 123 456 795',
                'website': 'https://university.edu/foe',
                'is_active': True,
                'established_date': date(2016, 1, 1)
            },
            {
                'code': 'FOL',
                'name': 'Faculty of Law',
                'description': 'Faculty offering legal studies and jurisprudence programs.',
                'email': 'fol@university.edu',
                'phone': '+256 123 456 796',
                'website': 'https://university.edu/fol',
                'is_active': True,
                'established_date': date(2017, 1, 1)
            }
        ]

        created_count = 0
        updated_count = 0

        for faculty_data in faculties_data:
            faculty, created = FacultyOrganizational.objects.get_or_create(
                university=university,
                code=faculty_data['code'],
                defaults={
                    'name': faculty_data['name'],
                    'description': faculty_data.get('description', ''),
                    'email': faculty_data.get('email', ''),
                    'phone': faculty_data.get('phone', ''),
                    'website': faculty_data.get('website', ''),
                    'is_active': faculty_data.get('is_active', True),
                    'established_date': faculty_data.get('established_date'),
                    'dean': None  # Dean will be assigned later
                }
            )

            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Created faculty: {faculty.name} ({faculty.code})'
                    )
                )
            else:
                # Update existing faculty with new data
                updated = False
                for key, value in faculty_data.items():
                    if key != 'code' and hasattr(faculty, key):
                        if getattr(faculty, key) != value:
                            setattr(faculty, key, value)
                            updated = True
                if updated:
                    faculty.save()
                    updated_count += 1
                    self.stdout.write(
                        self.style.WARNING(
                            f'↻ Updated faculty: {faculty.name} ({faculty.code})'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.NOTICE(
                            f'○ Faculty already exists: {faculty.name} ({faculty.code})'
                        )
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n✓ Successfully seeded {created_count} new faculties'
            )
        )
        if updated_count > 0:
            self.stdout.write(
                self.style.SUCCESS(f'  Updated {updated_count} existing faculties')
            )

        total_faculties = FacultyOrganizational.objects.filter(university=university).count()
        self.stdout.write(
            self.style.SUCCESS(f'Total faculties for {university.name}: {total_faculties}')
        )


