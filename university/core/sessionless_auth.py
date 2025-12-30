"""
Session-less authentication system for the university management system.
This allows API endpoints to work without requiring active Django sessions.
"""

import uuid
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import BasePermission
from .models import User, Account
# AuthenticationToken may not exist - import conditionally
try:
    from .models import AuthenticationToken
except ImportError:
    AuthenticationToken = None

User = get_user_model()


class APITokenAuthentication(BaseAuthentication):
    """
    Custom authentication class that uses API tokens instead of sessions.
    This allows authentication without requiring active Django sessions.
    """
    
    def authenticate(self, request):
        """
        Authenticate using API token from Authorization header or X-API-Token header.
        """
        # Get token from Authorization header (Bearer token)
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
        else:
            # Fallback to X-API-Token header
            token = request.META.get('HTTP_X_API_TOKEN')
        
        if not token:
            return None
        
        if AuthenticationToken is None:
            return None
            
        try:
            # Find the authentication token
            auth_token = AuthenticationToken.objects.get(
                token=token,
                is_used=False,
                expires_at__gt=timezone.now()
            )
            
            # Check if token is valid
            if not auth_token.is_valid():
                return None
            
            # Get the user
            user = auth_token.user
            if not user or not user.is_active:
                return None
            
            # Return user and token
            return (user, auth_token)
            
        except AuthenticationToken.DoesNotExist:
            return None
        except Exception:
            return None
    
    def authenticate_header(self, request):
        return 'Bearer'


class SessionlessPermission(BasePermission):
    """
    Permission class that works with both session-based and token-based authentication.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated (either via session or token)
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Check if user is active
        if not request.user.is_active:
            return False
        
        return True


def create_api_token(user, account=None, expires_hours=24):
    """
    Create a long-lived API token for session-less authentication.
    
    Args:
        user: The user to create the token for
        account: Optional account to associate with the token
        expires_hours: Token expiration time in hours (default: 24)
    
    Returns:
        AuthenticationToken: The created token, or None if model doesn't exist
    """
    if AuthenticationToken is None:
        return None
        
    # Generate a longer, more secure token for API use
    token = str(uuid.uuid4()).replace('-', '')[:32]  # 32-character token
    
    expires_at = timezone.now() + timedelta(hours=expires_hours)
    
    # Create the token
    auth_token = AuthenticationToken.objects.create(
        token=token,
        token_type='api_access',  # New token type for API access
        user=user,
        account=account,
        expires_at=expires_at
    )
    
    return auth_token


def get_user_from_token(token):
    """
    Get user from API token.
    
    Args:
        token: The API token
    
    Returns:
        User: The authenticated user, or None if token is invalid
    """
    if AuthenticationToken is None:
        return None
        
    try:
        auth_token = AuthenticationToken.objects.get(
            token=token,
            is_used=False,
            expires_at__gt=timezone.now()
        )
        
        if auth_token.is_valid() and auth_token.user and auth_token.user.is_active:
            return auth_token.user
        
        return None
        
    except AuthenticationToken.DoesNotExist:
        return None


def refresh_api_token(token):
    """
    Refresh an existing API token by extending its expiration.
    
    Args:
        token: The existing API token
    
    Returns:
        AuthenticationToken: The refreshed token, or None if token is invalid
    """
    if AuthenticationToken is None:
        return None
        
    try:
        auth_token = AuthenticationToken.objects.get(
            token=token,
            is_used=False,
            expires_at__gt=timezone.now()
        )
        
        if auth_token.is_valid():
            # Extend expiration by 24 hours
            auth_token.expires_at = timezone.now() + timedelta(hours=24)
            auth_token.save()
            return auth_token
        
        return None
        
    except AuthenticationToken.DoesNotExist:
        return None


def revoke_api_token(token):
    """
    Revoke an API token by marking it as used.
    
    Args:
        token: The API token to revoke
    
    Returns:
        bool: True if token was revoked, False if token was not found
    """
    if AuthenticationToken is None:
        return False
        
    try:
        auth_token = AuthenticationToken.objects.get(token=token)
        auth_token.is_used = True
        auth_token.used_at = timezone.now()
        auth_token.save()
        return True
        
    except AuthenticationToken.DoesNotExist:
        return False


def get_user_active_account(user):
    """
    Get the user's active account, with fallback to first available account.
    
    Args:
        user: The user
    
    Returns:
        Account: The active account, or None if no accounts available
    """
    # First, try to get the user's explicitly set active account
    if hasattr(user, 'active_account') and user.active_account:
        return user.active_account
    
    # Fallback: get the first active account for the user
    try:
        return Account.objects.filter(user=user, status='active').first()
    except Account.DoesNotExist:
        return None
