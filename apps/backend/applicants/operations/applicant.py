from applicants.domain.entities.applicant import ApplicantEntity
from applicants.models.applicant import Applicant as ApplicantModel
from users.models.user import User as UserModel


class ApplicantOperations:

    @staticmethod
    def create_applicant(applicant: ApplicantEntity):
        return ApplicantModel.objects.create(
            user_id=applicant.user_id,
            name=applicant.name,
            email=applicant.email,
            mobile=applicant.mobile,
            cnic=applicant.cnic,
            province=applicant.province,
            gender=applicant.gender,
            is_person_with_disability=applicant.is_person_with_disability,
            segment=applicant.segment,
            heard_about=applicant.heard_about,
            application_status=applicant.application_status,
            course_id=applicant.course_id,
            rejection_reason=applicant.rejection_reason,
        )

    @staticmethod
    def get_applicant_by_id(applicant_id):
        return ApplicantModel.objects.get(pk=applicant_id)

    @staticmethod
    def get_applicant_by_user_id(user_id):
        return ApplicantModel.objects.get(user_id=user_id)

    @staticmethod
    def get_applicant_by_cnic(cnic):
        return ApplicantModel.objects.get(cnic=cnic)

    @staticmethod
    def get_applicant_by_email(email):
        return ApplicantModel.objects.get(email__iexact=email.strip())

    @staticmethod
    def get_applicant_by_mobile(mobile):
        return ApplicantModel.objects.get(mobile=mobile.strip())

    @staticmethod
    def list_applicants_paginated(limit, offset, application_status=None):
        queryset = ApplicantModel.objects.order_by("-created_at", "id")
        if application_status is not None:
            queryset = queryset.filter(application_status=application_status)
        total = queryset.count()
        models = queryset[offset:offset + limit]
        return list(models), total

    @staticmethod
    def update_applicant(applicant: ApplicantEntity):
        model = ApplicantModel.objects.get(pk=applicant.id)

        if applicant.user_id is not None and model.user_id != applicant.user_id:
            UserModel.objects.get(pk=applicant.user_id)

        model.user_id = applicant.user_id
        model.name = applicant.name
        model.email = applicant.email
        model.mobile = applicant.mobile
        model.cnic = applicant.cnic
        model.province = applicant.province
        model.gender = applicant.gender
        model.is_person_with_disability = applicant.is_person_with_disability
        model.segment = applicant.segment
        model.heard_about = applicant.heard_about
        model.application_status = applicant.application_status
        model.course_id = applicant.course_id
        model.rejection_reason = applicant.rejection_reason
        model.save()

        return model