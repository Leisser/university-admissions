"""
Session-less API views that work without requiring active Django sessions.
These views use token-based authentication instead of session-based authentication.
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth import authenticate
from django.views.decorators.csrf import csrf_exempt
from .models import User, Account, University
# AccountRole may not exist - import conditionally
try:
    from .models import AccountRole
except ImportError:
    AccountRole = None
from .sessionless_auth import (
    create_api_token, get_user_from_token, get_user_active_account,
    SessionlessPermission, APITokenAuthentication
)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def sessionless_login(request):
    """
    Login endpoint that returns an API token instead of creating a session.
    This allows authentication without requiring active Django sessions.
    """
    identifier = request.data.get('identifier', '').strip()
    password = request.data.get('password')
    university_id = request.data.get('university_id')
    
    if not identifier or not password:
        return Response({
            'error': 'Identifier and password are required',
            'error_code': 'MISSING_CREDENTIALS'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    if not university_id:
        return Response({
            'error': 'University selection is required',
            'error_code': 'MISSING_UNIVERSITY'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Try to authenticate user
        if '@' in identifier:
            # Email authentication
            user = User.objects.get(email=identifier)
        elif identifier.isdigit() and len(identifier) >= 10:
            # Phone authentication
            user = User.objects.get(phone_number=identifier)
        else:
            return Response({
                'error': 'Invalid identifier format',
                'error_code': 'INVALID_IDENTIFIER'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check password
        if not user.check_password(password) or not user.is_active:
            return Response({
                'error': 'Invalid credentials',
                'error_code': 'INVALID_CREDENTIALS'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Get user's active account
        active_account = get_user_active_account(user)
        if not active_account:
            return Response({
                'error': 'No active account found for user',
                'error_code': 'NO_ACTIVE_ACCOUNT'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create API token (may return None if AuthenticationToken model doesn't exist)
        api_token = create_api_token(user, active_account, expires_hours=24)
        
        # Get account roles and permissions
        roles_data = []
        user_permissions = []
        
        if AccountRole:
            account_roles = AccountRole.objects.filter(account=active_account, is_active=True)
            for account_role in account_roles:
                role = account_role.role
                if hasattr(role, 'role_permissions'):
                    role_permissions = role.role_permissions.values_list('permission__code', flat=True)
                    user_permissions.extend(role_permissions)
                    roles_data.append({
                        'id': str(role.id),
                        'name': role.name,
                        'description': role.description,
                        'permissions': list(role_permissions)
                    })
        
        # If token system is not available, use Django session authentication instead
        if api_token is None:
            from django.contrib.auth import login
            login(request, user)
            # Set active account
            user.active_account = active_account
            user.save()
            
            # Return response with session-based authentication indicator
            api_token_value = None
            token_expires_at = None
        else:
            api_token_value = api_token.token
            token_expires_at = api_token.expires_at.isoformat()
        
        # Prepare response data
        response_data = {
            'success': True,
            'message': 'Login successful',
            'api_token': api_token_value,
            'token_expires_at': token_expires_at,
            'uses_session': api_token is None,  # Indicate if using session instead of token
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
                'id': str(active_account.id),
                'university': {
                    'id': str(active_account.university.id),
                    'name': active_account.university.name,
                    'code': active_account.university.code
                },
                'account_type': active_account.account_type,
                'status': active_account.status,
                'student_id': active_account.student_id,
                'employee_id': active_account.employee_id,
                'department': active_account.department,
                'program': active_account.program,
                'created_at': active_account.created_at.isoformat()
            },
            'roles': roles_data,
            'permissions': list(set(user_permissions))
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except User.DoesNotExist:
        return Response({
            'error': 'User not found',
            'error_code': 'USER_NOT_FOUND'
        }, status=status.HTTP_401_UNAUTHORIZED)
    except Exception as e:
        return Response({
            'error': f'Login failed: {str(e)}',
            'error_code': 'LOGIN_FAILED'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@authentication_classes([APITokenAuthentication])
@permission_classes([SessionlessPermission])
def sessionless_current_user(request):
    """
    Get current user information using API token authentication.
    """
    user = request.user
    
    # Get active account
    active_account = get_user_active_account(user)
    
    if active_account:
        # Get account roles and permissions
        roles_data = []
        user_permissions = []
        
        if AccountRole:
            account_roles = AccountRole.objects.filter(account=active_account, is_active=True)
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
        
        active_account_data = {
            'id': str(active_account.id),
            'university': {
                'id': str(active_account.university.id),
                'name': active_account.university.name,
                'code': active_account.university.code
            },
            'account_type': active_account.account_type,
            'status': active_account.status,
            'student_id': active_account.student_id,
            'employee_id': active_account.employee_id,
            'department': active_account.department,
            'program': active_account.program,
            'created_at': active_account.created_at.isoformat()
        }
    else:
        active_account_data = None
        roles_data = []
        user_permissions = ['*'] if user.is_superuser else []
    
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
        'active_account': active_account_data,
        'roles': roles_data,
        'permissions': list(set(user_permissions))
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@authentication_classes([APITokenAuthentication])
@permission_classes([SessionlessPermission])
def sessionless_user_accounts(request):
    """
    Get all accounts for the current user using API token authentication.
    """
    user = request.user
    
    # Get all accounts for the user
    accounts = Account.objects.filter(user=user, status='active')
    accounts_data = []
    
    for account in accounts:
        # Get account roles
        roles_data = []
        if AccountRole:
            account_roles = AccountRole.objects.filter(account=account, is_active=True)
            for account_role in account_roles:
                role = account_role.role
                roles_data.append({
                    'id': str(role.id),
                    'name': role.name,
                    'description': role.description
                })
        
        accounts_data.append({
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
            'roles': roles_data
        })
    
    return Response({
        'accounts': accounts_data
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@authentication_classes([APITokenAuthentication])
@permission_classes([SessionlessPermission])
def sessionless_switch_account(request):
    """
    Switch active account for the current user using API token authentication.
    """
    user = request.user
    account_id = request.data.get('account_id')
    
    if not account_id:
        return Response({
            'error': 'account_id is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Get the account and verify it belongs to the user
        account = Account.objects.get(id=account_id, user=user, status='active')
        
        # Set this as the active account
        user.active_account = account
        user.save()
        
        # Get roles for this account
        roles_data = []
        if AccountRole:
            account_roles = AccountRole.objects.filter(account=account, is_active=True)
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
        }, status=status.HTTP_200_OK)
        
    except Account.DoesNotExist:
        return Response({
            'error': 'Account not found or does not belong to you'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'error': f'Failed to switch account: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@authentication_classes([APITokenAuthentication])
@permission_classes([SessionlessPermission])
def refresh_token(request):
    """
    Refresh the current API token to extend its expiration.
    """
    # Get the token from the request
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if auth_header.startswith('Bearer '):
        token = auth_header.split(' ')[1]
    else:
        token = request.META.get('HTTP_X_API_TOKEN')
    
    if not token:
        return Response({
            'error': 'No API token provided'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    from .sessionless_auth import refresh_api_token
    
    refreshed_token = refresh_api_token(token)
    if refreshed_token:
        return Response({
            'message': 'Token refreshed successfully',
            'token_expires_at': refreshed_token.expires_at.isoformat()
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'error': 'Invalid or expired token'
        }, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@authentication_classes([APITokenAuthentication])
@permission_classes([SessionlessPermission])
def logout_token(request):
    """
    Logout by revoking the current API token.
    """
    # Get the token from the request
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    if auth_header.startswith('Bearer '):
        token = auth_header.split(' ')[1]
    else:
        token = request.META.get('HTTP_X_API_TOKEN')
    
    if not token:
        return Response({
            'error': 'No API token provided'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    from .sessionless_auth import revoke_api_token
    
    if revoke_api_token(token):
        return Response({
            'message': 'Logged out successfully'
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'error': 'Token not found'
        }, status=status.HTTP_404_NOT_FOUND)
