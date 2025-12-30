# Academic Management Module

## Overview
The Academic Management module provides comprehensive functionality for managing the academic structure of a university, including organizational hierarchy, course catalog, and course enhancements.

## Features

### 1. Organizational Hierarchy
- **Schools/Colleges** - Top-level academic divisions
- **Departments** - Academic departments within schools
- **Faculty Management** - Faculty profiles, ranks, and appointments
- **Leadership Tracking** - Department chairs, directors, and other leadership positions
- **Research Groups** - Research labs and groups within departments

### 2. Course Catalog
- **Course Master Data** - Comprehensive course information
- **Prerequisites** - Simple and complex prerequisite rules with AND/OR logic
- **Corequisites** - Courses that must be taken together
- **Course Equivalencies** - Transfer credit and course substitutions
- **Cross-Listings** - Courses listed under multiple departments

### 3. Course Enhancements
- **Learning Outcomes** - Course learning objectives with Bloom's taxonomy
- **Course Materials** - Textbooks, resources, and required materials
- **Placement Tests** - Placement test definitions and requirements
- **Prerequisite Waivers** - Student waiver requests and approvals
- **Prerequisite Checks** - Automated prerequisite validation
- **Office Hours** - Faculty office hours scheduling

## Models

### Organizational Models (7)
1. `School` - College/School divisions
2. `Department` - Academic departments
3. `FacultyRank` - Academic rank definitions
4. `Faculty` - Faculty member profiles
5. `FacultyAppointment` - Faculty-department assignments
6. `DepartmentLeadership` - Leadership positions
7. `ResearchGroup` - Research groups/labs

### Course Models (8)
1. `Course` - Master course catalog
2. `CoursePrerequisite` - Simple prerequisites
3. `PrerequisiteRule` - Complex prerequisite logic
4. `CoursePrerequisiteGroup` - Prerequisite grouping
5. `CoursePrerequisiteItem` - Items within groups
6. `Corequisite` - Corequisite courses
7. `CourseEquivalency` - Course equivalencies
8. `CourseCrossListing` - Cross-listed courses

### Enhancement Models (6)
1. `CourseLearningOutcome` - Learning outcomes
2. `CourseMaterial` - Course materials
3. `PlacementTest` - Placement tests
4. `PrerequisiteWaiver` - Prerequisite waivers
5. `PrerequisiteCheck` - Prerequisite validation logs
6. `OfficeHours` - Faculty office hours

## Installation

### 1. Add to INSTALLED_APPS
```python
INSTALLED_APPS = [
    ...
    'academics.apps.AcademicsConfig',
]
```

### 2. Run Migrations
```bash
python manage.py migrate academics
```

### 3. Seed Sample Data (Optional)
```bash
python manage.py seed_academics
```

## Usage

### Admin Interface
Access the admin interface at `/admin/` and navigate to the "Academic Management" section.

### Creating a School
```python
from academics.models import School
from core.models import University

university = University.objects.first()
school = School.objects.create(
    university=university,
    code='ENG',
    name='School of Engineering',
    description='Engineering and Technology',
    established_date='2000-01-01',
    is_active=True
)
```

### Creating a Department
```python
from academics.models import Department

department = Department.objects.create(
    school=school,
    code='CS',
    name='Computer Science',
    description='Computer Science and Software Engineering',
    established_date='2000-01-01',
    is_active=True
)
```

### Creating a Course
```python
from academics.models import Course

course = Course.objects.create(
    department=department,
    code='CS101',
    title='Introduction to Programming',
    description='An introduction to programming using Python',
    level='100',
    credits=3,
    typical_delivery_mode='in_person',
    is_active=True
)
```

### Adding Prerequisites
```python
from academics.models import CoursePrerequisite

# Simple prerequisite: CS102 requires CS101
cs101 = Course.objects.get(code='CS101')
cs102 = Course.objects.get(code='CS102')

CoursePrerequisite.objects.create(
    course=cs102,
    prerequisite_course=cs101,
    min_grade='C',
    is_active=True
)
```

### Complex Prerequisites with Groups
```python
from academics.models import CoursePrerequisiteGroup, CoursePrerequisiteItem

# Create a group: "Math Foundation" - need MATH101 OR MATH102
group = CoursePrerequisiteGroup.objects.create(
    course=cs201,
    name='Math Foundation',
    operator='or',
    min_courses_required=1,
    is_active=True
)

# Add items to the group
CoursePrerequisiteItem.objects.create(
    group=group,
    prerequisite_course=math101,
    min_grade='C',
    is_active=True
)

CoursePrerequisiteItem.objects.create(
    group=group,
    prerequisite_course=math102,
    min_grade='C',
    is_active=True
)
```

## Management Commands

### seed_academics
Seeds sample academic data for testing.

```bash
# Seed for first university
python manage.py seed_academics

# Seed for specific university
python manage.py seed_academics --university=UNI001
```

## Future Enhancements (Upcoming Phases)

### Phase 2: Curriculum Management
- Program curriculum structure
- Degree requirements
- Transfer credit evaluation
- Degree audit engine

### Phase 3: Academic Calendar
- Academic years and terms
- Admission cycles
- Important dates and deadlines

### Phase 4: Course Offering & Scheduling
- Course sections and offerings
- Classroom and facility management
- Timetabling and scheduling

### Phase 5: Student Course Registration
- Registration workflow
- Waitlist management
- Registration holds

### Phase 6: Grading & Assessment
- Grade entry and management
- GPA calculation
- Academic honors and probation

## Contributing
This module is part of the University Management System. For contributions, please follow the project's contribution guidelines.

## License
[Your License Here]

