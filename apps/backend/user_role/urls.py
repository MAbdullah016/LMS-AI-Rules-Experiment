from django.urls import path

from user_role.views.user_role import UserRoleView


urlpatterns = [
    path("", UserRoleView.as_view(), name="user-role-list"),
    path("<int:role_id>/", UserRoleView.as_view(), name="user-role-detail"),
]