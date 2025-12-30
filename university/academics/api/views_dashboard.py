"""
Academic Management Dashboard Statistics and Overview Views
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Count, Q, Sum
from datetime import date

from academics.models import (
    Course, CourseSection, SectionEnrollment, AcademicTerm, 
    Faculty, School, Department, CourseOffering
)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def academic_dashboard_stats(request):
    """
    Get comprehensive statistics for academic management dashboard
    """
    try:
        user = request.user
        
        # Get university from user's active account
        university = None
        if user.active_account:
            university = user.active_account.university
        
        # Fallback: get first university if superuser and no active account
        if not university and user.is_superuser:
            from core.models import University as UnivModel
            university = UnivModel.objects.first()
        
        # Base querysets filtered by university if applicable
        base_courses = Course.objects.all()
        base_sections = CourseSection.objects.all()
        base_enrollments = SectionEnrollment.objects.filter(status='enrolled')
        base_faculty = Faculty.objects.filter(is_active=True)
        base_terms = AcademicTerm.objects.all()
        
        # Filter by university if user is not superuser
        if university:
            # Filter courses by department's school's university
            base_courses = base_courses.filter(department__school__university=university)
            # Filter sections by course offering's course's department's school's university
            base_sections = base_sections.filter(
                course_offering__course__department__school__university=university
            )
            # Filter enrollments by course_section's course offering's course's department's school's university
            base_enrollments = base_enrollments.filter(
                course_section__course_offering__course__department__school__university=university
            )
            # Filter faculty by appointments' department's school's university
            base_faculty = base_faculty.filter(
                appointments__department__school__university=university,
                appointments__is_active=True
            ).distinct()
            # Filter terms by academic year's university
            base_terms = base_terms.filter(academic_year__university=university)
        
        # Get current academic term
        today = timezone.now().date()
        current_term = base_terms.filter(
            start_date__lte=today,
            end_date__gte=today,
            is_active=True
        ).first()
        
        # Get upcoming terms (excluding current term if it exists)
        upcoming_terms_query = base_terms.filter(
            start_date__gt=today,
            is_active=True
        )
        # Exclude current term if it exists
        if current_term:
            upcoming_terms_query = upcoming_terms_query.exclude(id=current_term.id)
        upcoming_terms = upcoming_terms_query.order_by('start_date')[:5]
        
        # Statistics
        stats = {
            'active_courses': base_courses.filter(is_active=True).count(),
            'total_sections': base_sections.filter(is_active=True).count(),
            'total_enrollments': base_enrollments.count(),
            'total_faculty': base_faculty.count(),
            'current_term_enrollments': 0,
            'current_term_sections': 0,
        }
        
        # Current term specific stats
        if current_term:
            # Get sections in current term
            current_term_sections = base_sections.filter(
                course_offering__academic_term=current_term,
                is_active=True
            )
            stats['current_term_sections'] = current_term_sections.count()
            
            # Get enrollments in current term sections
            stats['current_term_enrollments'] = base_enrollments.filter(
                course_section__course_offering__academic_term=current_term
            ).count()
        
        # Current term data
        current_term_data = None
        if current_term:
            current_term_data = {
                'id': str(current_term.id),
                'name': current_term.name or current_term.term_code or 'Current Term',
                'term_code': current_term.term_code,
                'start_date': current_term.start_date.isoformat() if current_term.start_date else None,
                'end_date': current_term.end_date.isoformat() if current_term.end_date else None,
                'academic_year': current_term.academic_year.name if current_term.academic_year else None,
            }
        
        # Upcoming terms data
        upcoming_terms_data = [
            {
                'id': str(term.id),
                'name': term.name or term.term_code or 'Term',
                'term_code': term.term_code,
                'start_date': term.start_date.isoformat() if term.start_date else None,
                'end_date': term.end_date.isoformat() if term.end_date else None,
                'academic_year': term.academic_year.name if term.academic_year else None,
            }
            for term in upcoming_terms
        ]
        
        # Recent enrollments
        recent_activities = []
        try:
            recent_enrollments = base_enrollments.order_by('-enrollment_date', '-created_at')[:5]
            for enrollment in recent_enrollments:
                try:
                    course_code = 'Course'
                    section_num = ''
                    if enrollment.course_section:
                        section_num = enrollment.course_section.section_number or ''
                        if enrollment.course_section.course_offering:
                            if enrollment.course_section.course_offering.course:
                                course_code = enrollment.course_section.course_offering.course.code or 'Course'
                    
                    created_at_str = None
                    if enrollment.enrollment_date:
                        created_at_str = enrollment.enrollment_date.isoformat()
                    elif enrollment.created_at:
                        created_at_str = enrollment.created_at.isoformat()
                    
                    recent_activities.append({
                        'id': str(enrollment.id),
                        'type': 'enrollment',
                        'title': f"New enrollment: {course_code} - Section {section_num}".strip(),
                        'created_at': created_at_str,
                    })
                except Exception as e:
                    # Skip enrollments with missing data
                    continue
        except Exception as e:
            # If we can't load enrollments, just leave activities empty
            pass
        
        return Response({
            'stats': stats,
            'current_term': current_term_data,
            'upcoming_terms': upcoming_terms_data,
            'recent_activities': recent_activities,
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in academic_dashboard_stats: {e}", exc_info=True)
        return Response({
            'error': 'Failed to load academic dashboard statistics',
            'stats': {
                'active_courses': 0,
                'total_sections': 0,
                'total_enrollments': 0,
                'total_faculty': 0,
                'current_term_enrollments': 0,
                'current_term_sections': 0,
            },
            'current_term': None,
            'upcoming_terms': [],
            'recent_activities': [],
        }, status=status.HTTP_200_OK)  # Return 200 with empty data instead of error

