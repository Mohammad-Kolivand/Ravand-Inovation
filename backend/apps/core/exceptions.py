from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        data = {
            'success': False,
            'data': None,
            'message': _get_error_message(response),
            'errors': response.data if isinstance(response.data, dict) else {'detail': response.data},
        }
        return Response(data, status=response.status_code)

    return Response({
        'success': False,
        'data': None,
        'message': 'Internal server error.',
        'errors': {'detail': 'An unexpected error occurred.'},
    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def _get_error_message(response):
    if isinstance(response.data, dict):
        if 'detail' in response.data:
            return str(response.data['detail'])
        messages = []
        for field, errors in response.data.items():
            if isinstance(errors, list):
                messages.extend(errors)
            else:
                messages.append(str(errors))
        return '; '.join(messages)
    return str(response.data)
