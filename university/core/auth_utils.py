"""
Authentication utilities for the University Management System.
Handles multiple authentication methods and token generation.
"""
import random
import string
from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from .models import User, Account, University
# These models may not exist - import conditionally
try:
    from .models import AuthenticationToken, LoginAttempt, AccountMergeRequest
except ImportError:
    AuthenticationToken = None
    LoginAttempt = None
    AccountMergeRequest = None


def generate_token(length=6):
    """Generate a random numeric token."""
    return ''.join(random.choices(string.digits, k=length))


def create_auth_token(token_type, user=None, account=None, email=None, phone_number=None, 
                     student_id=None, university=None, merge_request_id=None, expires_minutes=10):
    """Create an authentication token."""
    # Generate unique token
    while True:
        token = generate_token()
        if not AuthenticationToken.objects.filter(token=token, is_used=False).exists():
            break
    
    expires_at = timezone.now() + timedelta(minutes=expires_minutes)
    
    auth_token = AuthenticationToken.objects.create(
        token=token,
        token_type=token_type,
        user=user,
        account=account,
        email=email,
        phone_number=phone_number,
        student_id=student_id,
        university=university,
        merge_request_id=merge_request_id,
        expires_at=expires_at
    )
    
    return auth_token


def send_token_email(token, email, token_type):
    """Send authentication token via email."""
    subject = "Your Authentication Code"
    
    if token_type == 'email_verification':
        message = f"""
        Your email verification code is: {token}
        
        This code will expire in 10 minutes.
        
        If you didn't request this code, please ignore this email.
        """
    elif token_type == 'phone_verification':
        message = f"""
        Your phone verification code is: {token}
        
        This code will expire in 10 minutes.
        
        If you didn't request this code, please ignore this email.
        """
    elif token_type == 'student_id_login':
        message = f"""
        Your student ID login code is: {token}
        
        This code will expire in 10 minutes.
        
        If you didn't request this code, please ignore this email.
        """
    elif token_type == 'account_merge_verification':
        message = f"""
        Your account merge verification code is: {token}
        
        This code will expire in 10 minutes.
        
        If you didn't request this code, please ignore this email.
        """
    else:
        message = f"""
        Your authentication code is: {token}
        
        This code will expire in 10 minutes.
        
        If you didn't request this code, please ignore this email.
        """
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False


def send_token_sms(token, phone_number, token_type):
    """Send authentication token via SMS."""
    # This would integrate with an SMS service like Twilio
    # For now, we'll just print it (in production, use actual SMS service)
    message = f"Your {token_type.replace('_', ' ')} code is: {token}. Expires in 10 minutes."
    print(f"SMS to {phone_number}: {message}")
    return True


def authenticate_user(identifier, password=None, token=None, university_id=None):
    """
    Authenticate user using multiple methods:
    1. Email + Password
    2. Phone + Password  
    3. Student ID + Token (sent to email/phone)
    """
    university = None
    if university_id:
        try:
            university = University.objects.get(id=university_id)
        except University.DoesNotExist:
            return None, "University not found"
    
    # Method 1: Email + Password
    if '@' in identifier and password:
        try:
            user = User.objects.get(email=identifier)
            if user.check_password(password) and user.is_active:
                return user, None
        except User.DoesNotExist:
            pass
    
    # Method 2: Phone + Password
    elif identifier.isdigit() and len(identifier) >= 10 and password:
        try:
            user = User.objects.get(phone_number=identifier)
            if user.check_password(password) and user.is_active:
                return user, None
        except User.DoesNotExist:
            pass
    
    # Method 3: Student ID + Token
    elif token and university:
        try:
            # Find account with student ID
            account = Account.objects.get(
                student_id=identifier,
                university=university,
                status='active'
            )
            
            # Verify token
            auth_token = AuthenticationToken.objects.filter(
                token=token,
                student_id=identifier,
                university=university,
                token_type='student_id_login',
                is_used=False
            ).first()
            
            if auth_token and auth_token.is_valid():
                auth_token.is_used = True
                auth_token.used_at = timezone.now()
                auth_token.save()
                return account.user, None
        except Account.DoesNotExist:
            pass
    
    return None, "Invalid credentials"


def initiate_student_id_login(student_id, university_id, preferred_method='email'):
    """
    Initiate student ID login by sending token to email or phone.
    """
    try:
        university = University.objects.get(id=university_id)
        account = Account.objects.get(
            student_id=student_id,
            university=university,
            status='active'
        )
        
        user = account.user
        token = create_auth_token(
            token_type='student_id_login',
            user=user,
            account=account,
            student_id=student_id,
            university=university
        )
        
        # Send token based on preferred method
        if preferred_method == 'email' and user.email:
            success = send_token_email(token.token, user.email, 'student_id_login')
            return True, f"Token sent to {user.email}", token
        elif preferred_method == 'phone' and user.phone_number:
            success = send_token_sms(token.token, user.phone_number, 'student_id_login')
            return True, f"Token sent to {user.phone_number}", token
        else:
            # Try alternative method
            if user.email and preferred_method == 'phone':
                success = send_token_email(token.token, user.email, 'student_id_login')
                return True, f"Token sent to {user.email} (phone not available)", token
            elif user.phone_number and preferred_method == 'email':
                success = send_token_sms(token.token, user.phone_number, 'student_id_login')
                return True, f"Token sent to {user.phone_number} (email not available)", token
        
        return False, "No contact method available", None
        
    except (University.DoesNotExist, Account.DoesNotExist):
        return False, "Student ID not found", None


def initiate_account_merge(primary_account_id, secondary_account_id, requested_by):
    """
    Initiate account merge process with dual verification.
    """
    try:
        primary_account = Account.objects.get(id=primary_account_id)
        secondary_account = Account.objects.get(id=secondary_account_id)
        
        # Check if both accounts belong to the same user
        if primary_account.user != secondary_account.user:
            return False, "Accounts must belong to the same user"
        
        # Check if merge request already exists
        existing_request = AccountMergeRequest.objects.filter(
            primary_account=primary_account,
            secondary_account=secondary_account,
            status__in=['pending', 'verified']
        ).first()
        
        if existing_request:
            return False, "Merge request already exists"
        
        # Create merge request
        merge_request = AccountMergeRequest.objects.create(
            primary_account=primary_account,
            secondary_account=secondary_account,
            requested_by=requested_by
        )
        
        # Create tokens for both accounts
        primary_token = create_auth_token(
            token_type='account_merge_verification',
            user=primary_account.user,
            account=primary_account,
            email=primary_account.user.email,
            merge_request_id=merge_request.id,
            expires_minutes=30
        )
        
        secondary_token = create_auth_token(
            token_type='account_merge_verification',
            user=secondary_account.user,
            account=secondary_account,
            email=secondary_account.user.email,
            merge_request_id=merge_request.id,
            expires_minutes=30
        )
        
        # Send tokens
        send_token_email(primary_token.token, primary_account.user.email, 'account_merge_verification')
        send_token_email(secondary_token.token, secondary_account.user.email, 'account_merge_verification')
        
        return True, "Verification tokens sent to both accounts", merge_request
        
    except Account.DoesNotExist:
        return False, "Account not found", None


def verify_merge_token(token, account_id):
    """
    Verify account merge token.
    """
    try:
        account = Account.objects.get(id=account_id)
        auth_token = AuthenticationToken.objects.filter(
            token=token,
            account=account,
            token_type='account_merge_verification',
            is_used=False
        ).first()
        
        if not auth_token or not auth_token.is_valid():
            return False, "Invalid or expired token"
        
        # Mark token as used
        auth_token.is_used = True
        auth_token.used_at = timezone.now()
        auth_token.save()
        
        # Update merge request
        merge_request = AccountMergeRequest.objects.get(id=auth_token.merge_request_id)
        
        if merge_request.primary_account == account:
            merge_request.primary_token_verified = True
        elif merge_request.secondary_account == account:
            merge_request.secondary_token_verified = True
        
        merge_request.save()
        
        # Check if both tokens are verified
        if merge_request.is_ready_to_merge():
            merge_request.status = 'verified'
            merge_request.save()
            return True, "Both accounts verified. Ready to merge."
        
        return True, "Token verified. Waiting for other account verification."
        
    except (Account.DoesNotExist, AccountMergeRequest.DoesNotExist):
        return False, "Invalid request"


def complete_account_merge(merge_request_id):
    """
    Complete the account merge process.
    """
    try:
        merge_request = AccountMergeRequest.objects.get(
            id=merge_request_id,
            status='verified'
        )
        
        if not merge_request.is_ready_to_merge():
            return False, "Not ready to merge"
        
        primary_account = merge_request.primary_account
        secondary_account = merge_request.secondary_account
        
        # Merge account data (keep primary account, transfer data from secondary)
        if secondary_account.student_id and not primary_account.student_id:
            primary_account.student_id = secondary_account.student_id
        
        if secondary_account.employee_id and not primary_account.employee_id:
            primary_account.employee_id = secondary_account.employee_id
        
        if secondary_account.department and not primary_account.department:
            primary_account.department = secondary_account.department
        
        if secondary_account.program and not primary_account.program:
            primary_account.program = secondary_account.program
        
        # Transfer roles from secondary to primary
        for account_role in secondary_account.account_roles.all():
            account_role.account = primary_account
            account_role.save()
        
        # Update primary account
        primary_account.save()
        
        # Mark secondary account as inactive
        secondary_account.status = 'inactive'
        secondary_account.save()
        
        # Complete merge request
        merge_request.status = 'completed'
        merge_request.completed_at = timezone.now()
        merge_request.save()
        
        return True, "Accounts merged successfully"
        
    except AccountMergeRequest.DoesNotExist:
        return False, "Merge request not found"


def log_login_attempt(identifier, university_id, ip_address, user_agent, success, failure_reason=None):
    """Log login attempt for security tracking."""
    university = None
    if university_id:
        try:
            university = University.objects.get(id=university_id)
        except University.DoesNotExist:
            pass
    
    # Determine identifier type
    email = None
    phone_number = None
    student_id = None
    
    if '@' in identifier:
        email = identifier
    elif identifier.isdigit() and len(identifier) >= 10:
        phone_number = identifier
    else:
        student_id = identifier
    
    LoginAttempt.objects.create(
        email=email,
        phone_number=phone_number,
        student_id=student_id,
        university=university,
        ip_address=ip_address,
        user_agent=user_agent,
        success=success,
        failure_reason=failure_reason
    )
