"""
Account management views.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.shortcuts import render, redirect
from django.contrib import messages
from core.models import Account, User
from core.serializers import AccountSerializer


class AccountViewSet(viewsets.ModelViewSet):
    """ViewSet for managing accounts."""
    queryset = Account.objects.all()
    serializer_class = AccountSerializer
    
    def get_queryset(self):
        # Users can only see their own accounts
        if self.request.user.is_authenticated:
            return Account.objects.filter(user=self.request.user)
        return Account.objects.none()
    
    @action(detail=True, methods=['post'])
    def switch_to(self, request, pk=None):
        """Switch to a specific account."""
        account = self.get_object()
        if account.user != request.user:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Set active account in session
        request.session['active_account_id'] = str(account.id)
        return Response({'message': f'Switched to account {account.id}'})


from django.views import View

class AccountSwitchView(View):
    """View for switching between accounts."""
    
    @method_decorator(login_required)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def get(self, request):
        """Display account switching page."""
        user_accounts = Account.objects.filter(user=request.user)
        return render(request, 'accounts/switch_account.html', {
            'accounts': user_accounts
        })
    
    def post(self, request):
        """Handle account switching."""
        account_id = request.POST.get('account_id')
        try:
            account = Account.objects.get(id=account_id, user=request.user)
            request.session['active_account_id'] = str(account.id)
            messages.success(request, f'Switched to account for {account.university.name}')
        except Account.DoesNotExist:
            messages.error(request, 'Invalid account selected')
        
        return redirect('accounts:switch_account')
