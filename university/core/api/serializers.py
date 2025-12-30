"""
API Serializers for Core models
"""
from rest_framework import serializers
from core.models import Staff, University, User


class StaffSerializer(serializers.ModelSerializer):
    """Staff serializer"""
    full_name = serializers.SerializerMethodField()
    email = serializers.EmailField(source='user.email', read_only=True)
    supervisor_name = serializers.SerializerMethodField()
    user_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    # Allow creating staff with email and names instead of user
    email_input = serializers.EmailField(write_only=True, required=False)
    first_name_input = serializers.CharField(write_only=True, required=False)
    last_name_input = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Staff
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'updated_at', 'user']
        extra_kwargs = {
            'user': {'required': False}
        }

    def get_full_name(self, obj):
        if hasattr(obj, 'user') and obj.user:
            return f"{obj.user.first_name} {obj.user.last_name}"
        return f"{obj.first_name} {obj.last_name}"

    def get_supervisor_name(self, obj):
        if obj.supervisor:
            return obj.supervisor.get_full_name()
        return None

    def validate(self, data):
        """Validate dates"""
        if data.get('hire_date'):
            from django.utils import timezone
            if data['hire_date'] > timezone.now().date():
                raise serializers.ValidationError({
                    'hire_date': 'Hire date cannot be in the future.'
                })
        
        if data.get('termination_date') and data.get('hire_date'):
            if data['termination_date'] < data['hire_date']:
                raise serializers.ValidationError({
                    'termination_date': 'Termination date must be after hire date.'
                })
        return data

    def create(self, validated_data):
        """Create staff member, creating user if needed"""
        from django.contrib.auth import get_user_model
        
        User = get_user_model()
        
        # Extract user-related data
        user_id = validated_data.pop('user_id', None)
        email_input = validated_data.pop('email_input', None)
        first_name_input = validated_data.pop('first_name_input', None)
        last_name_input = validated_data.pop('last_name_input', None)
        
        # Get or create user
        user = None
        if user_id:
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                raise serializers.ValidationError({'user_id': 'User with this ID does not exist.'})
        elif email_input:
            # Try to get existing user by email
            try:
                user = User.objects.get(email=email_input)
            except User.DoesNotExist:
                # Create new user
                if not first_name_input or not last_name_input:
                    raise serializers.ValidationError({
                        'first_name_input': 'First name is required when creating a new user.',
                        'last_name_input': 'Last name is required when creating a new user.'
                    })
                
                user = User.objects.create_user(
                    email=email_input,
                    first_name=first_name_input,
                    last_name=last_name_input,
                    password='TempPassword123!'  # Default password, should be changed
                )
        
        if not user:
            # If no user provided and no email, use the user from validated_data if present
            user = validated_data.get('user')
        
        if not user:
            raise serializers.ValidationError({
                'user': 'A user account must be provided. Use user_id or email_input.'
            })
        
        # Set user in validated_data
        validated_data['user'] = user
        
        # Generate staff_id if not provided
        if not validated_data.get('staff_id'):
            import random
            existing_ids = set(Staff.objects.values_list('staff_id', flat=True))
            while True:
                staff_id = f"STAFF{random.randint(1000, 9999)}"
                if staff_id not in existing_ids:
                    validated_data['staff_id'] = staff_id
                    break
        
        # Use email from user if email not provided
        if not validated_data.get('email'):
            validated_data['email'] = user.email
        
        # Use names from user if not provided
        if not validated_data.get('first_name'):
            validated_data['first_name'] = user.first_name
        if not validated_data.get('last_name'):
            validated_data['last_name'] = user.last_name
        
        return super().create(validated_data)


