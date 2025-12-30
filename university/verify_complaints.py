import os
import django
import sys

# Setup Django environment
sys.path.append('/Users/mc/flutterProjects/admission/university')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'university_management.settings')
django.setup()

from django.contrib.auth import get_user_model
from core.models import University
from academics.models.organization import School, Faculty
from complaints.models import Complaint

User = get_user_model()

def verify_complaints():
    print("Verifying Complaints App...")
    
    # Get or create a test user
    user, created = User.objects.get_or_create(
        email='test_complainer@example.com',
        defaults={
            'first_name': 'Test',
            'last_name': 'Complainer',
            'password': 'password123'
        }
    )
    print(f"User: {user}")

    # Get or create a university
    university = University.objects.first()
    if not university:
        print("No university found. Creating one.")
        university = University.objects.create(
            name="Test University",
            code="TESTUNI",
            domain="testuni.edu",
            address="Test Address",
            phone="1234567890",
            email="info@testuni.edu"
        )
    print(f"University: {university}")

    # Get or create a school (Branch)
    school = School.objects.filter(university=university).first()
    if not school:
        print("No school found. Creating one.")
        school = School.objects.create(
            university=university,
            name="Test School",
            code="TESTSCH"
        )
    print(f"School (Branch): {school}")

    # Get or create a faculty member
    faculty_user, _ = User.objects.get_or_create(
        email='faculty@example.com',
        defaults={'first_name': 'Dr.', 'last_name': 'Faculty'}
    )
    
    # Check if faculty profile exists for this user
    if hasattr(faculty_user, 'faculty_profile'):
        faculty = faculty_user.faculty_profile
    else:
        # Check if faculty_id exists
        faculty = Faculty.objects.filter(faculty_id="FAC001").first()
        if faculty:
             # If faculty exists but not linked to this user (shouldn't happen with OneToOne but just in case)
             print(f"Found faculty with ID FAC001: {faculty}")
        else:
            print("No faculty found. Creating one.")
            # Need a rank first
            from academics.models.organization import FacultyRank
            rank, _ = FacultyRank.objects.get_or_create(
                university=university,
                name="Professor",
                defaults={'rank_type': 'professor', 'level': 1}
            )
            faculty = Faculty.objects.create(
                user=faculty_user,
                faculty_id="FAC001",
                first_name="Dr.",
                last_name="Faculty",
                email="faculty@example.com",
                hire_date="2020-01-01",
                current_rank=rank
            )
    print(f"Faculty: {faculty}")

    # 1. Test Complaint about User
    c1 = Complaint.objects.create(
        complainer=user,
        university=university,
        category='user',
        target_user=faculty_user,
        title="User Complaint",
        description="Complaint about a user."
    )
    print(f"Created: {c1}")

    # 2. Test Complaint about University
    c2 = Complaint.objects.create(
        complainer=user,
        university=university,
        category='university',
        target_university=university,
        title="University Complaint",
        description="Complaint about the university."
    )
    print(f"Created: {c2}")

    # 3. Test Complaint about Branch (School)
    c3 = Complaint.objects.create(
        complainer=user,
        university=university,
        category='branch',
        target_school=school,
        title="Branch Complaint",
        description="Complaint about a branch."
    )
    print(f"Created: {c3}")

    # 4. Test Complaint about Faculty
    c4 = Complaint.objects.create(
        complainer=user,
        university=university,
        category='faculty',
        target_faculty=faculty,
        title="Faculty Complaint",
        description="Complaint about a faculty member."
    )
    print(f"Created: {c4}")

    print("\nAll complaints created successfully!")

if __name__ == '__main__':
    try:
        verify_complaints()
    except Exception as e:
        print(f"Verification failed: {e}")
        import traceback
        traceback.print_exc()
