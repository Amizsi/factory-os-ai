"""
Audit Trail Middleware

Automatically logs all state-changing API requests to the audit log.
Skips read-only methods (GET, HEAD, OPTIONS).
"""

import json
from django.utils.deprecation import MiddlewareMixin


class AuditTrailMiddleware(MiddlewareMixin):
    """Log all mutating requests to audit log."""

    MUTATING_METHODS = ('POST', 'PUT', 'PATCH', 'DELETE')

    def process_response(self, request, response):
        if request.method not in self.MUTATING_METHODS:
            return response

        # Skip uninteresting paths
        skip_paths = ('/admin/', '/static/', '/media/', '/health/')
        if any(request.path.startswith(p) for p in skip_paths):
            return response

        # Skip if not authenticated
        if not request.user or not request.user.is_authenticated:
            return response

        # Skip if response is error
        if response.status_code >= 400:
            return response

        try:
            tenant_id = str(request.tenant.id) if hasattr(request, 'tenant') and request.tenant else None
            user_id = str(request.user.id)

            # Build change summary
            body = {}
            if request.body:
                try:
                    body = json.loads(request.body)
                except (json.JSONDecodeError, UnicodeDecodeError):
                    body = {'_raw': 'non-json body'}

            # Log asynchronously via Celery
            from apps.audit.tasks import async_audit_log
            async_audit_log.delay(
                tenant_id=tenant_id,
                user_id=user_id,
                action=f"{request.method} {request.path}",
                resource=request.path,
                method=request.method,
                status_code=response.status_code,
                request_data=body,
                ip_address=request.META.get('REMOTE_ADDR', ''),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
            )
        except Exception:
            pass  # Never break request for audit logging

        return response
