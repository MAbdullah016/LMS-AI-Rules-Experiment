import type { CatalogCourse } from '../../types/course/catalog-course.types';

/** GET /api/v1/catalog/courses/ */
export type CatalogCoursesPageResponse = {
  count: number;
  limit: number;
  offset: number;
  results: CatalogCourse[];
};

/** GET /api/v1/catalog/courses/:id/ */
export type CatalogCourseDetailResponse = CatalogCourse;