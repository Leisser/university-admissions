"""
Serializers for the core models.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import University, Account
# Conditional imports for models that may not exist
try:
    from .models import Role, Permission, AccountRole, AccountPermission, UserSession, RolePermission, AuthenticationToken, LoginAttempt, AccountMergeRequest
except ImportError:
    Role = None
    Permission = None
    AccountRole = None
    AccountPermission = None
    UserSession = None
    RolePermission = None
    AuthenticationToken = None
    LoginAttempt = None
    AccountMergeRequest = None

User = get_user_model()


class UniversitySerializer(serializers.ModelSerializer):
    class Meta:
        model = University
        fields = [
            'id', 'name', 'short_name', 'code', 'description', 'email', 'phone', 
            'website', 'address_line_1', 'address_line_2', 'city', 'state_province',
            'postal_code', 'country', 'logo', 'established_year', 'is_active', 
            'created_at', 'updated_at', 'uni_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'uni_id']


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'middle_name', 'last_name', 'full_name',
            'phone_number', 'date_of_birth', 'gender', 'nationality', 'national_id',
            'profile_photo', 'is_active', 'date_joined', 'last_login'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login']


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile information."""
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'middle_name', 'last_name', 'full_name',
            'phone_number', 'date_of_birth', 'gender', 'nationality', 'national_id',
            'profile_photo'
        ]
        read_only_fields = ['id']
    
    def validate_email(self, value):
        """Ensure email is unique if changed."""
        if self.instance and self.instance.email != value:
            if User.objects.filter(email=value).exists():
                raise serializers.ValidationError("A user with this email already exists.")
        return value
    
    def update(self, instance, validated_data):
        """Update user profile with validated data."""
        # Handle profile photo upload
        if 'profile_photo' in validated_data:
            # Delete old profile photo if it exists
            if instance.profile_photo:
                instance.profile_photo.delete(save=False)
        
        # Update the instance
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            'email', 'first_name', 'middle_name', 'last_name', 'phone_number',
            'date_of_birth', 'gender', 'nationality', 'national_id', 'password', 'password_confirm'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user


# Only define PermissionSerializer if Permission model exists
if Permission is not None:
    class PermissionSerializer(serializers.ModelSerializer):
        class Meta:
            model = Permission
            fields = ['id', 'code', 'name', 'description', 'module']
else:
    PermissionSerializer = None


# Only define RoleSerializer if Role model exists
if Role is not None and RolePermission is not None and Permission is not None:
    class RoleSerializer(serializers.ModelSerializer):
        permission_ids = serializers.ListField(
            child=serializers.UUIDField(),
            write_only=True,
            required=False
        )

        class Meta:
            model = Role
            fields = [
                'id', 'name', 'description', 'university', 'is_system_role',
                'permission_ids', 'created_at'
            ]
            read_only_fields = ['id', 'created_at']

        def create(self, validated_data):
            permission_ids = validated_data.pop('permission_ids', [])
            role = Role.objects.create(**validated_data)
            
            if permission_ids:
                permissions = Permission.objects.filter(id__in=permission_ids)
                for permission in permissions:
                    RolePermission.objects.create(role=role, permission=permission)
            
            return role

        def update(self, instance, validated_data):
            permission_ids = validated_data.pop('permission_ids', None)
            
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()
            
            if permission_ids is not None:
                # Clear existing permissions
                instance.role_permissions.all().delete()
                # Add new permissions
                permissions = Permission.objects.filter(id__in=permission_ids)
                for permission in permissions:
                    RolePermission.objects.create(role=instance, permission=permission)
            
            return instance
else:
    RoleSerializer = None


class AccountSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.UUIDField(write_only=True)
    university = UniversitySerializer(read_only=True)
    university_id = serializers.UUIDField(write_only=True)
    display_id = serializers.CharField(source='get_display_id', read_only=True)
    class Meta:
        model = Account
        fields = [
            'id', 'user', 'user_id', 'university', 'university_id', 'account_type',
            'status', 'student_id', 'employee_id', 'department', 'program',
            'year_of_admission', 'expected_graduation', 'display_id',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


# Only define AccountRoleSerializer if AccountRole model exists
if AccountRole is not None and RoleSerializer is not None:
    class AccountRoleSerializer(serializers.ModelSerializer):
        role = RoleSerializer(read_only=True)
        role_id = serializers.UUIDField(write_only=True)
        assigned_by = UserSerializer(read_only=True)

        class Meta:
            model = AccountRole
            fields = [
                'id', 'role', 'role_id', 'assigned_by', 'assigned_at',
                'expires_at', 'is_active'
            ]
            read_only_fields = ['id', 'assigned_at']
else:
    AccountRoleSerializer = None


# Only define RolePermissionSerializer if RolePermission model exists
if RolePermission is not None:
    class RolePermissionSerializer(serializers.ModelSerializer):
        """Serializer for role permissions."""
        class Meta:
            model = RolePermission
            fields = ['id', 'role', 'permission']
            read_only_fields = ['id']
else:
    RolePermissionSerializer = None


# Only define AccountPermissionSerializer if AccountPermission model exists
if AccountPermission is not None and Permission is not None:
    class AccountPermissionSerializer(serializers.ModelSerializer):
        """Serializer for direct account permissions."""
        permission_name = serializers.CharField(source='permission.name', read_only=True)
        permission_code = serializers.CharField(source='permission.code', read_only=True)
        permission_module = serializers.CharField(source='permission.module', read_only=True)
        assigned_by_name = serializers.CharField(source='assigned_by.get_full_name', read_only=True)
        assigned_by_email = serializers.CharField(source='assigned_by.email', read_only=True)
        account_email = serializers.CharField(source='account.user.email', read_only=True)
        is_expired = serializers.SerializerMethodField()
        
        class Meta:
            model = AccountPermission
            fields = [
                'id', 'account', 'permission', 'assigned_by', 'assigned_at', 
                'expires_at', 'is_active', 'reason', 'permission_name', 
                'permission_code', 'permission_module', 'assigned_by_name', 
                'assigned_by_email', 'account_email', 'is_expired'
            ]
            read_only_fields = ['id', 'assigned_at']
        
        def get_is_expired(self, obj):
            return obj.is_expired()
else:
    AccountPermissionSerializer = None


# Only define UserSessionSerializer if UserSession model exists
if UserSession is not None:
    class UserSessionSerializer(serializers.ModelSerializer):
        class Meta:
            model = UserSession
            fields = [
                'id', 'account', 'session_key', 'ip_address', 'user_agent',
                'created_at', 'last_activity', 'is_active'
            ]
            read_only_fields = ['id', 'created_at', 'last_activity']
else:
    UserSessionSerializer = None


# Only define AuthenticationTokenSerializer if AuthenticationToken model exists
if AuthenticationToken is not None:
    class AuthenticationTokenSerializer(serializers.ModelSerializer):
        """Serializer for authentication tokens."""
        class Meta:
            model = AuthenticationToken
            fields = ['id', 'user', 'token', 'token_type', 'is_used', 'expires_at', 'created_at']
            read_only_fields = ['id', 'token', 'created_at']
else:
    AuthenticationTokenSerializer = None


# Only define LoginAttemptSerializer if LoginAttempt model exists
if LoginAttempt is not None:
    class LoginAttemptSerializer(serializers.ModelSerializer):
        """Serializer for login attempts."""
        class Meta:
            model = LoginAttempt
            fields = ['id', 'email', 'phone_number', 'student_id', 'university', 'ip_address', 'user_agent', 'success', 'failure_reason', 'created_at']
            read_only_fields = ['id', 'created_at']
else:
    LoginAttemptSerializer = None


# Only define AccountMergeRequestSerializer if AccountMergeRequest model exists
if AccountMergeRequest is not None:
    class AccountMergeRequestSerializer(serializers.ModelSerializer):
        """Serializer for account merge requests."""
        class Meta:
            model = AccountMergeRequest
            fields = ['id', 'primary_account', 'secondary_account', 'status', 'primary_token_verified', 'secondary_token_verified', 'requested_by', 'created_at', 'completed_at', 'notes']
            read_only_fields = ['id', 'created_at', 'completed_at']
else:
    AccountMergeRequestSerializer = None


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()
    university_id = serializers.UUIDField(required=False)

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        university_id = attrs.get('university_id')

        if email and password:
            try:
                user = User.objects.get(email=email)
                if not user.check_password(password):
                    raise serializers.ValidationError('Invalid credentials')
                if not user.is_active:
                    raise serializers.ValidationError('User account is disabled')
                
                attrs['user'] = user
                
                # If university_id is provided, validate the user has an account there
                if university_id:
                    try:
                        account = Account.objects.get(
                            user=user,
                            university_id=university_id,
                            status='active'
                        )
                        attrs['account'] = account
                    except Account.DoesNotExist:
                        raise serializers.ValidationError('No active account found for this university')
                
            except User.DoesNotExist:
                raise serializers.ValidationError('Invalid credentials')
        else:
            raise serializers.ValidationError('Must include email and password')

        return attrs
