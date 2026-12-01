from rest_framework.response import Response


def _wrap(success, message, data, status_code):
    return Response({
        'success': success,
        'message': message,
        'data': data,
    }, status=status_code)


def success_response(message='Request successful', data=None, code=200):
    return _wrap(True, message, data, code)


def created_response(message='Resource created', data=None, code=201):
    return _wrap(True, message, data, code)


def error_response(message='Bad request', code=400):
    return _wrap(False, message, None, code)


def validation_error_response(errors=None, message='Validation failed', code=400):
    return _wrap(False, message, errors, code)


def unauthorized_response(message='Unauthorized', code=401):
    return _wrap(False, message, None, code)


def forbidden_response(message='Forbidden', code=403):
    return _wrap(False, message, None, code)


def not_found_response(message='Resource not found', code=404):
    return _wrap(False, message, None, code)


def conflict_response(message='Conflict', code=409):
    return _wrap(False, message, None, code)


def server_error_response(message='Internal server error', code=500):
    return _wrap(False, message, None, code)
