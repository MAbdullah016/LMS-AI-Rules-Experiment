from django.urls import path

from activity.activity_manager.activity_constants import MODULE_MAPPING
from common.string.string_helper import to_lowercase
from user_authentication.views.user_authentication import *

module_name = to_lowercase(MODULE_MAPPING["user_authentication"][0])

urlpatterns = [
    path("auth/login/", LoginView.as_view(), name=f"{module_name}-login"),
    path("auth/refresh/", RefreshView.as_view(), name=f"{module_name}-refresh"),
    path("auth/logout/", LogoutView.as_view(), name=f"{module_name}-logout"),
    path("auth/forgot-password/", ForgotPasswordView.as_view(), name=f"{module_name}-forgot-password"),
    path("auth/create-password/", CreatePasswordView.as_view(), name=f"{module_name}-create-password"),
    path("auth/reset-password/", ResetPasswordView.as_view(), name=f"{module_name}-reset-password"),
]