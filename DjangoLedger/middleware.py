from django.http import JsonResponse
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed

class IsAuthenticatedMiddleware:
    """
    Middleware that enforces JWT authentication globally,
    except for whitelisted endpoints (login, register, etc.).
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.authenticator = JWTAuthentication()
        # Whitelisted paths
        self.whitelist = [
            "/api/token/",          # JWT login
            "/api/token/refresh/",  # JWT refresh
            "/api/auth/register/",       # custom register
            "/api/auth/login/",       # custom register
            "/admin/",              # Django admin
        ]

    def __call__(self, request):
        # Skip whitelisted paths
        if any(request.path.startswith(path) for path in self.whitelist):
            return self.get_response(request)

        try:
            user_auth_tuple = self.authenticator.authenticate(request)
            if user_auth_tuple is not None:
                request.user, request.auth = user_auth_tuple
            else:
                return JsonResponse({"detail": "Authentication credentials were not provided."}, status=401)

        except AuthenticationFailed as e:
            return JsonResponse({"detail": str(e)}, status=401)

        if not request.user or not request.user.is_authenticated:
            return JsonResponse({"detail": "Not authenticated."}, status=401)

        return self.get_response(request)
