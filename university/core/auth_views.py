"""
Enhanced authentication views for multiple login methods and account merging.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import login, logout
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from .models import User, Account, University, AccountMergeRequest
from .auth_utils import (
    authenticate_user, initiate_student_id_login, initiate_account_merge,
    verify_merge_token, complete_account_merge, log_login_attempt
)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_api(request):
    """Enhanced login API supporting multiple authentication methods."""
    identifier = request.data.get('identifier', '').strip()
    password = request.data.get('password')
    token = request.data.get('token')
    university_id = request.data.get('university_id')
    preferred_method = request.data.get('preferred_method', 'email')
    
    # Get client info for logging
    ip_address = request.META.get('REMOTE_ADDR', '')
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    if not identifier:
        return Response({'error': 'Identifier is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Try to authenticate
    user, error = authenticate_user(identifier, password, token, university_id)
    
    if user:
        # Successful login
        login(request, user)
        
        # Set active account if university_id provided
        if university_id:
            try:
                account = Account.objects.get(
                    user=user,
                    university_id=university_id,
                    status='active'
                )
                request.user.active_account = account
            except Account.DoesNotExist:
                pass
        
        # Log successful attempt
        log_login_attempt(identifier, university_id, ip_address, user_agent, True)
        
        return Response({
            'message': 'Login successful',
            'user': {
                'id': str(user.id),
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'full_name': user.get_full_name(),
            },
            'active_account': {
                'id': str(request.user.active_account.id),
                'university': request.user.active_account.university.name,
                'account_type': request.user.active_account.account_type,
            } if hasattr(request.user, 'active_account') and request.user.active_account else None
        })
    else:
        # Failed login
        log_login_attempt(identifier, university_id, ip_address, user_agent, False, error)
        return Response({'error': error or 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([AllowAny])
def initiate_student_id_login_api(request):
    """Initiate student ID login by sending token."""
    student_id = request.data.get('student_id', '').strip()
    university_id = request.data.get('university_id')
    preferred_method = request.data.get('preferred_method', 'email')
    
    if not student_id or not university_id:
        return Response({
            'error': 'Student ID and University ID are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    success, message, token = initiate_student_id_login(student_id, university_id, preferred_method)
    
    if success:
        return Response({
            'message': message,
            'token_id': str(token.id) if token else None
        })
    else:
        return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_account_merge_api(request):
    """Initiate account merge process."""
    primary_account_id = request.data.get('primary_account_id')
    secondary_account_id = request.data.get('secondary_account_id')
    
    if not primary_account_id or not secondary_account_id:
        return Response({
            'error': 'Both account IDs are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    success, message, merge_request = initiate_account_merge(
        primary_account_id, secondary_account_id, request.user
    )
    
    if success:
        return Response({
            'message': message,
            'merge_request_id': str(merge_request.id)
        })
    else:
        return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_merge_token_api(request):
    """Verify account merge token."""
    token = request.data.get('token', '').strip()
    account_id = request.data.get('account_id')
    
    if not token or not account_id:
        return Response({
            'error': 'Token and account ID are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    success, message = verify_merge_token(token, account_id)
    
    if success:
        return Response({'message': message})
    else:
        return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_account_merge_api(request):
    """Complete account merge process."""
    merge_request_id = request.data.get('merge_request_id')
    
    if not merge_request_id:
        return Response({
            'error': 'Merge request ID is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    success, message = complete_account_merge(merge_request_id)
    
    if success:
        return Response({'message': message})
    else:
        return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_accounts_api(request):
    """Get all accounts for the current user."""
    accounts = Account.objects.filter(user=request.user, status='active')
    
    accounts_data = []
    for account in accounts:
        accounts_data.append({
            'id': str(account.id),
            'university': {
                'id': str(account.university.id),
                'name': account.university.name,
                'code': account.university.code,
            },
            'account_type': account.account_type,
            'status': account.status,
            'student_id': account.student_id,
            'employee_id': account.employee_id,
            'department': account.department,
            'program': account.program,
            'display_id': account.get_display_id(),
        })
    
    return Response({'accounts': accounts_data})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_merge_requests_api(request):
    """Get account merge requests for the current user."""
    merge_requests = AccountMergeRequest.objects.filter(
        requested_by=request.user
    ).order_by('-created_at')
    
    requests_data = []
    for mr in merge_requests:
        requests_data.append({
            'id': str(mr.id),
            'primary_account': {
                'id': str(mr.primary_account.id),
                'university': mr.primary_account.university.name,
                'account_type': mr.primary_account.account_type,
                'display_id': mr.primary_account.get_display_id(),
            },
            'secondary_account': {
                'id': str(mr.secondary_account.id),
                'university': mr.secondary_account.university.name,
                'account_type': mr.secondary_account.account_type,
                'display_id': mr.secondary_account.get_display_id(),
            },
            'status': mr.status,
            'primary_token_verified': mr.primary_token_verified,
            'secondary_token_verified': mr.secondary_token_verified,
            'created_at': mr.created_at,
            'completed_at': mr.completed_at,
            'is_ready_to_merge': mr.is_ready_to_merge(),
        })
    
    return Response({'merge_requests': requests_data})


# Web Views for Authentication
def enhanced_login_view(request):
    """Enhanced login view with multiple authentication methods."""
    if request.user.is_authenticated:
        return redirect('dashboard_view')
    
    if request.method == 'POST':
        identifier = request.POST.get('identifier', '').strip()
        password = request.POST.get('password')
        token = request.POST.get('token')
        university_id = request.POST.get('university_id')
        login_method = request.POST.get('login_method', 'email_password')
        
        if login_method == 'student_id':
            # Student ID login - send token
            success, message, auth_token = initiate_student_id_login(
                identifier, university_id, 'email'
            )
            if success:
                messages.success(request, message)
                return render(request, 'core/student_id_login.html', {
                    'student_id': identifier,
                    'university_id': university_id,
                    'token_id': str(auth_token.id) if auth_token else None,
                })
            else:
                messages.error(request, message)
        else:
            # Regular login
            user, error = authenticate_user(identifier, password, token, university_id)
            
            if user:
                login(request, user)
                
                # Set active account if university_id provided
                if university_id:
                    try:
                        account = Account.objects.get(
                            user=user,
                            university_id=university_id,
                            status='active'
                        )
                        request.user.active_account = account
                    except Account.DoesNotExist:
                        pass
                
                messages.success(request, 'Login successful!')
                return redirect('dashboard_view')
            else:
                messages.error(request, error or 'Invalid credentials')
    
    universities = University.objects.filter(is_active=True)
    context = {
        'universities': universities,
        'page_title': 'Login',
    }
    return render(request, 'core/enhanced_login.html', context)


def student_id_login_view(request):
    """Student ID login with token verification."""
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        token = request.POST.get('token')
        university_id = request.POST.get('university_id')
        
        user, error = authenticate_user(student_id, None, token, university_id)
        
        if user:
            login(request, user)
            
            # Set active account
            try:
                account = Account.objects.get(
                    user=user,
                    university_id=university_id,
                    status='active'
                )
                request.user.active_account = account
            except Account.DoesNotExist:
                pass
            
            messages.success(request, 'Login successful!')
            return redirect('dashboard_view')
        else:
            messages.error(request, error or 'Invalid token')
    
    return render(request, 'core/student_id_login.html')


def account_merge_view(request):
    """Account merge management view."""
    if not request.user.is_authenticated:
        return redirect('login_view')
    
    # Get user's accounts
    accounts = Account.objects.filter(user=request.user, status='active')
    
    # Get merge requests
    merge_requests = AccountMergeRequest.objects.filter(
        requested_by=request.user
    ).order_by('-created_at')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'initiate_merge':
            primary_account_id = request.POST.get('primary_account_id')
            secondary_account_id = request.POST.get('secondary_account_id')
            
            success, message, merge_request = initiate_account_merge(
                primary_account_id, secondary_account_id, request.user
            )
            
            if success:
                messages.success(request, message)
            else:
                messages.error(request, message)
        
        elif action == 'verify_token':
            token = request.POST.get('token')
            account_id = request.POST.get('account_id')
            
            success, message = verify_merge_token(token, account_id)
            
            if success:
                messages.success(request, message)
            else:
                messages.error(request, message)
        
        elif action == 'complete_merge':
            merge_request_id = request.POST.get('merge_request_id')
            
            success, message = complete_account_merge(merge_request_id)
            
            if success:
                messages.success(request, message)
            else:
                messages.error(request, message)
        
        return redirect('account_merge_view')
    
    context = {
        'accounts': accounts,
        'merge_requests': merge_requests,
        'page_title': 'Account Management',
    }
    return render(request, 'core/account_merge.html', context)
