from rest_framework import serializers
from .models import Complaint

class ComplaintSerializer(serializers.ModelSerializer):
    complainer_name = serializers.ReadOnlyField(source='complainer.get_full_name')
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Complaint
        fields = [
            'id', 'complainer', 'complainer_name', 'university', 'category',
            'target_user', 'target_university', 'target_school', 'target_faculty',
            'title', 'description', 'status', 'status_display',
            'evidence', 'created_at', 'updated_at'
        ]
        read_only_fields = ['complainer', 'status', 'created_at', 'updated_at']

    def validate(self, data):
        """
        Check that the correct target field is provided based on the category.
        """
        category = data.get('category')
        
        if category == 'user' and not data.get('target_user'):
            raise serializers.ValidationError({"target_user": "This field is required when category is 'User'."})
        if category == 'university' and not data.get('target_university'):
            raise serializers.ValidationError({"target_university": "This field is required when category is 'University'."})
        if category == 'branch' and not data.get('target_school'):
            raise serializers.ValidationError({"target_school": "This field is required when category is 'Branch'."})
        if category == 'faculty' and not data.get('target_faculty'):
            raise serializers.ValidationError({"target_faculty": "This field is required when category is 'Faculty Member'."})
            
        return data

    def create(self, validated_data):
        # Automatically set the complainer to the current user
        user = self.context['request'].user
        validated_data['complainer'] = user
        
        # Try to determine university from input or user context
        if 'university' not in validated_data:
            # Logic to find university from user's account or profile
            # This is a placeholder; in a real scenario, we'd look up the user's active account
            # For now, we'll assume it's passed in the request data (which is handled by the view/serializer validation if not read-only)
            # But since we made it read-only in fields (implied by not adding it to read_only_fields explicitly above, wait I did NOT add it to read_only_fields)
            # Actually, I kept it writable in the fields list but didn't add it to read_only_fields.
            # However, if we want to auto-assign, we should probably check if it's there.
            pass
            
        return super().create(validated_data)
