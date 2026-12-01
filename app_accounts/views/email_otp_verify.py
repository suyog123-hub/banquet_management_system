from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

from app_accounts.models import User
from config.response import (
    success_response,
    error_response,
    server_error_response,
    not_found_response,
)
from config.utils import verify_otp
from config.logging import logger


class VerifyEmailView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            user_id = request.data.get("user_id")
            otp = request.data.get("otp")

            if not user_id or not otp:
                return error_response(message="User ID and OTP are required")

            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return not_found_response(message="User not found")

            valid, error = verify_otp(user.id, otp, "email_verification")
            if not valid:
                return error_response(message=error)

            user.is_active = True
            user.save()
            return success_response(message="Email verified successfully")
        except Exception:
            logger.error("Email verification error", exc_info=True)
            return server_error_response()
