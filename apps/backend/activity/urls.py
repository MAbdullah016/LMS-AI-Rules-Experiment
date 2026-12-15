"""NOT EXECUTED IN THIS SANDBOX."""
from django.urls import path

from activity.views.activity import ActivityView

urlpatterns = [
    path("activity/", ActivityView.as_view()),
    path("activity/<int:activity_id>/", ActivityView.as_view()),
]
