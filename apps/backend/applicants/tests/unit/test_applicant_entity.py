import unittest

from applicants.domain.entities.applicant import ApplicantEntity
from common.exceptions.validation_error import ValidationError


class ApplicantEntityTests(unittest.TestCase):

    def create_entity(self, **kwargs):
        data = {
            "id": None,
            "user_id": 1,
            "name": "Test Applicant",
            "email": "test@studio.com",
            "mobile": "",
            "cnic": "3520212345678",
            "province": "punjab",
            "gender": "male",
            "is_person_with_disability": False,
            "segment": "student",
            "heard_about": "friend",
        }
        data.update(kwargs)
        return ApplicantEntity(**data)

    def test_rejects_invalid_cnic_length(self):
        with self.assertRaises(ValidationError):
            self.create_entity(cnic="123")

    def test_normalizes_cnic_digits(self):
        entity = self.create_entity(cnic="35202-1234567-8")
        self.assertEqual(entity.cnic, "3520212345678")

    def test_rejects_invalid_province(self):
        with self.assertRaises(ValidationError):
            self.create_entity(province="invalid")

    def test_rejects_invalid_gender(self):
        with self.assertRaises(ValidationError):
            self.create_entity(gender="unknown")

    def test_rejects_invalid_segment(self):
        with self.assertRaises(ValidationError):
            self.create_entity(segment="invalid")

    def test_rejects_invalid_heard_about(self):
        with self.assertRaises(ValidationError):
            self.create_entity(heard_about="invalid")

    def test_accepts_pending_status(self):
        entity = self.create_entity(application_status="PENDING", course_id=42)
        self.assertEqual(entity.application_status, "PENDING")
        self.assertEqual(entity.course_id, 42)

    def test_rejects_invalid_course_id(self):
        with self.assertRaises(ValidationError):
            self.create_entity(course_id=0)