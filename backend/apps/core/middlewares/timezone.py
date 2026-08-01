"""
User Timezone Middleware

Sets the timezone for the current user based on their tenant's configured timezone.
"""

import pytz
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin


class UserTimezoneMiddleware(MiddlewareMixin):
    """Activate user/tenant timezone."""

    def process_request(self, request):
        tz_name = None

        # From tenant settings
        if hasattr(request, 'tenant') and request.tenant:
            settings = request.tenant.get_settings()
            tz_name = settings.get('localization', {}).get('timezone')

        # From user profile
        if not tz_name and request.user.is_authenticated:
            tz_name = request.user.timezone

        # Default
        if not tz_name:
            tz_name = 'Asia/Tehran'

        try:
            timezone.activate(pytz.timezone(tz_name))
        except pytz.UnknownTimeZoneError:
            timezone.activate(pytz.timezone('UTC'))
