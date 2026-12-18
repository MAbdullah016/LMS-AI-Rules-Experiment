import django
from django.conf import settings

django.setup()

from users.infrastructure.repository.djangodb.user import DjangoUserRepository
from users.infrastructure.repository.memory.user import InMemoryUserRepository

from user_role.infrastructure.repository.djangodb.user_role import DjangoUserRoleRepository
from user_role.infrastructure.repository.memory.user_role import InMemoryUserRoleRepository

from activity.infrastructure.repository.djangodb.activity import DjangoActivityRepository
from activity.infrastructure.repository.memory.activity import InMemoryActivityRepository

from user_authentication.infrastructure.repository.djangodb.user_authentication import (
    DjangoUserAuthenticationRepository,
)
from user_authentication.infrastructure.repository.memory.user_authentication import (
    InMemoryUserAuthenticationRepository,
)

from applicants.infrastructure.repository.djangodb.applicant import DjangoApplicantRepository
from applicants.infrastructure.repository.memory.applicant import InMemoryApplicantRepository

from courses.infrastructure.repository.djangodb.course import DjangoCourseRepository
from courses.infrastructure.repository.memory.course import InMemoryCourseRepository

_BACKEND = settings.REPOSITORY_BACKEND

_user_repository_django = DjangoUserRepository()
_user_repository_memory = InMemoryUserRepository()
_role_repository_django = DjangoUserRoleRepository()
_role_repository_memory = InMemoryUserRoleRepository()
_activity_repository_django = DjangoActivityRepository()
_activity_repository_memory = InMemoryActivityRepository()
_auth_repository_django = DjangoUserAuthenticationRepository()
_auth_repository_memory = InMemoryUserAuthenticationRepository(_user_repository_memory)
_applicant_repository_django = DjangoApplicantRepository()
_applicant_repository_memory = InMemoryApplicantRepository()
_course_repository_django = DjangoCourseRepository()
_course_repository_memory = InMemoryCourseRepository()


class ConfigurationRepository:
    @classmethod
    def user_repository(cls):
        if _BACKEND == "MEMORY":
            return _user_repository_memory
        return _user_repository_django

    @classmethod
    def role_repository(cls):
        if _BACKEND == "MEMORY":
            return _role_repository_memory
        return _role_repository_django

    @classmethod
    def activity_repository(cls):
        if _BACKEND == "MEMORY":
            return _activity_repository_memory
        return _activity_repository_django

    @classmethod
    def authentication_repository(cls):
        if _BACKEND == "MEMORY":
            return _auth_repository_memory
        return _auth_repository_django

    @classmethod
    def applicant_repository(cls):
        if _BACKEND == "MEMORY":
            return _applicant_repository_memory
        return _applicant_repository_django

    @classmethod
    def course_repository(cls):
        if _BACKEND == "MEMORY":
            return _course_repository_memory
        return _course_repository_django

    @classmethod
    def reset_memory_repositories(cls):
        if _BACKEND != "MEMORY":
            return

        _user_repository_memory.clear()
        _role_repository_memory.clear()
        _activity_repository_memory.clear()
        _applicant_repository_memory.clear()
        _course_repository_memory.clear()