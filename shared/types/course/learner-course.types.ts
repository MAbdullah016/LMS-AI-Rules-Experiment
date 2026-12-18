export type LearnerCourseStatus =
  | 'not_started'
  | 'in_progress'
  | 'done'
  | 'not_enrolled'
  | 'upgraded';

export interface LearnerCourseEnrollment {
  enrollment_id: string;
  course_id: string;
  title: string;
  vue_exam_number: string | null;
  passing_grade_label: string;
  status: LearnerCourseStatus;
  /** ISO date */
  last_enrolled_at: string;
  vendor_name: string | null;
  course_entry_id: string;
}