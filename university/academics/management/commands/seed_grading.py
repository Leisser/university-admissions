"""
Seed data for Phase 6: Grading & Assessment System
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from academics.models import (
    GradeScale,
    GradeScheme,
    GradeSubmission,
    GradeChange,
    IncompleteGrade,
    AcademicStanding,
    Assessment,
    AssessmentSubmission,
    SectionEnrollment,
    CourseSection,
    AcademicTerm,
)
from core.models import User, University


class Command(BaseCommand):
    help = 'Seed Phase 6: Grading & Assessment System data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing Phase 6 data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing Phase 6 data...')
            # Delete in reverse dependency order
            AssessmentSubmission.objects.all().delete()
            Assessment.objects.all().delete()
            AcademicStanding.objects.all().delete()
            IncompleteGrade.objects.all().delete()
            GradeChange.objects.all().delete()
            GradeSubmission.objects.all().delete()
            GradeScheme.objects.all().delete()
            GradeScale.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('✓ Cleared existing data'))

        # Get university
        university = University.objects.first()
        if not university:
            self.stdout.write(self.style.ERROR('No university found.'))
            return

        # Get current term
        current_term = AcademicTerm.objects.filter(is_current=True).first()
        if not current_term:
            self.stdout.write(self.style.ERROR('No current term found. Run seed_calendar first.'))
            return

        # Get users
        users = User.objects.all()[:5]
        if not users.exists():
            self.stdout.write(self.style.ERROR('No users found.'))
            return

        # Get course sections
        sections = CourseSection.objects.filter(
            course_offering__academic_term=current_term
        )[:3]
        if not sections.exists():
            self.stdout.write(self.style.ERROR('No course sections found. Run seed_offerings first.'))
            return

        self.stdout.write('Creating Phase 6 data...')

        # 1. Grade Scale
        self.stdout.write('Creating grade scale...')
        grade_scale, created = GradeScale.objects.get_or_create(
            university=university,
            code='LETTER',
            defaults={
                'name': 'Standard Letter Grade',
                'scale_type': 'letter',
                'description': 'Standard A-F letter grading scale',
                'min_value': Decimal('0.00'),
                'max_value': Decimal('4.00'),
                'is_default': True,
            }
        )
        if created:
            self.stdout.write(f'  ✓ Created grade scale: {grade_scale}')

            # 2. Grade Schemes
            self.stdout.write('Creating grade schemes...')
            grades = [
                ('A', Decimal('4.000'), Decimal('93.00'), Decimal('100.00'), 0),
                ('A-', Decimal('3.700'), Decimal('90.00'), Decimal('92.99'), 1),
                ('B+', Decimal('3.300'), Decimal('87.00'), Decimal('89.99'), 2),
                ('B', Decimal('3.000'), Decimal('83.00'), Decimal('86.99'), 3),
                ('B-', Decimal('2.700'), Decimal('80.00'), Decimal('82.99'), 4),
                ('C+', Decimal('2.300'), Decimal('77.00'), Decimal('79.99'), 5),
                ('C', Decimal('2.000'), Decimal('73.00'), Decimal('76.99'), 6),
                ('C-', Decimal('1.700'), Decimal('70.00'), Decimal('72.99'), 7),
                ('D+', Decimal('1.300'), Decimal('67.00'), Decimal('69.99'), 8),
                ('D', Decimal('1.000'), Decimal('63.00'), Decimal('66.99'), 9),
                ('D-', Decimal('0.700'), Decimal('60.00'), Decimal('62.99'), 10),
                ('F', Decimal('0.000'), Decimal('0.00'), Decimal('59.99'), 11),
            ]
            
            for grade, points, min_pct, max_pct, order in grades:
                scheme, scheme_created = GradeScheme.objects.get_or_create(
                    grade_scale=grade_scale,
                    grade=grade,
                    defaults={
                        'grade_points': points,
                        'min_percentage': min_pct,
                        'max_percentage': max_pct,
                        'is_passing': grade != 'F',
                        'counts_toward_gpa': True,
                        'display_order': order,
                    }
                )
                if scheme_created:
                    self.stdout.write(f'    ✓ Created grade scheme: {grade}')

        # 3. Section Enrollments (if not exist)
        self.stdout.write('Creating section enrollments...')
        enrollments = []
        for i, user in enumerate(users[:3]):
            for section in sections[:2]:
                enrollment, created = SectionEnrollment.objects.get_or_create(
                    course_section=section,
                    student=user,
                    defaults={
                        'enrollment_date': timezone.now() - timedelta(days=30),
                        'status': 'enrolled',
                        'grading_option': 'letter',
                        'credits': Decimal('3.00'),
                    }
                )
                if created:
                    enrollments.append(enrollment)
                    self.stdout.write(f'  ✓ Created enrollment for {user}')

        # Get all enrollments
        all_enrollments = SectionEnrollment.objects.filter(
            course_section__in=sections,
            student__in=users
        )[:6]

        # 4. Grade Submissions
        self.stdout.write('Creating grade submissions...')
        grade_submissions = []
        grades_to_assign = ['A', 'A-', 'B+', 'B', 'B-', 'C+']
        for i, enrollment in enumerate(all_enrollments):
            grade = grades_to_assign[i % len(grades_to_assign)]
            scheme = GradeScheme.objects.filter(grade_scale=grade_scale, grade=grade).first()

            submission, created = GradeSubmission.objects.get_or_create(
                section_enrollment=enrollment,
                defaults={
                    'grade': grade,
                    'grade_points': scheme.grade_points if scheme else Decimal('3.000'),
                    'numeric_grade': scheme.min_percentage if scheme else Decimal('85.00'),
                    'status': 'posted',
                    'submitted_by': users[0],
                    'submitted_date': timezone.now() - timedelta(days=5),
                    'approved_by': users[0],
                    'approved_date': timezone.now() - timedelta(days=3),
                    'posted_date': timezone.now() - timedelta(days=1),
                    'comments': f'Good work on {enrollment.course_section}',
                }
            )
            if created:
                grade_submissions.append(submission)
                self.stdout.write(f'  ✓ Created grade submission: {grade} for {enrollment.student}')

        # 5. Grade Change
        self.stdout.write('Creating grade change...')
        if grade_submissions:
            change, created = GradeChange.objects.get_or_create(
                grade_submission=grade_submissions[0],
                defaults={
                    'change_type': 'correction',
                    'old_grade': 'B+',
                    'new_grade': 'A',
                    'old_grade_points': Decimal('3.300'),
                    'new_grade_points': Decimal('4.000'),
                    'reason': 'Grading error - extra credit not counted',
                    'requested_by': users[0],
                    'status': 'approved',
                    'reviewed_by': users[1] if len(users) > 1 else users[0],
                    'reviewed_date': timezone.now() - timedelta(days=2),
                    'review_comments': 'Approved - calculation error confirmed',
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created grade change')

        # 6. Incomplete Grade
        self.stdout.write('Creating incomplete grade...')
        if len(grade_submissions) > 1:
            # Update one submission to be incomplete
            incomplete_submission = grade_submissions[1]
            incomplete_submission.grade = 'I'
            incomplete_submission.status = 'posted'
            incomplete_submission.save()

            incomplete, created = IncompleteGrade.objects.get_or_create(
                grade_submission=incomplete_submission,
                defaults={
                    'reason': 'Medical emergency - unable to complete final exam',
                    'work_remaining': 'Final exam and final project',
                    'original_deadline': (timezone.now() + timedelta(days=30)).date(),
                    'status': 'active',
                    'approved_by': users[0],
                    'approved_date': timezone.now() - timedelta(days=7),
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created incomplete grade')

        # 7. Academic Standing
        self.stdout.write('Creating academic standings...')
        standings = [
            ('good_standing', Decimal('3.450'), Decimal('3.450')),
            ('deans_list', Decimal('3.850'), Decimal('3.750')),
            ('probation', Decimal('1.850'), Decimal('2.100')),
        ]

        for i, (standing, term_gpa, cum_gpa) in enumerate(standings[:len(users)]):
            academic_standing, created = AcademicStanding.objects.get_or_create(
                student=users[i],
                academic_term=current_term,
                defaults={
                    'standing': standing,
                    'term_gpa': term_gpa,
                    'cumulative_gpa': cum_gpa,
                    'term_credits_attempted': Decimal('12.00'),
                    'term_credits_earned': Decimal('12.00') if standing != 'probation' else Decimal('9.00'),
                    'cumulative_credits_earned': Decimal('45.00'),
                    'determination_date': timezone.now().date(),
                    'determined_by': users[0],
                    'reason': f'Based on term GPA of {term_gpa}',
                    'notification_sent': True,
                    'notification_sent_date': timezone.now() - timedelta(days=1),
                }
            )
            if created:
                self.stdout.write(f'  ✓ Created academic standing: {standing} for {users[i]}')

        # 8. Assessments
        self.stdout.write('Creating assessments...')
        assessment_types = [
            ('midterm', 'Midterm Exam', Decimal('100.00'), Decimal('25.00')),
            ('final', 'Final Exam', Decimal('150.00'), Decimal('35.00')),
            ('project', 'Course Project', Decimal('100.00'), Decimal('20.00')),
        ]

        assessments = []
        for section in sections[:2]:
            for i, (atype, title, max_points, weight) in enumerate(assessment_types):
                assessment, created = Assessment.objects.get_or_create(
                    course_section=section,
                    title=title,
                    defaults={
                        'assessment_type': atype,
                        'description': f'{title} for {section.course_offering.course.code}',
                        'max_points': max_points,
                        'weight': weight,
                        'assigned_date': (timezone.now() - timedelta(days=20+i*10)).date(),
                        'due_date': timezone.now() + timedelta(days=10+i*10),
                        'is_published': True,
                        'is_required': True,
                        'created_by': users[0],
                    }
                )
                if created:
                    assessments.append(assessment)
                    self.stdout.write(f'  ✓ Created assessment: {title} for {section}')

        # 9. Assessment Submissions
        self.stdout.write('Creating assessment submissions...')
        for assessment in assessments[:3]:
            for user in users[:2]:
                submission, created = AssessmentSubmission.objects.get_or_create(
                    assessment=assessment,
                    student=user,
                    defaults={
                        'status': 'graded',
                        'submission_text': f'Submission for {assessment.title}',
                        'submitted_date': timezone.now() - timedelta(days=5),
                        'is_late': False,
                        'points_earned': assessment.max_points * Decimal('0.85'),
                        'percentage': Decimal('85.00'),
                        'feedback': 'Good work! Well organized and thorough.',
                        'graded_by': users[0],
                        'graded_date': timezone.now() - timedelta(days=2),
                    }
                )
                if created:
                    self.stdout.write(f'  ✓ Created assessment submission for {user}')

        # Summary
        self.stdout.write(self.style.SUCCESS('\n=== Phase 6 Seeding Complete ==='))
        self.stdout.write(f'Grade Scales: {GradeScale.objects.count()}')
        self.stdout.write(f'Grade Schemes: {GradeScheme.objects.count()}')
        self.stdout.write(f'Grade Submissions: {GradeSubmission.objects.count()}')
        self.stdout.write(f'Grade Changes: {GradeChange.objects.count()}')
        self.stdout.write(f'Incomplete Grades: {IncompleteGrade.objects.count()}')
        self.stdout.write(f'Academic Standings: {AcademicStanding.objects.count()}')
        self.stdout.write(f'Assessments: {Assessment.objects.count()}')
        self.stdout.write(f'Assessment Submissions: {AssessmentSubmission.objects.count()}')

