import datetime
import jwt
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from django.conf import settings

from app_accounts.models import User
from config.response import (
    validation_error_response,
    created_response,
    success_response,
    server_error_response,
)
from config.utils import generate_otp, store_otp, send_otp_email, verify_otp, validate_password_strength
from config.logging import logger
from app_accounts.throttles import ChangePasswordThrottle, PasswordResetThrottle


class ChangePasswordAPIView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [ChangePasswordThrottle]

    def post(self, request):
        try:
            current_password = request.data.get("current_password")
            new_password = request.data.get("new_password")

            if not current_password or not new_password:
                return validation_error_response(
                    errors={"detail": "Current password and new password are required."}
                )

            user = request.user

            if not user.check_password(current_password):
                return validation_error_response(
                    errors={"current_password": "Incorrect current password."}
                )

            errors = validate_password_strength(new_password)
            if errors:
                return validation_error_response(errors={"new_password": errors})

            user.set_password(new_password)
            user.save()

            return success_response(message="Password changed successfully.")
        except Exception:
            logger.error("Change password error", exc_info=True)
            return server_error_response()


class RequestPasswordResetAPIView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [PasswordResetThrottle]

    def post(self, request):
        try:
            email = request.data.get("email")
            if not email:
                return validation_error_response(errors={"email": "Email is required."})

            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return validation_error_response(errors={"email": "User not found."})

            otp = generate_otp()
            store_otp(user.id, otp, purpose="password_reset")
            send_otp_email(user.email, otp)
            return created_response(message="OTP sent to email.")
        except Exception:
            logger.error("Request password reset error", exc_info=True)
            return server_error_response()


class VerifyPasswordResetOTPAPIView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [PasswordResetThrottle]

    def post(self, request):
        try:
            email = request.data.get("email")
            otp = request.data.get("otp")

            if not email or not otp:
                return validation_error_response(
                    errors={"detail": "Email and OTP are required."}
                )

            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return validation_error_response(errors={"email": "User not found."})

            valid, error = verify_otp(user.id, otp, "password_reset")
            if not valid:
                return validation_error_response(errors={"otp": error})

            payload = {
                "user_id": user.id,
                "purpose": "password_reset",
                "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=10),
                "iat": datetime.datetime.now(datetime.timezone.utc),
            }
            reset_token = jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

            return created_response(data={
                "reset_token": reset_token,
                "message": "OTP verified. Use this token to reset password.",
            })
        except Exception:
            logger.error("Verify password reset OTP error", exc_info=True)
            return server_error_response()


class ResetPasswordAPIView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [PasswordResetThrottle]

    def post(self, request):
        try:
            email = request.data.get("email")
            new_password = request.data.get("new_password")
            reset_token = request.data.get("reset_token")

            if not email or not new_password or not reset_token:
                return validation_error_response(
                    errors={"detail": "Email, new password, and reset token are required."}
                )

            errors = validate_password_strength(new_password)
            if errors:
                return validation_error_response(errors={"new_password": errors})

            try:
                payload = jwt.decode(reset_token, settings.SECRET_KEY, algorithms=["HS256"])
            except jwt.ExpiredSignatureError:
                return validation_error_response(errors={"reset_token": "Reset token expired."})
            except jwt.InvalidTokenError:
                return validation_error_response(errors={"reset_token": "Invalid reset token."})

            if payload.get("purpose") != "password_reset":
                return validation_error_response(errors={"reset_token": "Invalid token purpose."})

            try:
                user = User.objects.get(id=payload["user_id"], email=email)
            except User.DoesNotExist:
                return validation_error_response(errors={"email": "User not found."})

            user.set_password(new_password)
            user.save()

            return success_response(message="Password reset successful.")
        except Exception:
            logger.error("Reset password error", exc_info=True)
            return server_error_response()
