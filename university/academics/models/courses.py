"""
Course Catalog Models
- Course (Master catalog)
- Course Prerequisites
- Prerequisite Rules (complex logic)
- Corequisites
- Course Equivalencies
- Cross-listed Courses
"""
import uuid
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from .organization import Department


class Course(models.Model):
    """Master course catalog"""
    COURSE_LEVELS = [
        ('100', '100-level (Freshman)'),
        ('200', '200-level (Sophomore)'),
        ('300', '300-level (Junior)'),
        ('400', '400-level (Senior)'),
        ('500', '500-level (Graduate)'),
        ('600', '600-level (Advanced Graduate)'),
    ]
    
    DELIVERY_MODES = [
        ('in_person', 'In-Person'),
        ('online', 'Online'),
        ('hybrid', 'Hybrid'),
        ('hyflex', 'HyFlex'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='courses')
    
    # Course Identification
    code = models.CharField(max_length=20, help_text="e.g., CS101, MATH201")
    title = models.CharField(max_length=200)
    short_title = models.CharField(max_length=50, blank=True, help_text="For transcripts")
    
    # Course Details
    description = models.TextField()
    level = models.CharField(max_length=10, choices=COURSE_LEVELS)
    credits = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(20)])
    
    # Additional credit options
    min_credits = models.IntegerField(null=True, blank=True, 
                                     help_text="For variable credit courses")
    max_credits = models.IntegerField(null=True, blank=True,
                                     help_text="For variable credit courses")
    is_variable_credit = models.BooleanField(default=False)
    
    # Delivery
    typical_delivery_mode = models.CharField(max_length=20, choices=DELIVERY_MODES, 
                                            default='in_person')
    
    # Course Properties
    is_lab_required = models.BooleanField(default=False)
    lab_credits = models.IntegerField(default=0)
    contact_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Repeatability
    is_repeatable = models.BooleanField(default=False)
    max_repeats = models.IntegerField(default=0, help_text="0 = not repeatable")
    repeat_for_credit = models.BooleanField(default=False)
    
    # Grading
    allow_pass_fail = models.BooleanField(default=True)
    allow_audit = models.BooleanField(default=True)
    
    # Restrictions
    restricted_to_majors = models.ManyToManyField('admissions.Program', blank=True,
                                                  related_name='restricted_courses')
    restricted_to_class_standing = models.JSONField(default=list, blank=True,
                                                    help_text='["Freshman", "Sophomore"]')
    
    # Catalog Information
    syllabus_url = models.URLField(blank=True)
    course_website = models.URLField(blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    effective_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    # Approval
    approval_date = models.DateField(null=True, blank=True)
    last_reviewed_date = models.DateField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_course'
        ordering = ['department', 'code']
        unique_together = ['department', 'code']
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['level']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.code}: {self.title}"
    
    @property
    def full_code(self):
        """Return department code + course code"""
        return f"{self.department.code} {self.code}"


class CoursePrerequisite(models.Model):
    """Simple course prerequisites (Course A requires Course B)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='prerequisites')
    prerequisite_course = models.ForeignKey(Course, on_delete=models.CASCADE, 
                                           related_name='prerequisite_for')
    
    # Requirement details
    min_grade = models.CharField(max_length=5, default='D', 
                                help_text="Minimum grade required (e.g., C, B)")
    is_concurrent_allowed = models.BooleanField(default=False,
                                               help_text="Can be taken concurrently")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'academics_course_prerequisite'
        unique_together = ['course', 'prerequisite_course']
        verbose_name = 'Course Prerequisite'
        verbose_name_plural = 'Course Prerequisites'
    
    def __str__(self):
        return f"{self.course.code} requires {self.prerequisite_course.code}"


class PrerequisiteRule(models.Model):
    """Complex prerequisite logic (GPA, test scores, class standing, etc.)"""
    RULE_TYPES = [
        ('course', 'Course Completion'),
        ('gpa', 'Minimum GPA'),
        ('test_score', 'Test Score'),
        ('class_standing', 'Class Standing'),
        ('major', 'Major Requirement'),
        ('permission', 'Instructor Permission'),
        ('placement', 'Placement Test'),
        ('credits_earned', 'Credits Earned'),
    ]

    OPERATOR_CHOICES = [
        ('and', 'AND (All required)'),
        ('or', 'OR (Any one required)'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='prerequisite_rules')

    rule_type = models.CharField(max_length=20, choices=RULE_TYPES)
    description = models.TextField(help_text="Human-readable description of the rule")

    # Rule configuration (stored as JSON for flexibility)
    rule_config = models.JSONField(default=dict, help_text="""
        Examples:
        - GPA: {"min_gpa": 3.0, "gpa_type": "cumulative"}
        - Test: {"test_name": "SAT Math", "min_score": 650}
        - Standing: {"allowed_standings": ["Junior", "Senior"]}
        - Credits: {"min_credits": 60}
    """)

    # For grouping rules with AND/OR logic
    group_number = models.IntegerField(default=1, help_text="Rules in same group use group_operator")
    group_operator = models.CharField(max_length=5, choices=OPERATOR_CHOICES, default='and')

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_prerequisite_rule'
        ordering = ['course', 'group_number']
        verbose_name = 'Prerequisite Rule'
        verbose_name_plural = 'Prerequisite Rules'

    def __str__(self):
        return f"{self.course.code}: {self.get_rule_type_display()}"


class CoursePrerequisiteGroup(models.Model):
    """Group prerequisites with AND/OR logic"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='prerequisite_groups')

    name = models.CharField(max_length=100, help_text="e.g., 'Math Foundation'")
    description = models.TextField(blank=True)

    # Logic operator for items in this group
    operator = models.CharField(max_length=5, choices=[
        ('and', 'AND - All courses required'),
        ('or', 'OR - Any one course required'),
    ], default='and')

    # How many courses from this group are required (for OR groups)
    min_courses_required = models.IntegerField(default=1,
                                              help_text="For OR groups: how many courses needed")

    # Order for display
    display_order = models.IntegerField(default=0)

    # Status
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'academics_course_prerequisite_group'
        ordering = ['course', 'display_order']
        verbose_name = 'Prerequisite Group'
        verbose_name_plural = 'Prerequisite Groups'

    def __str__(self):
        return f"{self.course.code}: {self.name} ({self.operator.upper()})"


class CoursePrerequisiteItem(models.Model):
    """Individual courses within a prerequisite group"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    group = models.ForeignKey(CoursePrerequisiteGroup, on_delete=models.CASCADE,
                             related_name='items')
    prerequisite_course = models.ForeignKey(Course, on_delete=models.CASCADE,
                                           related_name='prerequisite_group_items')

    # Requirements
    min_grade = models.CharField(max_length=5, default='D')
    is_concurrent_allowed = models.BooleanField(default=False)

    # Status
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'academics_course_prerequisite_item'
        unique_together = ['group', 'prerequisite_course']
        verbose_name = 'Prerequisite Group Item'
        verbose_name_plural = 'Prerequisite Group Items'

    def __str__(self):
        return f"{self.group.name}: {self.prerequisite_course.code}"


class Corequisite(models.Model):
    """Courses that must be taken together"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='corequisites')
    corequisite_course = models.ForeignKey(Course, on_delete=models.CASCADE,
                                          related_name='corequisite_for')

    # Can the corequisite be satisfied by prior completion?
    allow_prior_completion = models.BooleanField(default=True,
                                                 help_text="If True, having completed the corequisite before is acceptable")

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_corequisite'
        unique_together = ['course', 'corequisite_course']
        verbose_name = 'Corequisite'
        verbose_name_plural = 'Corequisites'

    def __str__(self):
        return f"{self.course.code} corequisite: {self.corequisite_course.code}"


class CourseEquivalency(models.Model):
    """Map equivalent courses (for transfers, substitutions)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='equivalencies')
    equivalent_course = models.ForeignKey(Course, on_delete=models.CASCADE,
                                         related_name='equivalent_to')

    # External institution (for transfer credits)
    external_institution = models.CharField(max_length=200, blank=True,
                                           help_text="For transfer credit equivalencies")
    external_course_code = models.CharField(max_length=50, blank=True)
    external_course_title = models.CharField(max_length=200, blank=True)

    # Equivalency type
    is_full_equivalent = models.BooleanField(default=True,
                                            help_text="False if partial equivalency")
    equivalency_percentage = models.IntegerField(default=100,
                                                validators=[MinValueValidator(0), MaxValueValidator(100)])

    # Approval
    approved_by = models.ForeignKey('Faculty', null=True, on_delete=models.SET_NULL)
    approval_date = models.DateField(null=True, blank=True)

    # Dates
    effective_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_course_equivalency'
        verbose_name = 'Course Equivalency'
        verbose_name_plural = 'Course Equivalencies'

    def __str__(self):
        if self.external_institution:
            return f"{self.course.code} ≈ {self.external_institution} {self.external_course_code}"
        return f"{self.course.code} ≈ {self.equivalent_course.code}"


class CourseCrossListing(models.Model):
    """Cross-listed courses (same course, multiple departments)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Primary course
    primary_course = models.ForeignKey(Course, on_delete=models.CASCADE,
                                      related_name='cross_listings_as_primary')

    # Cross-listed course
    cross_listed_course = models.ForeignKey(Course, on_delete=models.CASCADE,
                                           related_name='cross_listings')

    # Notes
    notes = models.TextField(blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    effective_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'academics_course_cross_listing'
        unique_together = ['primary_course', 'cross_listed_course']
        verbose_name = 'Course Cross-Listing'
        verbose_name_plural = 'Course Cross-Listings'

    def __str__(self):
        return f"{self.primary_course.code} = {self.cross_listed_course.code}"

