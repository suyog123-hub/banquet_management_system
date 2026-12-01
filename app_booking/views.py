from .serializer import BookingmodelSerializer
from .models import Bookingmodel
from rest_framework.views import APIView
from config.permission import SuperAdminAllStaffGetPostUserPost
from config.response import success_response, validation_error_response, server_error_response
from config.pagination import DetailPagination
from config.logging import logger


class Bookingview(APIView):
    pagination_class = DetailPagination
    permission_classes = [SuperAdminAllStaffGetPostUserPost]

    def get(self, request):
        try:
            user = request.user
            if user.role in ("admin", "superadmin"):
                queryset = Bookingmodel.objects.all()
            elif user.role == "staff":
                queryset = Bookingmodel.objects.filter(user__organization=user.organization)
            else:
                queryset = Bookingmodel.objects.filter(user=user)

            queryset = queryset.order_by('-booking_time')
            paginator = self.pagination_class()
            page = paginator.paginate_queryset(queryset, request)
            serializer = BookingmodelSerializer(page, many=True)
            return paginator.get_paginated_response(serializer.data)
        except Exception:
            logger.error("Booking list error", exc_info=True)
            return server_error_response()

    def post(self, request):
        try:
            serializer = BookingmodelSerializer(data=request.data, context={"request": request})
            if serializer.is_valid():
                serializer.save()
                return success_response(message="Booking created successfully.", data=serializer.data, code=201)
            return validation_error_response(errors=serializer.errors)
        except Exception:
            logger.error("Booking create error", exc_info=True)
            return server_error_response()
