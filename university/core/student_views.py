"""
Student-specific API views for the student portal.
These views return data specific to the authenticated student user.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema
from django.utils import timezone
from datetime import datetime, timedelta
import random


@extend_schema(
    tags=['Student Dashboard'],
    summary='Get current courses for authenticated student',
    description='Returns the current semester courses for the logged-in student'
)
class StudentCurrentCoursesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get current courses for the authenticated student."""
        # Get the user's active account
        try:
            from .models import Account
            account = Account.objects.get(user=request.user, status='active')
        except Account.DoesNotExist:
            return Response([], status=status.HTTP_200_OK)
        
        # For now, return empty array since we don't have course enrollment data yet
        # In a real implementation, this would query course enrollments for the student
        # Example: CourseEnrollment.objects.filter(student=account, semester='current')
        
        return Response([], status=status.HTTP_200_OK)


@extend_schema(
    tags=['Student Dashboard'],
    summary='Get upcoming events for authenticated student',
    description='Returns upcoming events, exams, and assignments for the logged-in student'
)
class StudentUpcomingEventsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get upcoming events for the authenticated student."""
        # Get the user's active account
        try:
            from .models import Account
            account = Account.objects.get(user=request.user, status='active')
        except Account.DoesNotExist:
            return Response([], status=status.HTTP_200_OK)
        
        # For now, return empty array since we don't have event data yet
        # In a real implementation, this would query events for the student's courses
        # Example: Event.objects.filter(course__enrollments__student=account, date__gte=now())
        
        return Response([], status=status.HTTP_200_OK)


@extend_schema(
    tags=['Student Dashboard'],
    summary='Get recent grades for authenticated student',
    description='Returns recent grades and assignments for the logged-in student'
)
class StudentRecentGradesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get recent grades for the authenticated student."""
        # Get the user's active account
        try:
            from .models import Account
            account = Account.objects.get(user=request.user, status='active')
        except Account.DoesNotExist:
            return Response([], status=status.HTTP_200_OK)
        
        # For now, return empty array since we don't have grade data yet
        # In a real implementation, this would query grades for the student
        # Example: Grade.objects.filter(student=account).order_by('-date')[:10]
        
        return Response([], status=status.HTTP_200_OK)


@extend_schema(
    tags=['Student Dashboard'],
    summary='Get student dashboard statistics',
    description='Returns dashboard statistics specific to the authenticated student'
)
class StudentDashboardStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get dashboard statistics for the authenticated student."""
        # Get the user's active account
        try:
            from .models import Account
            account = Account.objects.get(user=request.user, status='active')
        except Account.DoesNotExist:
            return Response({
                "current_courses": 0,
                "gpa": 0.0,
                "credits_earned": 0,
                "total_credits": 0,
                "next_exam": "N/A",
                "attendance_rate": 0.0,
                "assignments_pending": 0,
                "assignments_submitted": 0
            }, status=status.HTTP_200_OK)
        
        # For now, return zero values since we don't have course/grade data yet
        # In a real implementation, this would calculate actual statistics
        stats = {
            "current_courses": 0,  # CourseEnrollment.objects.filter(student=account, semester='current').count()
            "gpa": 0.0,  # Calculate from Grade.objects.filter(student=account)
            "credits_earned": 0,  # Sum of completed course credits
            "total_credits": 0,  # Total credits required for degree
            "next_exam": "N/A",  # Next upcoming exam date
            "attendance_rate": 0.0,  # Calculate from attendance records
            "assignments_pending": 0,  # Pending assignments count
            "assignments_submitted": 0  # Submitted assignments count
        }
        
        return Response(stats, status=status.HTTP_200_OK)


@extend_schema(
    tags=['Student Applications'],
    summary='Get student applications',
    description='Returns applications specific to the authenticated student'
)
class StudentApplicationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get applications for the authenticated student."""
        from admissions.models import Application
        
        # Get applications for the current user
        applications = Application.objects.filter(user=request.user)
        
        # Serialize the applications
        application_data = []
        for app in applications:
            application_data.append({
                "id": str(app.id),
                "application_number": app.application_number,
                "university": app.university.name if app.university else None,
                "program": app.program.name if app.program else None,
                "intake": app.intake.name if app.intake else None,
                "status": app.status,
                "submission_date": app.submission_date.isoformat() if app.submission_date else None,
                "review_date": app.review_date.isoformat() if app.review_date else None,
                "decision_date": app.decision_date.isoformat() if app.decision_date else None,
                "created_at": app.created_at.isoformat(),
                "updated_at": app.updated_at.isoformat()
            })
        
        return Response(application_data, status=status.HTTP_200_OK)


@extend_schema(
    tags=['Student Applications'],
    summary='Get student application statistics',
    description='Returns application statistics specific to the authenticated student'
)
class StudentApplicationStatsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Get application statistics for the authenticated student."""
        from admissions.models import Application
        
        # Get applications for the current user
        applications = Application.objects.filter(user=request.user)
        
        # Calculate statistics
        total_applications = applications.count()
        accepted = applications.filter(status='accepted').count()
        pending = applications.filter(status__in=['submitted', 'under_review']).count()
        rejected = applications.filter(status='rejected').count()
        
        # Count documents (for now, return 0 since we don't have document tracking yet)
        documents = 0  # In real implementation: Document.objects.filter(application__user=request.user).count()
        
        stats = {
            "total_applications": total_applications,
            "accepted": accepted,
            "pending_review": pending,
            "rejected": rejected,
            "documents": documents,
            "acceptance_rate": round((accepted / total_applications * 100) if total_applications > 0 else 0, 1)
        }
        
        return Response(stats, status=status.HTTP_200_OK)
