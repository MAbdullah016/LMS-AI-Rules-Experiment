from dataclasses import dataclass
from typing import Callable, Generic, List, TypeVar
 
from common.pagination.pagination_error_list import PaginationErrorList
from common.exceptions.validation_error import ValidationError
T = TypeVar("T")
 
 
@dataclass
class PaginationParams:
    limit: int
    offset: int
 
    def __post_init__(self):
        if isinstance(self.limit, bool) or not isinstance(self.limit, int):
            ValidationError.raise_error(PaginationErrorList.INVALID_LIMIT)

        if isinstance(self.offset, bool) or not isinstance(self.offset, int):
            ValidationError.raise_error(PaginationErrorList.INVALID_OFFSET)

        if self.limit <= 0:
            ValidationError.raise_error(PaginationErrorList.LIMIT_MUST_BE_POSITIVE)

        if self.offset < 0:
            ValidationError.raise_error(PaginationErrorList.OFFSET_CANNOT_BE_NEGATIVE)


@dataclass
class PaginatedEntityPage(Generic[T]):
    items: List[T]
    total_count: int
 
 
@dataclass
class PaginatedResult(Generic[T]):
    count: int
    results: List[T]
    limit: int
    offset: int
 
 
class PaginationParamsResolver:
 
    def __init__(self, default_limit: int, default_offset: int):
 
        if isinstance(default_limit, bool) or not isinstance(default_limit, int):
            ValidationError.raise_error(PaginationErrorList.INVALID_DEFAULT_LIMIT)
        if default_limit <= 0:
            ValidationError.raise_error(
                PaginationErrorList.DEFAULT_LIMIT_MUST_BE_POSITIVE
            )
 
        if isinstance(default_offset, bool) or not isinstance(default_offset, int):
            ValidationError.raise_error(PaginationErrorList.INVALID_DEFAULT_OFFSET)
        if default_offset < 0:
            ValidationError.raise_error(
                PaginationErrorList.DEFAULT_OFFSET_CANNOT_BE_NEGATIVE
            )
 
        self.default_limit = default_limit
        self.default_offset = default_offset
 
    @staticmethod
    def _parse_optional_int(value, field_name):
 
        if value is None or value == "":
            return None
 
        try:
            return int(value)
 
        except (TypeError, ValueError):
 
            error = (
                PaginationErrorList.INVALID_LIMIT
                if field_name == "Limit"
                else PaginationErrorList.INVALID_OFFSET
            )
 
            raise ValueError(error)
 
    def execute(self, limit=None, offset=None):
 
        resolved_limit = self._parse_optional_int(limit, "Limit")
        resolved_offset = self._parse_optional_int(offset, "Offset")
 
        return PaginationParams(
            limit=(
                self.default_limit
                if resolved_limit is None
                else resolved_limit
            ),
            offset=(
                self.default_offset
                if resolved_offset is None
                else resolved_offset
            ),
        )
 
 
class PaginatedRepository:
 
    @staticmethod
    def execute(
        fetch_page: Callable,
        to_entity: Callable,
        limit: int,
        offset: int,
    ) -> PaginatedEntityPage[T]:
 
        models, total = fetch_page(limit, offset)
 
        return PaginatedEntityPage(
            items=[to_entity(model) for model in models],
            total_count=total,
        )
 
 
class PaginatedQuery:
 
    @staticmethod
    def paginated_query(fetch_page, limit, offset, output_boundary):
 
        page = fetch_page(
            limit=limit,
            offset=offset,
        )
 
        return PaginatedResult(
            count=page.total_count,
            results=output_boundary(page.items),
            limit=limit,
            offset=offset,
        )