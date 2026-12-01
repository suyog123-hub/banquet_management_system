from .models import Content, BlogCategory
from rest_framework.views import APIView
from rest_framework import viewsets
from config.permission import AdminStaffAllUserGet
from config.pagination import DetailPagination
from .serializer import ContentSerializer, CategorySerializer
from config.response import (
    success_response,
    created_response,
    error_response,
    validation_error_response,
    not_found_response,
    server_error_response,
)
from config.logging import logger
from django.shortcuts import get_object_or_404


class CategoryView(viewsets.ModelViewSet):
    queryset = BlogCategory.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AdminStaffAllUserGet]


class ContentView(APIView):
    pagination_class = DetailPagination
    permission_classes = [AdminStaffAllUserGet]

    def get(self, request):
        try:
            queryset = Content.objects.all().order_by('-date')
            paginator = self.pagination_class()
            page = paginator.paginate_queryset(queryset, request)
            serializer = ContentSerializer(page, many=True)
            return paginator.get_paginated_response(serializer.data)
        except Exception:
            logger.error("Content list error", exc_info=True)
            return server_error_response()

    def post(self, request):
        try:
            serializer = ContentSerializer(data=request.data, context={"request": request})
            if serializer.is_valid():
                serializer.save()
                return created_response(message="Content created successfully.", data=serializer.data)
            return validation_error_response(errors=serializer.errors)
        except Exception:
            logger.error("Content create error", exc_info=True)
            return server_error_response()

    def put(self, request, pk):
        try:
            instance = get_object_or_404(Content, pk=pk)
            serializer = ContentSerializer(instance, data=request.data, context={"request": request}, partial=True)
            if serializer.is_valid():
                serializer.save()
                return success_response(message="Content updated successfully.", data=serializer.data)
            return validation_error_response(errors=serializer.errors)
        except Exception:
            logger.error("Content update error", exc_info=True)
            return server_error_response()

    def delete(self, request, pk):
        try:
            instance = get_object_or_404(Content, pk=pk)
            instance.delete()
            return success_response(message="Content deleted successfully.")
        except Exception:
            logger.error("Content delete error", exc_info=True)
            return server_error_response()
