from django.shortcuts import redirect


class ProfileCompletionRequiredMiddleware:
    """Send an invited member who has not finished registration to that form."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, 'user', None)
        if (
            user
            and user.is_authenticated
            and not (user.is_superuser or user.is_staff)
            and not user.is_profile_complete
        ):
            path = request.path
            allowed = (
                path.startswith('/complete-profile')
                or path.startswith('/logout')
                or path.startswith('/static')
                or path.startswith('/admin')
                or path.startswith('/app-version')
            )
            if not allowed:
                return redirect('complete_profile')
        return self.get_response(request)
