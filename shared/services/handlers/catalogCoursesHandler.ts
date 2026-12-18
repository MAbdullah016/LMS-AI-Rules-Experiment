import type { CatalogCoursesPageResponse } from '../../api/response-models/catalog-courses.response';
import type { CatalogCourseDetailResponse } from '../../api/response-models/catalog-courses.response';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';

/** getCatalogCoursesPage — GET /api/v1/catalog/courses/ (guest-safe). */
export async function getCatalogCoursesPage(
  limit = 50,
  offset = 0,
): Promise<ReturnType<typeof toEnvelope<CatalogCoursesPageResponse>>> {
  const res = await httpClient.get(API_URL.CATALOG.LIST, {
    requireAuth: false,
    params: { limit, offset },
  });
  return toEnvelope<CatalogCoursesPageResponse>(res);
}

/** getCatalogCourseById — GET /api/v1/catalog/courses/:courseId/ (guest-safe). */
export async function getCatalogCourseById(
  courseId: number | string,
): Promise<ReturnType<typeof toEnvelope<CatalogCourseDetailResponse>>> {
  const res = await httpClient.get(API_URL.CATALOG.DETAIL, {
    requireAuth: false,
    pathParams: { courseId },
  });
  return toEnvelope<CatalogCourseDetailResponse>(res);
}