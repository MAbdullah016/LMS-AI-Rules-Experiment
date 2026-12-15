"""NOT EXECUTED IN THIS SANDBOX."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("user_authentication.urls")),
    path("api/v1/", include("users.urls")),
    path("api/v1/user-roles/", include("user_role.urls")),
    path("api/v1/", include("activity.urls")),
    path("api/v1/", include("applicants.urls")),
    path("api/v1/", include("registration.urls")),
]
