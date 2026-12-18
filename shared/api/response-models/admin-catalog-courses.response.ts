import type { AdminCatalogCourse } from '../../types/course/admin-catalog-course.types';

/** GET /api/v1/admin/courses/ */
export type AdminCatalogCoursesPageResponse = {
  count: number;
  limit: number;
  offset: number;
  results: AdminCatalogCourse[];
};

/** GET /api/v1/admin/courses/:id/ */
export type AdminCatalogCourseDetailResponse = AdminCatalogCourse;