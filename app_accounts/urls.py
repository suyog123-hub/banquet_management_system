from django.urls import path
from app_accounts.views import (
    RegisterUserAPIView,
    VerifyEmailView,
    StaffRegisterAPIView,
    ResendOTPAPIView,
    LoginAPIView,
    RefreshTokenAPIView,
    LogoutAPIView,
    RequestPasswordResetAPIView,
    VerifyPasswordResetOTPAPIView,
    ResetPasswordAPIView,
    ChangePasswordAPIView,
    UserListAPIView,
    UserDetailAPIView,
)

urlpatterns = [
    path('register/', RegisterUserAPIView.as_view(), name='register'),
    path('register/staff/', StaffRegisterAPIView.as_view(), name='register-staff'),
    path('verify-email/', VerifyEmailView.as_view(), name='verify-email'),
    path('resend-otp/', ResendOTPAPIView.as_view(), name='resend-otp'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('refresh-token/', RefreshTokenAPIView.as_view(), name='refresh-token'),
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    path('change-password/', ChangePasswordAPIView.as_view(), name='change-password'),
    path('request-password-reset/', RequestPasswordResetAPIView.as_view(), name='request-password-reset'),
    path('verify-password-reset/', VerifyPasswordResetOTPAPIView.as_view(), name='verify-password-reset'),
    path('reset-password/', ResetPasswordAPIView.as_view(), name='reset-password'),
    path('users/', UserListAPIView.as_view(), name='user-list'),
    path('users/<uuid:ref_id>/', UserDetailAPIView.as_view(), name='user-detail'),
]
