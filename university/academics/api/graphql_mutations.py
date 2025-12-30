"""
GraphQL Mutations for Academic Models
"""
import graphene
from django.utils import timezone
from django.db import transaction

from academics.models import (
    RegistrationCart, CartItem, SectionEnrollment, CourseSection,
    GradeSubmission, Waitlist, DegreeAudit,
)
from .graphql_types import (
    RegistrationCartType, CartItemType, SectionEnrollmentType,
    GradeSubmissionType, WaitlistType, DegreeAuditType,
)


# =============================================================================
# REGISTRATION MUTATIONS
# =============================================================================

class AddToCart(graphene.Mutation):
    """Add a course section to registration cart"""
    
    class Arguments:
        section_id = graphene.UUID(required=True)
        term_id = graphene.UUID()
    
    success = graphene.Boolean()
    message = graphene.String()
    cart = graphene.Field(RegistrationCartType)
    cart_item = graphene.Field(CartItemType)
    
    @transaction.atomic
    def mutate(self, info, section_id, term_id=None):
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return AddToCart(
                success=False,
                message="Only students can add items to cart",
                cart=None,
                cart_item=None
            )
        
        student = user.student_profile
        
        # Get or create cart
        if not term_id:
            section = CourseSection.objects.get(id=section_id)
            term_id = section.academic_term_id

        cart, created = RegistrationCart.objects.get_or_create(
            student=student,
            academic_term_id=term_id
        )

        # Check if already in cart
        if CartItem.objects.filter(cart=cart, course_section_id=section_id).exists():
            return AddToCart(
                success=False,
                message="Section already in cart",
                cart=cart,
                cart_item=None
            )

        # Add to cart
        cart_item = CartItem.objects.create(
            cart=cart,
            course_section_id=section_id
        )
        
        return AddToCart(
            success=True,
            message="Section added to cart successfully",
            cart=cart,
            cart_item=cart_item
        )


class RemoveFromCart(graphene.Mutation):
    """Remove a course section from registration cart"""
    
    class Arguments:
        cart_item_id = graphene.UUID(required=True)
    
    success = graphene.Boolean()
    message = graphene.String()
    
    def mutate(self, info, cart_item_id):
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return RemoveFromCart(
                success=False,
                message="Only students can remove items from cart"
            )
        
        student = user.student_profile
        
        try:
            cart_item = CartItem.objects.get(
                id=cart_item_id,
                cart__student=student
            )
            cart_item.delete()
            
            return RemoveFromCart(
                success=True,
                message="Section removed from cart successfully"
            )
        except CartItem.DoesNotExist:
            return RemoveFromCart(
                success=False,
                message="Cart item not found"
            )


class EnrollInSection(graphene.Mutation):
    """Enroll in a course section"""
    
    class Arguments:
        section_id = graphene.UUID(required=True)
    
    success = graphene.Boolean()
    message = graphene.String()
    enrollment = graphene.Field(SectionEnrollmentType)
    
    @transaction.atomic
    def mutate(self, info, section_id):
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return EnrollInSection(
                success=False,
                message="Only students can enroll in sections",
                enrollment=None
            )
        
        student = user.student_profile

        # Check if already enrolled
        if SectionEnrollment.objects.filter(student=student, course_section_id=section_id).exists():
            return EnrollInSection(
                success=False,
                message="Already enrolled in this section",
                enrollment=None
            )

        # Get section and check capacity
        section = CourseSection.objects.get(id=section_id)
        enrolled_count = section.enrollments.filter(status='enrolled').count()

        if enrolled_count >= section.max_enrollment:
            return EnrollInSection(
                success=False,
                message="Section is full",
                enrollment=None
            )

        # Create enrollment
        enrollment = SectionEnrollment.objects.create(
            student=student,
            course_section=section,
            status='enrolled',
            enrollment_date=timezone.now()
        )
        
        return EnrollInSection(
            success=True,
            message="Enrolled successfully",
            enrollment=enrollment
        )


class DropSection(graphene.Mutation):
    """Drop a course section"""

    class Arguments:
        enrollment_id = graphene.UUID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @transaction.atomic
    def mutate(self, info, enrollment_id):
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return DropSection(
                success=False,
                message="Only students can drop sections"
            )

        student = user.student_profile

        try:
            enrollment = SectionEnrollment.objects.get(
                id=enrollment_id,
                student=student
            )

            # Update status to dropped
            enrollment.status = 'dropped'
            enrollment.drop_date = timezone.now()
            enrollment.save()

            return DropSection(
                success=True,
                message="Section dropped successfully"
            )
        except SectionEnrollment.DoesNotExist:
            return DropSection(
                success=False,
                message="Enrollment not found"
            )


class CheckoutCart(graphene.Mutation):
    """Checkout registration cart (enroll in all sections)"""

    class Arguments:
        cart_id = graphene.UUID(required=True)

    success = graphene.Boolean()
    message = graphene.String()
    enrollments = graphene.List(SectionEnrollmentType)
    errors = graphene.List(graphene.String)

    @transaction.atomic
    def mutate(self, info, cart_id):
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return CheckoutCart(
                success=False,
                message="Only students can checkout cart",
                enrollments=[],
                errors=["Authentication required"]
            )

        student = user.student_profile

        try:
            cart = RegistrationCart.objects.get(id=cart_id, student=student)
        except RegistrationCart.DoesNotExist:
            return CheckoutCart(
                success=False,
                message="Cart not found",
                enrollments=[],
                errors=["Cart not found"]
            )

        enrollments = []
        errors = []

        for item in cart.items.all():
            # Check if already enrolled
            if SectionEnrollment.objects.filter(student=student, course_section=item.course_section).exists():
                errors.append(f"Already enrolled in {item.course_section.course.code}")
                continue

            # Check capacity
            enrolled_count = item.course_section.enrollments.filter(status='enrolled').count()
            if enrolled_count >= item.course_section.max_enrollment:
                errors.append(f"Section {item.course_section.course.code} is full")
                continue

            # Create enrollment
            enrollment = SectionEnrollment.objects.create(
                student=student,
                course_section=item.course_section,
                status='enrolled',
                enrollment_date=timezone.now()
            )
            enrollments.append(enrollment)

            # Remove from cart
            item.delete()

        if enrollments:
            return CheckoutCart(
                success=True,
                message=f"Successfully enrolled in {len(enrollments)} section(s)",
                enrollments=enrollments,
                errors=errors
            )
        else:
            return CheckoutCart(
                success=False,
                message="No enrollments created",
                enrollments=[],
                errors=errors
            )


# =============================================================================
# GRADING MUTATIONS
# =============================================================================

class SubmitGrade(graphene.Mutation):
    """Submit a grade for a student"""

    class Arguments:
        enrollment_id = graphene.UUID(required=True)
        grade_scheme_id = graphene.UUID(required=True)
        percentage = graphene.Float()
        comments = graphene.String()

    success = graphene.Boolean()
    message = graphene.String()
    grade_submission = graphene.Field(GradeSubmissionType)

    @transaction.atomic
    def mutate(self, info, enrollment_id, grade_scheme_id, percentage=None, comments=None):
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'faculty_profile'):
            return SubmitGrade(
                success=False,
                message="Only faculty can submit grades",
                grade_submission=None
            )

        faculty = user.faculty_profile

        try:
            enrollment = SectionEnrollment.objects.get(id=enrollment_id)

            # Check if faculty teaches this section
            if not enrollment.section.faculty_assignments.filter(faculty=faculty).exists():
                return SubmitGrade(
                    success=False,
                    message="You are not assigned to this section",
                    grade_submission=None
                )

            # Create or update grade submission
            grade_submission, created = GradeSubmission.objects.update_or_create(
                student=enrollment.student,
                section=enrollment.section,
                defaults={
                    'grade_scheme_id': grade_scheme_id,
                    'percentage': percentage,
                    'comments': comments,
                    'submitted_by': faculty,
                    'submitted_at': timezone.now(),
                    'status': 'submitted'
                }
            )

            return SubmitGrade(
                success=True,
                message="Grade submitted successfully",
                grade_submission=grade_submission
            )
        except SectionEnrollment.DoesNotExist:
            return SubmitGrade(
                success=False,
                message="Enrollment not found",
                grade_submission=None
            )


# =============================================================================
# DEGREE AUDIT MUTATIONS
# =============================================================================

class RunDegreeAudit(graphene.Mutation):
    """Run a degree audit for a student"""

    class Arguments:
        program_version_id = graphene.UUID(required=True)

    success = graphene.Boolean()
    message = graphene.String()
    audit = graphene.Field(DegreeAuditType)

    def mutate(self, info, program_version_id):
        user = info.context.user
        if not user.is_authenticated or not hasattr(user, 'student_profile'):
            return RunDegreeAudit(
                success=False,
                message="Only students can run degree audits",
                audit=None
            )

        student = user.student_profile

        # Create audit
        audit = DegreeAudit.objects.create(
            student=student,
            program_version_id=program_version_id,
            audit_type='student_requested',
            audit_date=timezone.now()
        )

        return RunDegreeAudit(
            success=True,
            message="Degree audit created successfully",
            audit=audit
        )


# =============================================================================
# MUTATION CLASS
# =============================================================================

class Mutation(graphene.ObjectType):
    # Registration mutations
    add_to_cart = AddToCart.Field()
    remove_from_cart = RemoveFromCart.Field()
    enroll_in_section = EnrollInSection.Field()
    drop_section = DropSection.Field()
    checkout_cart = CheckoutCart.Field()

    # Grading mutations
    submit_grade = SubmitGrade.Field()

    # Degree audit mutations
    run_degree_audit = RunDegreeAudit.Field()

