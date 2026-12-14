from typing import Callable, TypeVar

from django.conf import settings
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.request import Request
from rest_framework.response import Response

from common.pagination.pagination import PaginatedResult, PaginationParamsResolver

T = TypeVar("T")

PageFetcher = Callable[[int, int], PaginatedResult[T]]


def paginated_list_response(
    request: Request,
    fetch_page: PageFetcher,
    serializer_class,
) -> Response:

    try:
        resolver = PaginationParamsResolver(
            default_limit=settings.PAGE_SIZE,
            default_offset=settings.OFFSET,
        )

        params = resolver.execute(
            limit=request.query_params.get("limit"),
            offset=request.query_params.get("offset"),
        )

    except ValueError as error:
        raise DRFValidationError(
            {"pagination": str(error)}
        )

    page = fetch_page(
        params.limit,
        params.offset,
    )

    serialized = serializer_class(
        page.results,
        many=True,
    ).data

    return Response(
        {
            "count": page.count,
            "limit": page.limit,
            "offset": page.offset,
            "results": serialized,
        }
    )