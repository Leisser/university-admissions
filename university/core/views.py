"""
Core views for the University Management System
"""

from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.views import View
from rest_framework import viewsets, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from .permissions import (
    CanManageUsers, CanViewUsers, CanManageRoles, CanViewRoles,
    CanManageUniversity, IsSuperUser
)
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, extend_schema_view
import json

from .models import University, Account
# Conditional imports for models that may not exist
try:
    from .models import Role, Permission, AccountPermission, assign_permission_to_account, remove_permission_from_account, get_account_permissions
except ImportError:
    Role = None
    Permission = None
    AccountPermission = None
    def assign_permission_to_account(*args, **kwargs):
        raise NotImplementedError("Permission system not available")
    def remove_permission_from_account(*args, **kwargs):
        raise NotImplementedError("Permission system not available")
    def get_account_permissions(*args, **kwargs):
        return []
from .serializers import (
    UniversitySerializer, UserSerializer, UserProfileUpdateSerializer, AccountSerializer
)
# Conditional serializer imports
try:
    from .serializers import RoleSerializer, PermissionSerializer, AccountPermissionSerializer
except ImportError:
    RoleSerializer = None
    PermissionSerializer = None
    AccountPermissionSerializer = None

User = get_user_model()


def health_check(request):
    """Health check endpoint"""
    return JsonResponse({
        'status': 'healthy',
        'message': 'University Management System is running',
        'version': '1.0.0'
    })


@method_decorator(csrf_exempt, name='dispatch')
class ChangePasswordView(View):
    """API endpoint to change user password"""
    
    def post(self, request):
        try:
            data = json.loads(request.body)
            email = data.get('email')
            password = data.get('password')
            
            if not email or not password:
                return JsonResponse({
                    'success': False,
                    'error': 'Email and password are required'
                }, status=400)
            
            try:
                user = User.objects.get(email=email)
                user.set_password(password)
                user.save()
                
                return JsonResponse({
                    'success': True,
                    'message': f'Password changed successfully for {email}'
                })
                
            except User.DoesNotExist:
                return JsonResponse({
                    'success': False,
                    'error': f'User with email {email} does not exist'
                }, status=404)
                
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Invalid JSON data'
            }, status=400)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Error changing password: {str(e)}'
            }, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class SetAdminPasswordView(View):
    """API endpoint to set admin password to admin123"""
    
    def post(self, request):
        try:
            # Set admin password to admin123
            admin_email = 'admin@university.com'
            admin_password = 'admin123'
            
            try:
                user = User.objects.get(email=admin_email)
                user.set_password(admin_password)
                user.save()
                
                return JsonResponse({
                    'success': True,
                    'message': f'Admin password set to "admin123" for {admin_email}',
                    'login_url': '/admin/login/',
                    'credentials': {
                        'email': admin_email,
                        'password': admin_password
                    }
                })
                
            except User.DoesNotExist:
                return JsonResponse({
                    'success': False,
                    'error': f'Admin user with email {admin_email} does not exist'
                }, status=404)
                
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Error setting admin password: {str(e)}'
            }, status=500)


# Public views for login forms
@extend_schema_view(
    list=extend_schema(tags=['Universities'], summary='List active universities'),
    retrieve=extend_schema(tags=['Universities'], summary='Get university details')
)
class PublicUniversitiesViewSet(viewsets.ReadOnlyModelViewSet):
    """Public endpoint for universities (used in login forms)"""
    queryset = University.objects.filter(is_active=True)
    serializer_class = UniversitySerializer
    permission_classes = []  # No authentication required
    pagination_class = None  # Return all universities for dropdown


# ViewSets for API endpoints
@extend_schema_view(
    list=extend_schema(tags=['Universities'], summary='List all universities'),
    create=extend_schema(tags=['Universities'], summary='Create university'),
    retrieve=extend_schema(tags=['Universities'], summary='Get university details'),
    update=extend_schema(tags=['Universities'], summary='Update university'),
    partial_update=extend_schema(tags=['Universities'], summary='Partially update university'),
    destroy=extend_schema(tags=['Universities'], summary='Delete university')
)
class UniversityViewSet(viewsets.ModelViewSet):
    queryset = University.objects.all()
    serializer_class = UniversitySerializer
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        """
        Allow public access to list universities for login page,
        but require proper permissions for other actions.
        """
        if self.action == 'list':
            permission_classes = [AllowAny]
        elif self.action in ['retrieve']:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [CanManageUniversity]
        return [permission() for permission in permission_classes]


@extend_schema_view(
    list=extend_schema(tags=['Authentication'], summary='List all users'),
    create=extend_schema(tags=['Authentication'], summary='Create user'),
    retrieve=extend_schema(tags=['Authentication'], summary='Get user details'),
    update=extend_schema(tags=['Authentication'], summary='Update user'),
    partial_update=extend_schema(tags=['Authentication'], summary='Partially update user'),
    destroy=extend_schema(tags=['Authentication'], summary='Delete user')
)
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        """Set permissions based on action."""
        if self.action in ['list', 'retrieve']:
            permission_classes = [CanViewUsers]
        else:
            permission_classes = [CanManageUsers]
        return [permission() for permission in permission_classes]


@extend_schema_view(
    list=extend_schema(tags=['Accounts'], summary='List all accounts'),
    create=extend_schema(tags=['Accounts'], summary='Create account'),
    retrieve=extend_schema(tags=['Accounts'], summary='Get account details'),
    update=extend_schema(tags=['Accounts'], summary='Update account'),
    partial_update=extend_schema(tags=['Accounts'], summary='Partially update account'),
    destroy=extend_schema(tags=['Accounts'], summary='Delete account')
)
class AccountViewSet(viewsets.ModelViewSet):
    queryset = Account.objects.all()
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'user__full_name', 'university__name', 'account_type', 'department']
    filter_backends = [filters.SearchFilter]
    
    def get_queryset(self):
        """Filter accounts based on user's access level."""
        queryset = super().get_queryset()
        
        # Superusers can see all accounts
        if self.request.user.is_superuser:
            return queryset
        
        # Users with "Manage Roles" permission can see all accounts
        if hasattr(self.request.user, 'active_account') and self.request.user.active_account:
            from .models import has_permission
            if has_permission(self.request.user.active_account, 'roles.manage'):
                return queryset
        
        # Regular users can only see their own accounts
        return queryset.filter(user=self.request.user)


@extend_schema(
    tags=['Accounts'],
    summary='Search all accounts',
    description='Search and filter all accounts with various parameters. Requires superuser or roles.manage permission.',
    parameters=[
        {
            'name': 'search',
            'in': 'query',
            'description': 'Search by user name, email, university name, account type, or department',
            'required': False,
            'schema': {'type': 'string'}
        },
        {
            'name': 'university_id',
            'in': 'query',
            'description': 'Filter by university ID',
            'required': False,
            'schema': {'type': 'string', 'format': 'uuid'}
        },
        {
            'name': 'account_type',
            'in': 'query',
            'description': 'Filter by account type (student, staff, parent, applicant, alumni)',
            'required': False,
            'schema': {'type': 'string', 'enum': ['student', 'staff', 'parent', 'applicant', 'alumni']}
        },
        {
            'name': 'status',
            'in': 'query',
            'description': 'Filter by status (active, inactive, suspended, pending)',
            'required': False,
            'schema': {'type': 'string', 'enum': ['active', 'inactive', 'suspended', 'pending']}
        },
        {
            'name': 'department',
            'in': 'query',
            'description': 'Filter by department',
            'required': False,
            'schema': {'type': 'string'}
        },
        {
            'name': 'user_name',
            'in': 'query',
            'description': 'Search by user full name (first name, last name, or full name)',
            'required': False,
            'schema': {'type': 'string'}
        },
        {
            'name': 'email',
            'in': 'query',
            'description': 'Search by user email',
            'required': False,
            'schema': {'type': 'string'}
        }
    ]
)
class SearchAccountsView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Search and filter all accounts with various parameters."""
        from .models import Account, has_permission
        
        # Check if user has permission to search all accounts
        user = request.user
        can_search_all = False
        
        if user.is_superuser:
            can_search_all = True
        elif hasattr(user, 'active_account') and user.active_account:
            if has_permission(user.active_account, 'roles.manage'):
                can_search_all = True
        
        if not can_search_all:
            return Response({
                'error': 'Permission denied',
                'details': 'You do not have permission to search all accounts. Only superusers and users with roles.manage permission can access this endpoint.'
            }, status=403)
        
        # Get search parameters
        search_query = request.query_params.get('search', '').strip()
        university_id = request.query_params.get('university_id')
        account_type = request.query_params.get('account_type')
        status = request.query_params.get('status', 'active')  # Default to active
        department = request.query_params.get('department', '').strip()
        user_name = request.query_params.get('user_name', '').strip()
        email = request.query_params.get('email', '').strip()
        
        # Start with all accounts
        queryset = Account.objects.select_related('user', 'university').all()
        
        # Apply filters
        if university_id:
            queryset = queryset.filter(university_id=university_id)
        
        if account_type:
            queryset = queryset.filter(account_type=account_type)
        
        if status:
            queryset = queryset.filter(status=status)
        
        if department:
            queryset = queryset.filter(department__icontains=department)
        
        if email:
            queryset = queryset.filter(user__email__icontains=email)
        
        # Handle user name search (first name, last name, or full name)
        if user_name:
            from django.db import models as django_models
            queryset = queryset.filter(
                django_models.Q(user__first_name__icontains=user_name) |
                django_models.Q(user__last_name__icontains=user_name) |
                django_models.Q(user__first_name__icontains=user_name.split()[0]) |
                django_models.Q(user__last_name__icontains=user_name.split()[-1] if len(user_name.split()) > 1 else '')
            )
        
        # Handle general search query
        if search_query:
            from django.db import models as django_models
            queryset = queryset.filter(
                django_models.Q(user__first_name__icontains=search_query) |
                django_models.Q(user__last_name__icontains=search_query) |
                django_models.Q(user__email__icontains=search_query) |
                django_models.Q(university__name__icontains=search_query) |
                django_models.Q(account_type__icontains=search_query) |
                django_models.Q(department__icontains=search_query) |
                django_models.Q(student_id__icontains=search_query) |
                django_models.Q(employee_id__icontains=search_query)
            )
        
        # Serialize the results
        serializer = AccountSerializer(queryset, many=True)
        
        return Response({
            'count': queryset.count(),
            'results': serializer.data,
            'filters_applied': {
                'search': search_query,
                'university_id': university_id,
                'account_type': account_type,
                'status': status,
                'department': department,
                'user_name': user_name,
                'email': email
            }
        }, status=200)


@extend_schema_view(
    get=extend_schema(tags=['Profile'], summary='Get current user profile'),
    put=extend_schema(tags=['Profile'], summary='Update current user profile'),
    patch=extend_schema(tags=['Profile'], summary='Partially update current user profile')
)
class UserProfileView(APIView):
    """
    View for managing current user's profile information.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get current user's profile information."""
        serializer = UserProfileUpdateSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request):
        """Update current user's profile information."""
        serializer = UserProfileUpdateSerializer(request.user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def patch(self, request):
        """Partially update current user's profile information."""
        serializer = UserProfileUpdateSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema_view(
    post=extend_schema(tags=['Account Assignment'], summary='Assign account to user')
)
class AssignAccountToUserView(APIView):
    """
    View for assigning an account to a user with a specific role.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Assign an account to a user with a specific role."""
        user_id = request.data.get('user_id')
        role_id = request.data.get('role_id')
        university_id = request.data.get('university_id')
        account_type = request.data.get('account_type', 'staff')
        department = request.data.get('department', '')
        student_id = request.data.get('student_id', '')
        employee_id = request.data.get('employee_id', '')
        
        # Validate required fields
        if not user_id:
            return Response({'error': 'User ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        if not role_id:
            return Response({'error': 'Role ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        if not university_id:
            return Response({'error': 'University ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Get the user
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        
        try:
            # Get the role
            role = Role.objects.get(id=role_id)
        except Role.DoesNotExist:
            return Response({'error': 'Role not found'}, status=status.HTTP_404_NOT_FOUND)
        
        try:
            # Get the university
            university = University.objects.get(id=university_id)
        except University.DoesNotExist:
            return Response({'error': 'University not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Check if user already has an account for this university
        existing_account = Account.objects.filter(
            user=user,
            university=university,
            account_type=account_type
        ).first()
        
        if existing_account:
            # Update the existing account instead of creating a new one
            existing_account.department = department
            existing_account.student_id = student_id
            existing_account.employee_id = employee_id
            existing_account.status = 'active'  # Ensure it's active
            existing_account.save()
            
            # Check if the role is already assigned
            try:
                from .models import AccountRole
            except ImportError:
                AccountRole = None
            
            if AccountRole is None:
                return Response({
                    'error': 'Role system not available'
                }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
            
            existing_role = AccountRole.objects.filter(
                account=existing_account,
                role=role,
                is_active=True
            ).first()
            
            if not existing_role:
                # Assign the new role to the existing account
                AccountRole.objects.create(
                    account=existing_account,
                    role=role,
                    assigned_by=request.user,
                    is_active=True
                )
            
            # Serialize the response
            account_serializer = AccountSerializer(existing_account)
            
            return Response({
                'message': f'Updated existing {account_type} account and assigned role',
                'account': account_serializer.data,
                'role': {
                    'id': role.id,
                    'name': role.name,
                    'description': role.description
                }
            }, status=status.HTTP_200_OK)
        
        # Create the account
        account_data = {
            'user': user,
            'university': university,
            'account_type': account_type,
            'department': department,
            'student_id': student_id,
            'employee_id': employee_id,
            'status': 'active',
            'created_by': request.user
        }
        
        account = Account.objects.create(**account_data)
        
        # Assign the role to the account
        try:
            from .models import AccountRole
        except ImportError:
            AccountRole = None
        
        if AccountRole is None:
            return Response({
                'error': 'Role system not available'
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        
        account_role = AccountRole.objects.create(
            account=account,
            role=role,
            assigned_by=request.user,
            is_active=True
        )
        
        # Serialize the response
        account_serializer = AccountSerializer(account)
        
        return Response({
            'message': 'Account assigned successfully',
            'account': account_serializer.data,
            'role': {
                'id': role.id,
                'name': role.name,
                'description': role.description
            }
        }, status=status.HTTP_201_CREATED)


if Role is not None and RoleSerializer is not None:
    @extend_schema_view(
        list=extend_schema(tags=['Roles & Permissions'], summary='List all roles'),
        create=extend_schema(tags=['Roles & Permissions'], summary='Create role'),
        retrieve=extend_schema(tags=['Roles & Permissions'], summary='Get role details'),
        update=extend_schema(tags=['Roles & Permissions'], summary='Update role'),
        partial_update=extend_schema(tags=['Roles & Permissions'], summary='Partially update role'),
        destroy=extend_schema(tags=['Roles & Permissions'], summary='Delete role')
    )
    class RoleViewSet(viewsets.ModelViewSet):
        queryset = Role.objects.all()
        serializer_class = RoleSerializer
        permission_classes = [IsAuthenticated]
        
        def get_permissions(self):
            """Set permissions based on action."""
            if self.action in ['list', 'retrieve']:
                permission_classes = [CanViewRoles]
            else:
                permission_classes = [CanManageRoles]
            return [permission() for permission in permission_classes]
else:
    RoleViewSet = None


if Permission is not None and PermissionSerializer is not None:
    @extend_schema_view(
        list=extend_schema(tags=['Roles & Permissions'], summary='List all permissions'),
        create=extend_schema(tags=['Roles & Permissions'], summary='Create permission'),
        retrieve=extend_schema(tags=['Roles & Permissions'], summary='Get permission details'),
        update=extend_schema(tags=['Roles & Permissions'], summary='Update permission'),
        partial_update=extend_schema(tags=['Roles & Permissions'], summary='Partially update permission'),
        destroy=extend_schema(tags=['Roles & Permissions'], summary='Delete permission')
    )
    class PermissionViewSet(viewsets.ModelViewSet):
        queryset = Permission.objects.all()
        serializer_class = PermissionSerializer
        permission_classes = [IsAuthenticated]
else:
    PermissionViewSet = None


# API Views
@extend_schema(
    tags=['Authentication'],
    summary='Get CSRF token',
    description='Retrieve CSRF token for authenticated requests'
)
class CSRFView(APIView):
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get CSRF token for frontend"""
        from django.middleware.csrf import get_token
        token = get_token(request)
        return Response({'csrfToken': token})


@extend_schema(
    tags=['Authentication'],
    summary='User login',
    description='Authenticate user and return session data'
)
class LoginView(APIView):
    permission_classes = [AllowAny]
    
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def post(self, request):
        """
        Enhanced login endpoint supporting multiple authentication methods:
        1. Email + Password
        2. Phone + Password
        3. Student ID + Token (OTP-based)
        """
        # Debug logging (can be removed in production)
        # print(f"Login request received: {request.method}")
        # print(f"Request headers: {dict(request.headers)}")
        # print(f"Request data: {request.data}")
        # print(f"CSRF token in headers: {request.headers.get('X-CSRFToken')}")
        
        from .auth_utils import authenticate_user, log_login_attempt
        from .models import Account
        
        identifier = request.data.get('identifier', '').strip()
        password = request.data.get('password')
        token = request.data.get('token')
        university_id = request.data.get('university_id')
        
        # Get client info for logging
        ip_address = request.META.get('REMOTE_ADDR', '')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Validation
        if not identifier:
            return Response({
                'error': 'Identifier is required',
                'error_code': 'MISSING_IDENTIFIER',
                'details': 'Please provide an email, phone number, or student ID'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not university_id:
            return Response({
                'error': 'University selection is required',
                'error_code': 'MISSING_UNIVERSITY',
                'details': 'Please select a university from the dropdown'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Try to authenticate
        user, error = authenticate_user(identifier, password, token, university_id)
        
        if user:
            # Check if user has an active account for this university
            try:
                accounts = Account.objects.filter(
                    user=user,
                    university_id=university_id,
                    status='active'
                )
                if not accounts.exists():
                    raise Account.DoesNotExist
                # Get the first active account (could be student, staff, etc.)
                account = accounts.first()
            except Account.DoesNotExist:
                # Auto-create student account for existing users
                try:
                    university = University.objects.get(id=university_id)
                    
                    # Create a student account automatically
                    account = Account.objects.create(
                        user=user,
                        university=university,
                        account_type='student',
                        status='active'
                    )
                    
                    # Get or create a basic student role
                    try:
                        from .models import Role, AccountRole
                    except ImportError:
                        Role = None
                        AccountRole = None
                    
                    if Role and AccountRole:
                        student_role, created = Role.objects.get_or_create(
                            name='Student',
                            defaults={
                                'description': 'Basic student role with limited permissions',
                                'is_active': True
                            }
                        )
                        
                        # Assign the student role to the account
                        AccountRole.objects.get_or_create(
                            account=account,
                            role=student_role,
                            defaults={'is_active': True}
                        )
                    
                    # Log the auto-creation
                    log_login_attempt(identifier, university_id, ip_address, user_agent, True, 'Auto-created student account')
                    
                except University.DoesNotExist:
                    log_login_attempt(identifier, university_id, ip_address, user_agent, False, 'University not found')
                    return Response({
                        'error': 'University not found',
                        'error_code': 'UNIVERSITY_NOT_FOUND',
                        'details': 'The specified university does not exist.'
                    }, status=status.HTTP_400_BAD_REQUEST)
                except Exception as e:
                    log_login_attempt(identifier, university_id, ip_address, user_agent, False, f'Failed to create student account: {str(e)}')
                    return Response({
                        'error': 'Account creation failed',
                        'error_code': 'ACCOUNT_CREATION_FAILED',
                        'details': 'Failed to create student account. Please contact support.'
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # Check if user has appropriate roles for access
            try:
                from .models import AccountRole
            except ImportError:
                AccountRole = None
            
            account_roles = []
            if AccountRole:
                account_roles = AccountRole.objects.filter(account=account, is_active=True)
            user_roles = [ar.role for ar in account_roles]
            
            # Define permissions for different access levels
            admin_permissions = ['dashboard.access', 'admin.access', 'staff.access']
            student_permissions = ['student.access', 'applications.view', 'applications.create']
            
            # Check for admin/staff access
            has_admin_access = any(
                account_role.role.role_permissions.filter(
                    permission__code__in=admin_permissions
                ).exists() for account_role in account_roles
            ) or user.is_superuser or user.is_staff
            
            # Check for student access
            has_student_access = (
                account.account_type == 'student' or
                any(account_role.role.name.lower() == 'student' for account_role in account_roles) or
                any(
                    account_role.role.role_permissions.filter(
                        permission__code__in=student_permissions
                    ).exists() for account_role in account_roles
                )
            )
            
            # Allow access if user has either admin or student permissions
            if not (has_admin_access or has_student_access):
                # Log failed attempt
                log_login_attempt(identifier, university_id, ip_address, user_agent, False, 'Insufficient permissions for any access')
                return Response({
                    'error': 'Access denied',
                    'error_code': 'INSUFFICIENT_PERMISSIONS',
                    'details': 'You do not have permission to access the system. Please contact your administrator to request access.'
                }, status=status.HTTP_403_FORBIDDEN)
            
            # Successful login
            from django.contrib.auth import login
            login(request, user)
            
            # Set the active account
            user.active_account = account
            user.save()
            
            # Log successful attempt
            log_login_attempt(identifier, university_id, ip_address, user_agent, True, '')
            
            # Get user roles and permissions
            user_permissions = []
            roles_data = []
            for account_role in account_roles:
                role = account_role.role
                role_permissions = role.role_permissions.values_list('permission__code', flat=True)
                user_permissions.extend(role_permissions)
                roles_data.append({
                    'id': str(role.id),
                    'name': role.name,
                    'description': role.description,
                    'permissions': list(role_permissions)
                })
            
            # Get all available accounts for this user and university
            all_accounts = Account.objects.filter(
                user=user,
                university_id=university_id,
                status='active'
            )
            
            available_accounts = []
            for acc in all_accounts:
                available_accounts.append({
                    'id': str(acc.id),
                    'account_type': acc.account_type,
                    'status': acc.status,
                    'student_id': acc.student_id,
                    'created_at': acc.created_at.isoformat()
                })
            
            return Response({
                'message': 'Login successful',
                'token': 'session-token',  # In a real app, you'd generate a JWT token
                'user': {
                    'id': str(user.id),
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'full_name': user.get_full_name(),
                    'phone_number': user.phone_number,
                    'is_superuser': user.is_superuser,
                    'is_staff': user.is_staff,
                    'is_active': user.is_active,
                    'date_joined': user.date_joined.isoformat(),
                    'last_login': user.last_login.isoformat() if user.last_login else None
                },
                'active_account': {
                    'id': str(account.id),
                    'university': {
                        'id': str(account.university.id),
                        'name': account.university.name,
                        'code': account.university.code
                    },
                    'account_type': account.account_type,
                    'status': account.status,
                    'student_id': account.student_id,
                    'created_at': account.created_at.isoformat()
                },
                'roles': roles_data,
                'permissions': list(set(user_permissions)),  # Remove duplicates
                'available_accounts': available_accounts
            }, status=status.HTTP_200_OK)
        else:
            # Failed login
            log_login_attempt(identifier, university_id, ip_address, user_agent, False, error)
            
            # Provide specific error messages based on the error
            if 'not found' in error.lower():
                return Response({
                    'error': 'User not found',
                    'error_code': 'USER_NOT_FOUND',
                    'details': 'No account found with the provided credentials. Please check your email/phone number and try again.'
                }, status=status.HTTP_401_UNAUTHORIZED)
            elif 'password' in error.lower():
                return Response({
                    'error': 'Invalid password',
                    'error_code': 'INVALID_PASSWORD',
                    'details': 'The password you entered is incorrect. Please try again or use the "Forgot Password" option.'
                }, status=status.HTTP_401_UNAUTHORIZED)
            elif 'token' in error.lower():
                return Response({
                    'error': 'Invalid or expired token',
                    'error_code': 'INVALID_TOKEN',
                    'details': 'The verification token is invalid or has expired. Please request a new token.'
                }, status=status.HTTP_401_UNAUTHORIZED)
            elif 'inactive' in error.lower():
                return Response({
                    'error': 'Account deactivated',
                    'error_code': 'ACCOUNT_INACTIVE',
                    'details': 'Your account has been deactivated. Please contact your administrator for assistance.'
                }, status=status.HTTP_401_UNAUTHORIZED)
            else:
                return Response({
                    'error': 'Authentication failed',
                    'error_code': 'AUTH_FAILED',
                    'details': error or 'Invalid credentials. Please check your information and try again.'
                }, status=status.HTTP_401_UNAUTHORIZED)


@extend_schema(
    tags=['Authentication'],
    summary='User registration',
    description='Register a new user account'
)
class RegisterView(APIView):
    permission_classes = [AllowAny]
    
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def post(self, request):
        """
        User registration endpoint for student portal.
        Creates a new user account and associated student account.
        """
        from .models import Account
        
        # Try to import Role and AccountRole
        try:
            from .models import Role, AccountRole
        except ImportError:
            Role = None
            AccountRole = None
        
        # Extract registration data
        email = request.data.get('email', '').strip()
        password = request.data.get('password')
        first_name = request.data.get('first_name', '').strip()
        last_name = request.data.get('last_name', '').strip()
        phone_number = request.data.get('phone_number', '').strip()
        university_id = request.data.get('university_id')
        
        # Validation
        if not email:
            return Response({
                'error': 'Email is required',
                'error_code': 'MISSING_EMAIL'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not password:
            return Response({
                'error': 'Password is required',
                'error_code': 'MISSING_PASSWORD'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not university_id:
            return Response({
                'error': 'University selection is required',
                'error_code': 'MISSING_UNIVERSITY'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already exists
        if User.objects.filter(email=email).exists():
            return Response({
                'error': 'User with this email already exists',
                'error_code': 'USER_EXISTS'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if phone number is provided and unique
        if phone_number and User.objects.filter(phone_number=phone_number).exists():
            return Response({
                'error': 'User with this phone number already exists',
                'error_code': 'PHONE_EXISTS'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Get university
            university = University.objects.get(id=university_id)
        except University.DoesNotExist:
            return Response({
                'error': 'University not found',
                'error_code': 'UNIVERSITY_NOT_FOUND'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Create user
            user = User.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number,
                is_active=True
            )
            
            # Create student account
            account = Account.objects.create(
                user=user,
                university=university,
                account_type='student',
                status='active'
            )
            
            # Get or create student role
            student_role, created = Role.objects.get_or_create(
                name='Student',
                defaults={
                    'description': 'Basic student role with limited permissions',
                    'is_active': True
                }
            )
            
            # Assign student role to account
            AccountRole.objects.get_or_create(
                account=account,
                role=student_role,
                defaults={'is_active': True}
            )
            
            return Response({
                'success': True,
                'message': 'Registration successful',
                'user': {
                    'id': str(user.id),
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'full_name': user.get_full_name(),
                    'phone_number': user.phone_number,
                    'is_active': user.is_active,
                    'date_joined': user.date_joined.isoformat()
                },
                'account': {
                    'id': str(account.id),
                    'university': {
                        'id': str(university.id),
                        'name': university.name,
                        'code': university.code
                    },
                    'account_type': account.account_type,
                    'status': account.status
                }
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'error': f'Registration failed: {str(e)}',
                'error_code': 'REGISTRATION_FAILED'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    tags=['Authentication'],
    summary='User logout',
    description='Logout user and clear session'
)
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        return Response({'message': 'Logout endpoint'}, status=status.HTTP_200_OK)


@extend_schema(
    tags=['Authentication'],
    summary='Get current user',
    description='Get current authenticated user details'
)
class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get current authenticated user information with roles and permissions."""
        user = request.user
        
        # Get active account if available
        active_account = None
        if hasattr(user, 'active_account') and user.active_account:
            account = user.active_account
            active_account = {
                'id': str(account.id),
                'university': {
                    'id': str(account.university.id),
                    'name': account.university.name,
                    'code': account.university.code
                },
                'account_type': account.account_type,
                'status': account.status,
                'student_id': account.student_id,
                'created_at': account.created_at.isoformat()
            }
            
            # Get user roles and permissions
            try:
                from .models import AccountRole
            except ImportError:
                AccountRole = None
            
            account_roles = []
            if AccountRole:
                account_roles = AccountRole.objects.filter(account=account, is_active=True)
            user_permissions = []
            roles_data = []
            
            for account_role in account_roles:
                role = account_role.role
                role_permissions = role.role_permissions.values_list('permission__code', flat=True)
                user_permissions.extend(role_permissions)
                roles_data.append({
                    'id': str(role.id),
                    'name': role.name,
                    'description': role.description,
                    'permissions': list(role_permissions)
                })
        else:
            # For superusers without specific accounts
            roles_data = []
            user_permissions = ['*'] if user.is_superuser else []
        
        # Check if user has a faculty profile
        faculty_profile = None
        if hasattr(user, 'faculty_profile'):
            try:
                faculty = user.faculty_profile
                faculty_profile = {
                    'id': str(faculty.id),
                    'faculty_id': faculty.faculty_id,
                    'first_name': faculty.first_name,
                    'last_name': faculty.last_name,
                    'full_name': faculty.get_full_name(),
                    'email': faculty.email,
                    'employment_type': faculty.employment_type,
                    'status': faculty.status,
                }
            except Exception:
                pass

        return Response({
            'user': {
                'id': str(user.id),
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'full_name': user.get_full_name(),
                'phone_number': user.phone_number,
                'is_superuser': user.is_superuser,
                'is_staff': user.is_staff,
                'is_active': user.is_active,
                'date_joined': user.date_joined.isoformat(),
                'last_login': user.last_login.isoformat() if user.last_login else None
            },
            'active_account': active_account,
            'faculty_profile': faculty_profile,
            'roles': roles_data,
            'permissions': list(set(user_permissions))  # Remove duplicates
        }, status=status.HTTP_200_OK)


@extend_schema(
    tags=['Accounts'],
    summary='Get user accounts',
    description='Get all accounts for the current user with optional filtering',
    parameters=[
        {
            'name': 'university_id',
            'in': 'query',
            'description': 'Filter accounts by university ID',
            'required': False,
            'schema': {'type': 'string', 'format': 'uuid'}
        },
        {
            'name': 'account_type',
            'in': 'query',
            'description': 'Filter accounts by account type (student, staff, parent, applicant, alumni)',
            'required': False,
            'schema': {'type': 'string', 'enum': ['student', 'staff', 'parent', 'applicant', 'alumni']}
        },
        {
            'name': 'status',
            'in': 'query',
            'description': 'Filter accounts by status (active, inactive, suspended, pending)',
            'required': False,
            'schema': {'type': 'string', 'enum': ['active', 'inactive', 'suspended', 'pending']}
        },
        {
            'name': 'department',
            'in': 'query',
            'description': 'Filter accounts by department',
            'required': False,
            'schema': {'type': 'string'}
        }
    ]
)
class UserAccountsView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get all accounts for the current user with optional filtering."""
        user = request.user
        
        # Get filter parameters
        university_id = request.query_params.get('university_id')
        account_type = request.query_params.get('account_type')
        account_status = request.query_params.get('status', 'active')  # Default to active
        department = request.query_params.get('department')
        
        # Get all accounts for this user with filters
        from .models import Account
        
        # AccountRole not needed for this query, but import if available for role filtering
        try:
            from .models import AccountRole
        except ImportError:
            AccountRole = None
        
        queryset = Account.objects.filter(user=user)
        
        # Apply filters
        if university_id:
            queryset = queryset.filter(university_id=university_id)
        
        if account_type:
            queryset = queryset.filter(account_type=account_type)
        
        if account_status:
            queryset = queryset.filter(status=account_status)
        
        if department:
            queryset = queryset.filter(department__icontains=department)
        
        user_accounts = queryset
        
        accounts_data = []
        active_account = None
        
        for account in user_accounts:
            # Get roles for this account
            account_roles = []
            if AccountRole:
                account_roles = AccountRole.objects.filter(account=account, is_active=True)
            roles_data = []
            
            for account_role in account_roles:
                role = account_role.role
                roles_data.append({
                    'id': str(role.id),
                    'name': role.name,
                    'description': role.description
                })
            
            account_data = {
                'id': str(account.id),
                'university': {
                    'id': str(account.university.id),
                    'name': account.university.name,
                    'code': account.university.code
                },
                'account_type': account.account_type,
                'status': account.status,
                'student_id': account.student_id,
                'employee_id': account.employee_id,
                'department': account.department,
                'program': account.program,
                'created_at': account.created_at.isoformat(),
                'role': roles_data[0] if roles_data else None  # Primary role
            }
            
            accounts_data.append(account_data)
            
            # Check if this is the active account
            if hasattr(user, 'active_account') and user.active_account and user.active_account.id == account.id:
                active_account = account_data
        
        return Response({
            'accounts': accounts_data,
            'active_account': active_account,
            'filters_applied': {
                'university_id': university_id,
                'account_type': account_type,
                'status': account_status,
                'department': department
            }
        }, status=200)


@extend_schema(
    tags=['Accounts'],
    summary='Switch account',
    description='Switch to a different account for the current user'
)
class SwitchAccountView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Switch to a different account for the current user."""
        user = request.user
        account_id = request.data.get('account_id')
        
        if not account_id:
            return Response({
                'error': 'account_id is required'
            }, status=400)
        
        try:
            # Get the account and verify it belongs to the user
            from .models import Account
            
            # Try to import AccountRole for role retrieval
            try:
                from .models import AccountRole
            except ImportError:
                AccountRole = None
            
            account = Account.objects.get(id=account_id, user=user, status='active')
            
            # Set this as the active account
            user.active_account = account
            user.save()
            
            # Get roles for this account
            account_roles = []
            if AccountRole:
                account_roles = AccountRole.objects.filter(account=account, is_active=True)
            roles_data = []
            
            for account_role in account_roles:
                role = account_role.role
                roles_data.append({
                    'id': str(role.id),
                    'name': role.name,
                    'description': role.description
                })
            
            active_account_data = {
                'id': str(account.id),
                'university': {
                    'id': str(account.university.id),
                    'name': account.university.name,
                    'code': account.university.code
                },
                'account_type': account.account_type,
                'status': account.status,
                'student_id': account.student_id,
                'employee_id': account.employee_id,
                'department': account.department,
                'program': account.program,
                'created_at': account.created_at.isoformat(),
                'role': roles_data[0] if roles_data else None
            }
            
            return Response({
                'message': 'Account switched successfully',
                'active_account': active_account_data
            }, status=200)
            
        except Account.DoesNotExist:
            return Response({
                'error': 'Account not found or does not belong to you'
            }, status=404)
        except Exception as e:
            return Response({
                'error': f'Failed to switch account: {str(e)}'
            }, status=500)


@extend_schema(
    tags=['System'],
    summary='Dashboard access',
    description='Check dashboard access permissions'
)
class DashboardView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        return Response({'dashboard': 'data'}, status=status.HTTP_200_OK)


@extend_schema(
    tags=['Reports'],
    summary='Get statistics',
    description='Get dashboard statistics and analytics'
)
class StatisticsView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get dashboard statistics for the authenticated user's university."""
        from django.db.models import Count, Q
        from .models import Account
        from admissions.models import Application, Program, Intake
        
        # Get user's active account and university
        try:
            account = Account.objects.get(user=request.user, status='active')
            university = account.university
        except Account.DoesNotExist:
            # If no active account, return empty stats
            return Response({
                'total_students': 0,
                'applications': 0,
                'pending_reviews': 0,
                'active_programs': 0
            })
        
        # Get university-specific statistics
        try:
            # Count total students (enrolled applications)
            total_students = Application.objects.filter(
                university=university,
                status='enrolled'
            ).count()
            
            # Count total applications
            applications = Application.objects.filter(
                university=university
            ).count()
            
            # Count pending reviews
            pending_reviews = Application.objects.filter(
                university=university,
                status__in=['submitted', 'under_review']
            ).count()
            
            # Count active programs
            active_programs = Program.objects.filter(
                university=university,
                is_active=True
            ).count()
            
            stats = {
                'total_students': total_students,
                'applications': applications,
                'pending_reviews': pending_reviews,
                'active_programs': active_programs
            }
            
            return Response(stats)
            
        except Exception as e:
            # Return default stats if there's an error
            return Response({
                'total_students': 0,
                'applications': 0,
                'pending_reviews': 0,
                'active_programs': 0,
                'error': str(e)
            })


if AccountPermission is not None and AccountPermissionSerializer is not None:
    class AccountPermissionViewSet(viewsets.ModelViewSet):
        """ViewSet for managing direct account permissions."""
        queryset = AccountPermission.objects.all()
        serializer_class = AccountPermissionSerializer
        permission_classes = [IsAuthenticated]
        
        def get_permissions(self):
            """Set permissions based on action."""
            if self.action in ['list', 'retrieve']:
                permission_classes = [CanViewRoles]
            else:
                permission_classes = [CanManageRoles]
            return [permission() for permission in permission_classes]

        def get_queryset(self):
            """Filter permissions based on user's access level."""
            queryset = super().get_queryset()
            
            # Superusers can see all permissions
            if self.request.user.is_superuser:
                return queryset
            
            # Regular users can only see permissions for accounts in their university
            active_account = getattr(self.request.user, 'active_account', None)
            if active_account and active_account.university:
                return queryset.filter(account__university=active_account.university)
            
            # No permissions if no active account
            return queryset.none()

        def perform_create(self, serializer):
            """Assign the current user as the one who assigned the permission."""
            serializer.save(assigned_by=self.request.user)
else:
    AccountPermissionViewSet = None


class AssignPermissionView(APIView):
    """API view for assigning permissions to accounts."""
    permission_classes = [CanManageRoles]

    def post(self, request):
        """Assign a permission to an account."""
        try:
            account_id = request.data.get('account_id')
            permission_code = request.data.get('permission_code')
            expires_at = request.data.get('expires_at')
            reason = request.data.get('reason', '')

            if not account_id or not permission_code:
                return Response({
                    'error': 'account_id and permission_code are required'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Get the account
            try:
                account = Account.objects.get(id=account_id)
            except Account.DoesNotExist:
                return Response({
                    'error': 'Account not found'
                }, status=status.HTTP_404_NOT_FOUND)

            # Check if user has permission to assign permissions
            if not self._can_assign_permissions(request.user, account):
                return Response({
                    'error': 'You do not have permission to assign permissions to this account'
                }, status=status.HTTP_403_FORBIDDEN)

            # Get the permission
            try:
                permission = Permission.objects.get(code=permission_code)
            except Permission.DoesNotExist:
                return Response({
                    'error': 'Permission not found'
                }, status=status.HTTP_404_NOT_FOUND)

            # Assign the permission
            account_permission, created = assign_permission_to_account(
                account=account,
                permission=permission,
                assigned_by=request.user,
                expires_at=expires_at,
                reason=reason
            )

            serializer = AccountPermissionSerializer(account_permission)
            
            return Response({
                'success': True,
                'message': 'Permission assigned successfully' if created else 'Permission already exists',
                'account_permission': serializer.data
            }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

        except Exception as e:
            return Response({
                'error': f'Failed to assign permission: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self, request):
        """Remove a permission from an account."""
        try:
            account_id = request.data.get('account_id')
            permission_code = request.data.get('permission_code')

            if not account_id or not permission_code:
                return Response({
                    'error': 'account_id and permission_code are required'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Get the account
            try:
                account = Account.objects.get(id=account_id)
            except Account.DoesNotExist:
                return Response({
                    'error': 'Account not found'
                }, status=status.HTTP_404_NOT_FOUND)

            # Check if user has permission to remove permissions
            if not self._can_assign_permissions(request.user, account):
                return Response({
                    'error': 'You do not have permission to remove permissions from this account'
                }, status=status.HTTP_403_FORBIDDEN)

            # Remove the permission
            removed = remove_permission_from_account(account, permission_code)

            if removed:
                return Response({
                    'success': True,
                    'message': 'Permission removed successfully'
                })
            else:
                return Response({
                    'error': 'Permission not found for this account'
                }, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            return Response({
                'error': f'Failed to remove permission: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _can_assign_permissions(self, user, target_account):
        """Check if user can assign permissions to the target account."""
        # Superusers can assign permissions to anyone
        if user.is_superuser:
            return True

        # Check if user has active account
        active_account = getattr(user, 'active_account', None)
        if not active_account:
            return False

        # Users can only assign permissions within their own university
        if active_account.university != target_account.university:
            return False

        # Check if user has permission management rights
        # This could be a specific permission like 'permissions.manage'
        # For now, we'll allow university admins and staff with certain roles
        from .models import has_permission
        return (has_permission(active_account, 'permissions.manage') or 
                has_permission(active_account, 'users.manage') or
                active_account.account_roles.filter(
                    role__name__in=['University Admin', 'Super Admin'],
                    is_active=True
                ).exists())


class AccountPermissionsListView(APIView):
    """API view for listing all permissions for an account."""
    permission_classes = [CanViewRoles]

    def get(self, request, account_id):
        """Get all permissions for a specific account."""
        try:
            # Get the account
            try:
                account = Account.objects.get(id=account_id)
            except Account.DoesNotExist:
                return Response({
                    'error': 'Account not found'
                }, status=status.HTTP_404_NOT_FOUND)

            # Check if user can view this account's permissions
            if not self._can_view_permissions(request.user, account):
                return Response({
                    'error': 'You do not have permission to view this account\'s permissions'
                }, status=status.HTTP_403_FORBIDDEN)

            # Get all permissions (both through roles and direct assignments)
            all_permissions = get_account_permissions(account)
            
            # Get direct permissions with details
            direct_permissions = AccountPermission.objects.filter(
                account=account,
                is_active=True
            ).exclude(
                expires_at__lt=timezone.now()
            ).select_related('permission', 'assigned_by')

            # Serialize the data
            permission_data = []
            for perm in all_permissions:
                permission_data.append({
                    'id': str(perm.id),
                    'code': perm.code,
                    'name': perm.name,
                    'module': perm.module,
                    'description': perm.description,
                    'source': 'role' if perm.id in [ap.permission.id for ap in direct_permissions] else 'direct'
                })

            # Add direct permission details
            direct_permissions_data = AccountPermissionSerializer(direct_permissions, many=True).data

            return Response({
                'success': True,
                'account_id': str(account.id),
                'account_email': account.user.email,
                'total_permissions': len(permission_data),
                'permissions': permission_data,
                'direct_permissions': direct_permissions_data
            })

        except Exception as e:
            return Response({
                'error': f'Failed to get account permissions: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _can_view_permissions(self, user, target_account):
        """Check if user can view permissions for the target account."""
        # Superusers can view all permissions
        if user.is_superuser:
            return True

        # Check if user has active account
        active_account = getattr(user, 'active_account', None)
        if not active_account:
            return False

        # Users can only view permissions within their own university
        if active_account.university != target_account.university:
            return False

        # Check if user has permission to view user details
        from .models import has_permission
        return (has_permission(active_account, 'users.view') or 
                has_permission(active_account, 'permissions.view') or
                active_account.account_roles.filter(
                    role__name__in=['University Admin', 'Super Admin'],
                    is_active=True
                ).exists())