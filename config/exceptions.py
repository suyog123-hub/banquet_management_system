import logging

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


logger = logging.getLogger('django')

_GENERIC_FIELDS = {'detail', 'code', 'messages', 'non_field_errors'}


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        data = {
            'success': False,
            'message': _get_error_message(response.data),
            'data': None,
        }
        return Response(data, status=response.status_code)

    logger.error("Unhandled exception", exc_info=True)
    return Response(
        {
            'success': False,
            'message': 'Internal server error',
            'data': None,
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def _get_error_message(data):
    if isinstance(data, dict):
        parts = []
        for field, errors in data.items():
            messages = _flatten_errors(errors)
            if not messages:
                continue
            text = ' '.join(messages)
            if field not in _GENERIC_FIELDS:
                text = f'{field}: {text}'
            parts.append(text)
        return ' '.join(parts) if parts else 'Validation error'
    return str(data)


def _flatten_errors(value):
    if isinstance(value, dict):
        result = []
        for item in value.values():
            result.extend(_flatten_errors(item))
        return result
    if isinstance(value, (list, tuple)):
        result = []
        for item in value:
            result.extend(_flatten_errors(item))
        return result
    return [str(value)]
