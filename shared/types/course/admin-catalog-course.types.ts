import type { CatalogCourse } from './catalog-course.types';

/** Administrator list/detail — all statuses; optional slug stored server-side. */
export interface AdminCatalogCourse extends CatalogCourse {
  slug: string | null;
}