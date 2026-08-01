"""
FactoryOS Custom Exception Handler

Provides consistent error response format across all APIs.
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """Custom exception handler that returns consistent error format."""
    response = exception_handler(exc, context)

    if response is not None:
        errors = response.data
        response.data = {
            'data': None,
            'error': {
                'code': getattr(exc, 'default_code', 'error'),
                'message': str(exc.detail) if hasattr(exc, 'detail') else str(exc),
                'details': errors if isinstance(errors, dict) else {'errors': errors},
            }
        }
    else:
        # Unhandled exceptions
        response = Response(
            {
                'data': None,
                'error': {
                    'code': 'server_error',
                    'message': 'An unexpected error occurred.',
                    'details': {},
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return response
