from django.urls import path

from activity.activity_manager.activity_constants import MODULE_MAPPING
from common.string.string_helper import to_lowercase
from users.views.user import UserView

module_name = to_lowercase(MODULE_MAPPING["users"][0])

urlpatterns = [
    path("users/", UserView.as_view(), name=f"{module_name}-user-list"),
    path("users/<int:user_id>/", UserView.as_view(), name=f"{module_name}-user-detail"),
]