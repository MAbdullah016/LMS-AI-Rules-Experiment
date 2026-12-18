from typing import NoReturn

from common.exceptions.base_exception import ApplicationException


class ApplicantConflictError(ApplicationException):

    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(message=message)

    @classmethod
    def raise_conflict(cls, code: str, message: str) -> NoReturn:
        raise cls(code=code, message=message)