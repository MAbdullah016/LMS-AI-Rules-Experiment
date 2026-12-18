from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from activity.activity_manager.activity_helper import ActivityHelper
from applicants.infrastructure.exceptions.applicant_conflict_error import (
    ApplicantConflictError,
)
from common.exceptions.base_exception import ApplicationException
from common.exceptions.validation_error import ValidationError


def custom_exception_handler(exc, context):
    request = context.get("request")

    if isinstance(exc, ValidationError):
        ActivityHelper().record_validation_failure(
            request=request,
            error=exc.message,
        )

    if isinstance(exc, ApplicantConflictError):
        return Response(
            {"code": exc.code, "message": exc.message},
            status=status.HTTP_409_CONFLICT,
        )

    if isinstance(exc, ApplicationException):
        return Response(
            {"message": exc.message},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return exception_handler(exc, context)