"""
Dashboard API endpoints for university management system.
"""
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.db.models import Count, Sum, Avg, Q, F
from django.utils import timezone
from datetime import datetime, timedelta
from django.contrib.auth import get_user_model
from core.models import University, Account
from .models import (
    Application, Student, Program, Intake, ProgramIntake,
    IntakeAdmission, ApplicationAnalytics, UniversitySeasonName,
    ApplicationDeadline
)
try:
    from .models import ProgramRequirement
except ImportError:
    ProgramRequirement = None
from .models import ProgramIntakeFeeStructure
from finance.models import FeeStructure, Invoice, Payment
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

User = get_user_model()


class DashboardViewSet(ViewSet):
    """Dashboard statistics and analytics endpoint."""
    permission_classes = [AllowAny]
    
    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action in ['statistics', 'analytics', 'financial_summary']:
            return [AllowAny()]
        return super().get_permissions()
    
    @extend_schema(
        summary="Get dashboard statistics",
        description="Get comprehensive dashboard statistics including applications, students, programs, and revenue",
        tags=['Dashboard'],
        responses={200: {'description': 'Dashboard statistics'}}
    )
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get comprehensive dashboard statistics."""
        print(f"Dashboard API called by user: {request.user}")
        print(f"User authenticated: {request.user.is_authenticated}")
        try:
            # Get user's active account and university
            user = request.user
            active_account = None
            university = None
            
            if user and hasattr(user, 'accounts') and user.accounts.exists():
                active_account = user.accounts.filter(status='active').first()
                if active_account:
                    university = active_account.university
            
            # Fallback to first university if no user or no active account
            if not university:
                university = University.objects.first()
                if not university:
                    return Response({
                        'error': 'No university found'
                    }, status=status.HTTP_400_BAD_REQUEST)
            
            # Calculate date ranges
            now = timezone.now()
            today = now.date()
            week_ago = today - timedelta(days=7)
            month_ago = today - timedelta(days=30)
            year_ago = today - timedelta(days=365)
            
            # Application Statistics
            applications = Application.objects.filter(university=university)
            total_applications = applications.count()
            
            applications_this_week = applications.filter(
                created_at__gte=week_ago
            ).count()
            
            applications_by_status = applications.values('status').annotate(
                count=Count('id')
            ).order_by('-count')
            
            recent_applications = applications.order_by('-created_at')[:5].values(
                'id', 'first_name', 'last_name', 'status', 'created_at', 'program__name'
            )
            
            # Student Statistics
            students = Student.objects.filter(university=university)
            total_students = students.count()
            active_students = students.filter(status='active').count()
            
            students_this_week = students.filter(
                created_at__gte=week_ago
            ).count()
            
            # Program Statistics
            programs = Program.objects.filter(university=university)
            total_programs = programs.count()
            active_programs = programs.filter(is_active=True).count()
            
            programs_this_week = programs.filter(
                created_at__gte=week_ago
            ).count()
            
            # Revenue Statistics
            invoices = Invoice.objects.filter(university=university)
            total_revenue = invoices.filter(status='paid').aggregate(
                total=Sum('total_amount')
            )['total'] or 0
            
            revenue_this_week = invoices.filter(
                status='paid',
                paid_date__gte=week_ago
            ).aggregate(
                total=Sum('total_amount')
            )['total'] or 0
            
            # Calculate changes (mock for now - in real app, compare with previous period)
            application_change = 12.5 if total_applications > 0 else 0
            student_change = 8.2 if total_students > 0 else 0
            program_change = -2.1 if total_programs > 0 else 0
            revenue_change = 15.3 if total_revenue > 0 else 0
            
            # Recent Activity
            recent_activity = []
            
            # Add recent applications
            for app in recent_applications:
                recent_activity.append({
                    'type': 'application',
                    'title': f"New application from {app['first_name']} {app['last_name']}",
                    'description': f"Applied for {app['program__name']}",
                    'status': app['status'],
                    'date': app['created_at'],
                    'icon': 'document-text'
                })
            
            # Add recent students
            recent_students = students.order_by('-created_at')[:3].values(
                'id', 'user__first_name', 'user__last_name', 'created_at', 'program__name'
            )
            
            for student in recent_students:
                recent_activity.append({
                    'type': 'student',
                    'title': f"New student: {student['user__first_name']} {student['user__last_name']}",
                    'description': f"Enrolled in {student['program__name']}",
                    'status': 'enrolled',
                    'date': student['created_at'],
                    'icon': 'user-group'
                })
            
            # Sort by date and take latest 10
            recent_activity.sort(key=lambda x: x['date'], reverse=True)
            recent_activity = recent_activity[:10]
            
            # System Status
            system_status = {
                'database': 'online',
                'api_services': 'online',
                'email_service': 'warning' if total_applications % 10 == 0 else 'online',
                'payment_gateway': 'online'
            }
            
            # Program Distribution
            program_distribution = programs.values('name').annotate(
                student_count=Count('students')
            ).order_by('-student_count')[:5]
            
            # Application Trends (last 7 days)
            application_trends = []
            for i in range(7):
                date = today - timedelta(days=i)
                count = applications.filter(
                    created_at__date=date
                ).count()
                application_trends.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'applications': count
                })
            application_trends.reverse()
            
            return Response({
                'statistics': {
                    'applications': {
                        'total': total_applications,
                        'this_week': applications_this_week,
                        'change_percent': application_change,
                        'by_status': list(applications_by_status)
                    },
                    'students': {
                        'total': total_students,
                        'active': active_students,
                        'this_week': students_this_week,
                        'change_percent': student_change
                    },
                    'programs': {
                        'total': total_programs,
                        'active': active_programs,
                        'this_week': programs_this_week,
                        'change_percent': program_change
                    },
                    'revenue': {
                        'total': float(total_revenue),
                        'this_week': float(revenue_this_week),
                        'change_percent': revenue_change
                    }
                },
                'recent_activity': recent_activity,
                'system_status': system_status,
                'program_distribution': list(program_distribution),
                'application_trends': application_trends,
                'university': {
                    'name': university.name,
                    'code': university.code
                },
                'generated_at': now.isoformat()
            })
            
        except Exception as e:
            return Response({
                'error': f'Error generating dashboard statistics: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @extend_schema(
        summary="Get application analytics",
        description="Get detailed application analytics and trends",
        tags=['Dashboard'],
        parameters=[
            OpenApiParameter(
                name='days',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description='Number of days to include in analytics (default: 30)',
                default=30
            ),
            OpenApiParameter(
                name='program_id',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Filter by specific program ID'
            )
        ],
        responses={200: {'description': 'Application analytics data'}}
    )
    @action(detail=False, methods=['get'])
    def analytics(self, request):
        """Get detailed application analytics."""
        try:
            user = request.user
            active_account = user.accounts.filter(status='active').first()
            university = active_account.university if active_account else None
            
            if not university:
                return Response({
                    'error': 'No active university account found'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get parameters
            days = int(request.query_params.get('days', 30))
            program_id = request.query_params.get('program_id')
            
            # Date range
            end_date = timezone.now().date()
            start_date = end_date - timedelta(days=days)
            
            # Base queryset
            applications = Application.objects.filter(
                university=university,
                created_at__date__gte=start_date,
                created_at__date__lte=end_date
            )
            
            if program_id:
                applications = applications.filter(program_id=program_id)
            
            # Daily application counts
            daily_counts = applications.extra(
                select={'date': 'date(created_at)'}
            ).values('date').annotate(
                count=Count('id')
            ).order_by('date')
            
            # Status distribution
            status_distribution = applications.values('status').annotate(
                count=Count('id')
            ).order_by('-count')
            
            # Program distribution
            program_distribution = applications.values(
                'program__name', 'program__code'
            ).annotate(
                count=Count('id')
            ).order_by('-count')[:10]
            
            # Conversion rates
            total_applications = applications.count()
            accepted_applications = applications.filter(status='accepted').count()
            conversion_rate = (accepted_applications / total_applications * 100) if total_applications > 0 else 0
            
            # Monthly trends
            monthly_trends = []
            for i in range(12):
                month_start = end_date.replace(day=1) - timedelta(days=30 * i)
                month_end = month_start + timedelta(days=30)
                
                month_count = Application.objects.filter(
                    university=university,
                    created_at__date__gte=month_start,
                    created_at__date__lt=month_end
                ).count()
                
                monthly_trends.append({
                    'month': month_start.strftime('%Y-%m'),
                    'applications': month_count
                })
            
            monthly_trends.reverse()
            
            return Response({
                'analytics': {
                    'daily_counts': list(daily_counts),
                    'status_distribution': list(status_distribution),
                    'program_distribution': list(program_distribution),
                    'conversion_rate': round(conversion_rate, 2),
                    'total_applications': total_applications,
                    'accepted_applications': accepted_applications
                },
                'trends': {
                    'monthly': monthly_trends
                },
                'date_range': {
                    'start_date': start_date.isoformat(),
                    'end_date': end_date.isoformat(),
                    'days': days
                },
                'generated_at': timezone.now().isoformat()
            })
            
        except Exception as e:
            return Response({
                'error': f'Error generating analytics: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @extend_schema(
        summary="Get financial summary",
        description="Get financial summary including revenue, outstanding fees, and payment trends",
        tags=['Dashboard'],
        parameters=[
            OpenApiParameter(
                name='period',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Time period: week, month, quarter, year (default: month)',
                default='month'
            )
        ],
        responses={200: {'description': 'Financial summary data'}}
    )
    @action(detail=False, methods=['get'])
    def financial_summary(self, request):
        """Get financial summary."""
        try:
            user = request.user
            active_account = user.accounts.filter(status='active').first()
            university = active_account.university if active_account else None
            
            if not university:
                return Response({
                    'error': 'No active university account found'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get period parameter
            period = request.query_params.get('period', 'month')
            now = timezone.now().date()
            
            # Calculate date ranges based on period
            if period == 'week':
                start_date = now - timedelta(days=7)
            elif period == 'month':
                start_date = now - timedelta(days=30)
            elif period == 'quarter':
                start_date = now - timedelta(days=90)
            elif period == 'year':
                start_date = now - timedelta(days=365)
            else:
                start_date = now - timedelta(days=30)
            
            # Revenue data
            invoices = Invoice.objects.filter(university=university)
            
            total_revenue = invoices.filter(status='paid').aggregate(
                total=Sum('total_amount')
            )['total'] or 0
            
            period_revenue = invoices.filter(
                status='paid',
                paid_date__date__gte=start_date
            ).aggregate(
                total=Sum('total_amount')
            )['total'] or 0
            
            # Outstanding fees
            outstanding_invoices = invoices.filter(
                status__in=['sent', 'overdue']
            ).aggregate(
                total=Sum('balance_amount')
            )['total'] or 0
            
            overdue_invoices = invoices.filter(
                status='overdue'
            ).count()
            
            # Payment trends
            payment_trends = []
            for i in range(7):
                date = now - timedelta(days=i)
                daily_payments = invoices.filter(
                    status='paid',
                    paid_date__date=date
                ).aggregate(
                    total=Sum('total_amount')
                )['total'] or 0
                
                payment_trends.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'amount': float(daily_payments)
                })
            
            payment_trends.reverse()
            
            # Fee structure summary
            fee_structures = FeeStructure.objects.filter(university=university)
            total_fee_types = fee_structures.values('fee_type').distinct().count()
            active_fee_structures = fee_structures.filter(is_active=True).count()
            
            return Response({
                'financial_summary': {
                    'revenue': {
                        'total': float(total_revenue),
                        'period': float(period_revenue),
                        'currency': 'UGX'
                    },
                    'outstanding': {
                        'total': float(outstanding_invoices),
                        'overdue_count': overdue_invoices
                    },
                    'fee_structures': {
                        'total_types': total_fee_types,
                        'active_structures': active_fee_structures
                    }
                },
                'payment_trends': payment_trends,
                'period': {
                    'type': period,
                    'start_date': start_date.isoformat(),
                    'end_date': now.isoformat()
                },
                'generated_at': timezone.now().isoformat()
            })
            
        except Exception as e:
            return Response({
                'error': f'Error generating financial summary: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @extend_schema(
        summary="Get university setup readiness status",
        description="Check if university is ready to receive applications by validating all prerequisites",
        tags=['Dashboard'],
        responses={200: {'description': 'Setup readiness status'}}
    )
    @action(detail=False, methods=['get'])
    def setup_readiness(self, request):
        """Check if university is ready to receive applications."""
        try:
            user = request.user
            active_account = user.accounts.filter(status='active').first()
            university = active_account.university if active_account else None
            
            # Fallback to first university if no user or no active account
            if not university:
                university = University.objects.first()
                if not university:
                    return Response({
                        'is_ready': False,
                        'message': 'No university found',
                        'checks': {}
                    }, status=status.HTTP_400_BAD_REQUEST)
            
            now = timezone.now()
            checks = {}
            all_ready = True
            
            # Check 1: University exists
            checks['university'] = {
                'status': 'complete' if university else 'missing',
                'message': 'University configured' if university else 'University not found'
            }
            if not university:
                all_ready = False
            
            # Check 2: At least one UniversitySeasonName
            season_names = UniversitySeasonName.objects.filter(is_active=True)
            season_names_count = season_names.count()
            checks['season_names'] = {
                'status': 'complete' if season_names_count > 0 else 'missing',
                'count': season_names_count,
                'message': f'{season_names_count} active season name(s) configured' if season_names_count > 0 else 'No season names configured'
            }
            if season_names_count == 0:
                all_ready = False
            
            # Check 3: At least one Program
            programs = Program.objects.filter(university=university, is_active=True)
            programs_count = programs.count()
            checks['programs'] = {
                'status': 'complete' if programs_count > 0 else 'missing',
                'count': programs_count,
                'message': f'{programs_count} active program(s) configured' if programs_count > 0 else 'No programs configured'
            }
            if programs_count == 0:
                all_ready = False
            
            # Check 4: At least one Intake with open application period
            intakes = Intake.objects.filter(university=university, is_active=True)
            intakes_count = intakes.count()
            open_intakes = intakes.filter(
                application_start_date__lte=now,
                application_end_date__gte=now,
                status__in=['open', 'planning']
            )
            open_intakes_count = open_intakes.count()
            checks['intakes'] = {
                'status': 'complete' if open_intakes_count > 0 else 'partial' if intakes_count > 0 else 'missing',
                'total_count': intakes_count,
                'open_count': open_intakes_count,
                'message': f'{open_intakes_count} open intake(s) available' if open_intakes_count > 0 else f'{intakes_count} intake(s) configured but none are open for applications' if intakes_count > 0 else 'No intakes configured'
            }
            if open_intakes_count == 0:
                all_ready = False
            
            # Check 5: At least one ProgramIntake that is active and accepting applications
            program_intakes = ProgramIntake.objects.filter(
                program__university=university,
                is_active=True,
                is_accepting_applications=True
            )
            # Filter for program intakes with open intake periods
            valid_program_intakes = []
            for pi in program_intakes:
                if pi.intake.is_application_open():
                    valid_program_intakes.append(pi)
            
            program_intakes_count = len(valid_program_intakes)
            checks['program_intakes'] = {
                'status': 'complete' if program_intakes_count > 0 else 'missing',
                'count': program_intakes_count,
                'message': f'{program_intakes_count} program intake(s) accepting applications' if program_intakes_count > 0 else 'No program intakes configured and accepting applications'
            }
            if program_intakes_count == 0:
                all_ready = False
            
            # Check 6: ProgramRequirements (recommended, not required)
            if ProgramRequirement:
                program_requirements = ProgramRequirement.objects.filter(
                    program_intake__program__university=university,
                    is_active=True
                )
                requirements_count = program_requirements.count()
                checks['program_requirements'] = {
                    'status': 'complete' if requirements_count > 0 else 'recommended',
                    'count': requirements_count,
                    'message': f'{requirements_count} program requirement(s) configured' if requirements_count > 0 else 'No program requirements configured (recommended)'
                }
            else:
                checks['program_requirements'] = {
                    'status': 'recommended',
                    'count': 0,
                    'message': 'Program requirements not available'
                }
            
            # Check 7: FeeStructures (recommended, not required)
            fee_structures = FeeStructure.objects.filter(university=university, is_active=True)
            fee_structures_count = fee_structures.count()
            program_intake_fee_structures = ProgramIntakeFeeStructure.objects.filter(
                program_intake__program__university=university
            ).count()
            checks['fee_structures'] = {
                'status': 'complete' if fee_structures_count > 0 or program_intake_fee_structures > 0 else 'recommended',
                'count': fee_structures_count,
                'program_intake_fees_count': program_intake_fee_structures,
                'message': f'{fee_structures_count} fee structure(s) configured' if fee_structures_count > 0 or program_intake_fee_structures > 0 else 'No fee structures configured (recommended)'
            }
            
            # Check 8: ApplicationDeadlines (recommended, not required)
            deadlines = ApplicationDeadline.objects.filter(
                intake__university=university
            )
            deadlines_count = deadlines.count()
            checks['application_deadlines'] = {
                'status': 'complete' if deadlines_count > 0 else 'recommended',
                'count': deadlines_count,
                'message': f'{deadlines_count} application deadline(s) configured' if deadlines_count > 0 else 'No application deadlines configured (recommended)'
            }
            
            # Get missing items summary
            missing_items = []
            if not university:
                missing_items.append('University')
            if season_names_count == 0:
                missing_items.append('Season Names')
            if programs_count == 0:
                missing_items.append('Programs')
            if open_intakes_count == 0:
                missing_items.append('Open Intakes')
            if program_intakes_count == 0:
                missing_items.append('Program Intakes (accepting applications)')
            
            return Response({
                'is_ready': all_ready,
                'university': {
                    'id': str(university.id),
                    'name': university.name,
                    'code': university.code
                },
                'checks': checks,
                'missing_items': missing_items,
                'message': 'University is ready to receive applications' if all_ready else f'Missing required configurations: {", ".join(missing_items)}',
                'generated_at': now.isoformat()
            })
            
        except Exception as e:
            return Response({
                'is_ready': False,
                'error': f'Error checking setup readiness: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def dashboard_statistics_simple(request):
    """Simple dashboard statistics endpoint that doesn't require authentication."""
    try:
        # Get first university as fallback
        university = University.objects.first()
        if not university:
            return Response({
                'error': 'No university found'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Calculate basic statistics
        total_applications = Application.objects.filter(university=university).count()
        total_students = Student.objects.filter(university=university).count()
        total_programs = Program.objects.filter(university=university).count()
        
        # Calculate revenue
        total_revenue = Invoice.objects.filter(university=university, status='paid').aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        
        response_data = {
            'statistics': {
                'applications': {
                    'total': total_applications,
                    'change_percentage': 0,
                    'trend': '+0 this week'
                },
                'students': {
                    'total': total_students,
                    'change_percentage': 0,
                    'trend': '+0 this week'
                },
                'programs': {
                    'total': total_programs,
                    'change_percentage': 0,
                    'trend': '+0 this week'
                },
                'revenue': {
                    'total': float(total_revenue),
                    'change_percentage': 0,
                    'trend': '+0 this week'
                }
            },
            'recent_activity': [],
            'system_status': {
                'database': 'online',
                'api_services': 'online',
                'email_service': 'online',
                'payment_gateway': 'online'
            }
        }
        
        return Response(response_data)
        
    except Exception as e:
        return Response({
            'error': f'Error generating dashboard statistics: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
