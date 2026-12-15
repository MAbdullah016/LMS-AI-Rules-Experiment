from django.urls import path

from activity.activity_manager.activity_constants import MODULE_MAPPING
from common.string.string_helper import to_lowercase
from applicants.views.applicant import ApplicantView

module_name = to_lowercase(MODULE_MAPPING["applicants"][0])

urlpatterns = [
    path("applicants/", ApplicantView.as_view(), name=f"{module_name}-list"),
    path("applicants/<int:applicant_id>/", ApplicantView.as_view(),name=f"{module_name}-detail"),
    path("applicants/by-user/<int:user_id>/", ApplicantView.as_view(), name=f"{module_name}-by-user"),
]