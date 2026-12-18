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
    path("api/v1/", include("courses.urls")),
    # user_role has no views/urls yet — it's called internally by
    # CreateUserUseCase/PutUserUseCase, not exposed over HTTP. The Admin
    # Portal's role dropdown uses a small hardcoded list matching this
    # module's fixed 3 roles (see shared/services/handlers/userHandler.js)
    # rather than a live endpoint — add a urls.py + roles view here if a
    # real /api/v1/roles/ endpoint is ever needed (e.g. once role labels
    # become editable instead of fixed migration-seeded constants).
]
