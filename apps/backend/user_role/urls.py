from django.urls import path

from activity.activity_manager.activity_constants import MODULE_MAPPING
from common.string.string_helper import to_lowercase
from user_role.views.user_role import UserRoleView

module_name = to_lowercase(MODULE_MAPPING["user_role"][0])

urlpatterns = [
    path("", UserRoleView.as_view(), name=f"{module_name}-list"),
    path("<int:role_id>/", UserRoleView.as_view(), name=f"{module_name}-detail"),
]