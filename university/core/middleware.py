from django.utils.deprecation import MiddlewareMixin
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse

class CSRFExemptMiddleware(MiddlewareMixin):
    """
    Middleware to exempt specific URLs from CSRF validation
    """
    
    def process_request(self, request):
        # List of URLs to exempt from CSRF validation
        exempt_urls = [
            '/api/auth/login/',
            '/api/sessionless/login/',
        ]
        
        # Check if the current path should be exempted
        if request.path in exempt_urls:
            # Set a flag to skip CSRF validation
            request._dont_enforce_csrf_checks = True
        
        return None