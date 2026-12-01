from django.utils.timezone import now
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from django.contrib.auth import authenticate
from django.core.cache import cache

from app_accounts.serializers.login_serializer import LoginSerializer
from config.response import (
    success_response,
    error_response,
    forbidden_response,
    server_error_response,
)
from config.logging import logger
from app_accounts.throttles import LoginViewThrottle


class LoginAPIView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [LoginViewThrottle]

    @staticmethod
    def get_tokens_for_user(user):
        if not user.is_active:
            raise AuthenticationFailed("User is not active")
        refresh = RefreshToken.for_user(user)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }

    def post(self, request):
        try:
            serializer = LoginSerializer(data=request.data)
            if not serializer.is_valid():
                return Response(
                    {'success': False, 'message': 'Validation failed', 'data': serializer.errors},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            username = serializer.validated_data['username']
            password = serializer.validated_data['password']

            attempts_key = f"login_attempts_{username}"
            lockout_key = f"lockout_{username}"

                user = authenticate(request, username=username, password=password)
                if user is not None:
                    if not user.is_active:
                        return forbidden_response(message={"detail": "Account is locked. Contact admin."})

            user = authenticate(request, username=username, password=password)
            if user is None:
                attempts = cache.get(attempts_key, 0) + 1
                cache.set(attempts_key, attempts, timeout=60 * 60)

                if attempts >= 3:
                    cache.set(lockout_key, True, timeout=60 * 15)
                    cache.delete(attempts_key)
                    return forbidden_response(
                        message="Too many failed attempts. Your account is temporarily locked for 15 minutes."
                    )
                return error_response(message="Invalid credentials")

            if not user.is_active:
                return forbidden_response(message="Account is locked. Contact admin.")

            return validation_error_response(errors=serializer.errors, message="Invalid request data")

        except Exception as e:
            logger.error(str(e), exc_info=True)
            return server_error_response()

            response = success_response(
                message="Login successful",
                data={
                    "access": tokens['access'],
                    "user": {
                        "id": str(user.id),
                        "username": user.username,
                        "email": user.email,
                        "role": getattr(user, 'role', 'user'),
                    },
                },
            )
            response.set_cookie(
                key='refresh_token',
                value=tokens['refresh'],
                httponly=True,
                secure=True,
                samesite='Lax',
                max_age=60 * 60 * 24 * 7,
            )
            return response

        except Exception:
            logger.error("Login error", exc_info=True)
            return server_error_response()
