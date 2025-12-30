"""
Views for serving the Vue.js frontend.
"""
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
import json


def dashboard_view(request):
    """Serve the Dashboard Vue.js project."""
    from django.http import HttpResponseRedirect
    return HttpResponseRedirect('https://admissions-admin.cloudandpillar.tech/')


def student_portal_view(request):
    """Serve the Student Portal Vue.js project."""
    from django.http import HttpResponseRedirect
    return HttpResponseRedirect('https://students.cloudandpillar.tech/')


def faculty_portal_view(request, path=''):
    """Serve the Faculty Portal Vue.js project."""
    from django.http import HttpResponseRedirect
    # In development, redirect to the Vite dev server
    return HttpResponseRedirect(f'http://localhost:5175/faculty/{path}')


@method_decorator(csrf_exempt, name='dispatch')
class CSRFView(View):
    """View to get CSRF token for Vue.js frontend."""
    
    def get(self, request):
        from django.middleware.csrf import get_token
        return JsonResponse({'csrfToken': get_token(request)})


@login_required
@require_http_methods(["GET"])
def user_info_view(request):
    """Get current user information for Vue.js frontend."""
    user = request.user
    active_account = getattr(user, 'active_account', None)
    
    user_data = {
        'id': str(user.id),
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'get_full_name': user.get_full_name(),
        'profile_photo': user.profile_photo.url if user.profile_photo else None,
        'is_staff': user.is_staff,
        'is_superuser': user.is_superuser,
        'date_joined': user.date_joined.isoformat(),
        'last_login': user.last_login.isoformat() if user.last_login else None,
    }
    
    if active_account:
        account_data = {
            'id': str(active_account.id),
            'account_type': active_account.account_type,
            'status': active_account.status,
            'student_id': active_account.student_id,
            'employee_id': active_account.employee_id,
            'department': active_account.department,
            'program': active_account.program,
            'university': {
                'id': str(active_account.university.id),
                'name': active_account.university.name,
                'code': active_account.university.code,
                'domain': active_account.university.domain,
            },
            'roles': [
                {
                    'id': str(role.id),
                    'name': role.name,
                    'description': role.description,
                    'permissions': [
                        {
                            'id': str(perm.id),
                            'name': perm.name,
                            'description': perm.description,
                        }
                        for perm in role.permissions.all()
                    ]
                }
                for role in active_account.roles.all()
            ]
        }
    else:
        account_data = None
    
    return JsonResponse({
        'user': user_data,
        'active_account': account_data
    })


@login_required
@require_http_methods(["POST"])
def switch_account_view(request):
    """Switch active account for user."""
    try:
        data = json.loads(request.body)
        account_id = data.get('account_id')
        
        if not account_id:
            return JsonResponse({'error': 'Account ID is required'}, status=400)
        
        # Get the account
        from core.models import Account
        try:
            account = Account.objects.get(id=account_id, user=request.user)
        except Account.DoesNotExist:
            return JsonResponse({'error': 'Account not found'}, status=404)
        
        # Set as active account
        request.user.active_account = account
        request.user.save()
        
        # Return updated account data
        account_data = {
            'id': str(account.id),
            'account_type': account.account_type,
            'status': account.status,
            'student_id': account.student_id,
            'employee_id': account.employee_id,
            'department': account.department,
            'program': account.program,
            'university': {
                'id': str(account.university.id),
                'name': account.university.name,
                'code': account.university.code,
                'domain': account.university.domain,
            },
            'roles': [
                {
                    'id': str(role.id),
                    'name': role.name,
                    'description': role.description,
                    'permissions': [
                        {
                            'id': str(perm.id),
                            'name': perm.name,
                            'description': perm.description,
                        }
                        for perm in role.permissions.all()
                    ]
                }
                for role in account.roles.all()
            ]
        }
        
        return JsonResponse({
            'success': True,
            'active_account': account_data
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
