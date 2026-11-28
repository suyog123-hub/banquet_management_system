from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from .serializer import ContactSerializer
from .models import Contact
from config.response import (
    success_response,
    validation_error_response,
    server_error_response,
)
from config.pagination import DetailPagination
from config.permission import AdminGetOrPostAll
from config.logging import logger
from threading import Thread
from django.core.mail import send_mail
from django.conf import settings


class ContactView(APIView):
    permission_classes = [AdminGetOrPostAll]
    pagination_class = DetailPagination
    
    def get(self, request):
        queryset = Contact.objects.all().order_by('-created_at')
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request)
        serializer = ContactSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        try:
            serializer = ContactSerializer(data=request.data)

            if serializer.is_valid():
                contact_instance = serializer.save()
                subject = 'Thank You for Contacting Us'
                message = f"""
Dear {contact_instance.name},

Thank you for reaching out. We have received your message and will respond within 24 hours.

Summary:
- Name: {contact_instance.name}
- Email: {contact_instance.email}
- Phone: {contact_instance.phone}
- Message: {contact_instance.message}

Best regards,
Banquet Team
"""
                from_email = settings.EMAIL_HOST_USER
                recipient_list = [contact_instance.email]

                def send_email():
                    try:
                        send_mail(
                            subject=subject,
                            message=message,
                            from_email=from_email,
                            recipient_list=recipient_list,
                            fail_silently=False,
                        )
                    except Exception:
                        logger.error("Failed to send contact confirmation email", exc_info=True)

                Thread(target=send_email, daemon=True).start()

                return success_response(
                    message="Your message has been sent successfully.",
                    data=serializer.data,
                )

            return validation_error_response(errors=serializer.errors)

        except Exception:
            logger.error("Contact create error", exc_info=True)
            return server_error_response()
