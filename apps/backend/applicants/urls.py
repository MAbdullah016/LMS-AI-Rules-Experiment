from django.urls import path

from applicants.views.applicant import ApplicantView

urlpatterns = [
    path("applicants/", ApplicantView.as_view(), name="applicants-list"),
    path("applicants/<int:applicant_id>/",ApplicantView.as_view(),name="applicants-detail",),
    path("applicants/by-user/<int:user_id>/",ApplicantView.as_view(),name="applicants-by-user",),
]