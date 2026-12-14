from typing import NoReturn

from common.exceptions.base_exception import ApplicationException


class ValidationError(ApplicationException):

    @classmethod
    def raise_error(cls, error: str) -> NoReturn:
        raise cls(message=error)