from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from app_accounts.models import User
from app_accounts.serializers.user_serializer import UserSerializer
from config.response import (
    success_response,
    validation_error_response,
    server_error_response,
)
from config.logging import logger


def _user_queryset_for(user):
    if user.role in ("admin", "superadmin"):
        return User.objects.all()
    if user.role == "staff":
        return User.objects.filter(organization=user.organization)
    return User.objects.filter(id=user.id)


class UserListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            queryset = _user_queryset_for(request.user)
            serializer = UserSerializer(queryset, many=True)
            return success_response(data=serializer.data, message="User list retrieved successfully.")
        except Exception:
            logger.error("User list error", exc_info=True)
            return server_error_response()


class UserDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, ref_id):
        try:
            queryset = _user_queryset_for(request.user)
            obj = get_object_or_404(queryset, reference_id=ref_id)
            serializer = UserSerializer(obj)
            return success_response(data=serializer.data, message="User detail retrieved successfully.")
        except Exception:
            logger.error("User detail error", exc_info=True)
            return server_error_response()

    def put(self, request, ref_id):
        try:
            queryset = _user_queryset_for(request.user)
            obj = get_object_or_404(queryset, reference_id=ref_id)

            serializer = UserSerializer(obj, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return success_response(data=serializer.data, message="User updated successfully.")
            return validation_error_response(errors=serializer.errors)
        except Exception:
            logger.error("User update error", exc_info=True)
            return server_error_response()

    def delete(self, request, ref_id):
        try:
            queryset = _user_queryset_for(request.user)
            obj = get_object_or_404(queryset, reference_id=ref_id)
            obj.delete()
            return success_response(message="User deleted successfully.")
        except Exception:
            logger.error("User delete error", exc_info=True)
            return server_error_response()
