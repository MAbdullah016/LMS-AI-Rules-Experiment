from django.urls import path

from activity.activity_manager.activity_constants import MODULE_MAPPING
from common.string.string_helper import to_lowercase
from registration.views.registration import RegistrationView


module_name = to_lowercase(MODULE_MAPPING["registration"][0])

urlpatterns = [
    path(
        "register/applicant/",
        RegistrationView.as_view(),
        name=f"{module_name}-register-applicant",
    ),
]