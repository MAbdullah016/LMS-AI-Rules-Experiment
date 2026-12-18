/** Marketing catalog row (not a learner enrollment). Wire: snake_case on HTTP. */
export type CatalogCourseStatus = 'draft' | 'published' | 'archived';

export interface CatalogCourse {
  id: number;
  title: string;
  vendor_name: string;
  vue_exam_number: string | null;
  passing_grade_label: string;
  description: string | null;
  sort_order: number;
  status: CatalogCourseStatus;
}