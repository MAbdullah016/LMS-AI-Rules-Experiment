from django.urls import path

from applicants.views.applicant import ApplicantView
from applicants.views.applicant_approve import ApproveApplicantView
from applicants.views.applicant_reject import RejectApplicantView

urlpatterns = [
    path("applicants/", ApplicantView.as_view(), name="applicants-list"),
    path(
        "applicants/<int:applicant_id>/approve/",
        ApproveApplicantView.as_view(),
        name="applicants-approve",
    ),
    path(
        "applicants/<int:applicant_id>/reject/",
        RejectApplicantView.as_view(),
        name="applicants-reject",
    ),
    path("applicants/<int:applicant_id>/",ApplicantView.as_view(),name="applicants-detail",),
    path("applicants/by-user/<int:user_id>/",ApplicantView.as_view(),name="applicants-by-user",),
]