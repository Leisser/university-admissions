"""
Missing serializers for core models.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    RolePermission, AccountRole, UserSession, AuthenticationToken,
    LoginAttempt, AccountMergeRequest
)

User = get_user_model()


class RolePermissionSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    permission_name = serializers.CharField(source='permission.name', read_only=True)
    permission_codename = serializers.CharField(source='permission.codename', read_only=True)

    class Meta:
        model = RolePermission
        fields = [
            'id', 'role', 'role_name', 'permission', 'permission_name',
            'permission_codename', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class AccountRoleSerializer(serializers.ModelSerializer):
    account_user_name = serializers.CharField(source='account.user.get_full_name', read_only=True)
    account_user_email = serializers.EmailField(source='account.user.email', read_only=True)
    role_name = serializers.CharField(source='role.name', read_only=True)
    assigned_by_name = serializers.CharField(source='assigned_by.get_full_name', read_only=True)

    class Meta:
        model = AccountRole
        fields = [
            'id', 'account', 'account_user_name', 'account_user_email',
            'role', 'role_name', 'assigned_by', 'assigned_by_name',
            'assigned_at', 'expires_at', 'is_active', 'notes'
        ]
        read_only_fields = ['id', 'assigned_at']


class UserSessionSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    account_type = serializers.CharField(source='account.account_type', read_only=True)
    university_name = serializers.CharField(source='account.university.name', read_only=True)

    class Meta:
        model = UserSession
        fields = [
            'id', 'user', 'user_name', 'user_email', 'account', 'account_type',
            'university_name', 'session_key', 'ip_address', 'user_agent',
            'created_at', 'last_activity', 'expires_at', 'is_active'
        ]
        read_only_fields = ['id', 'created_at', 'last_activity']


class AuthenticationTokenSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = AuthenticationToken
        fields = [
            'id', 'user', 'user_name', 'user_email', 'token', 'token_type',
            'created_at', 'expires_at', 'last_used', 'is_active'
        ]
        read_only_fields = ['id', 'created_at', 'last_used']


class LoginAttemptSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = LoginAttempt
        fields = [
            'id', 'user', 'user_name', 'user_email', 'ip_address',
            'user_agent', 'success', 'failure_reason', 'attempted_at'
        ]
        read_only_fields = ['id', 'attempted_at']


class AccountMergeRequestSerializer(serializers.ModelSerializer):
    requested_by_name = serializers.CharField(source='requested_by.get_full_name', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    source_account_user = serializers.CharField(source='source_account.user.get_full_name', read_only=True)
    target_account_user = serializers.CharField(source='target_account.user.get_full_name', read_only=True)
    source_account_type = serializers.CharField(source='source_account.account_type', read_only=True)
    target_account_type = serializers.CharField(source='target_account.account_type', read_only=True)

    class Meta:
        model = AccountMergeRequest
        fields = [
            'id', 'requested_by', 'requested_by_name', 'source_account',
            'source_account_user', 'source_account_type', 'target_account',
            'target_account_user', 'target_account_type', 'reason',
            'status', 'processed_by', 'processed_by_name', 'processed_at',
            'rejection_reason', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'processed_at']
