import type { CatalogCourseStatus } from '../../types/course/catalog-course.types';

export type CatalogCourseCreateRequest = {
  title: string;
  vendor_name: string;
  vue_exam_number?: string | null;
  passing_grade_label: string;
  description?: string | null;
  sort_order?: number;
  status?: CatalogCourseStatus;
  slug?: string | null;
};

export type CatalogCourseUpdateRequest = Partial<CatalogCourseCreateRequest> & {
  status?: 'draft' | 'published';
};