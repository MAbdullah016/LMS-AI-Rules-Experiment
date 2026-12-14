/** Course status values used by the My Courses "Refine" filter. */
export type CourseStatus = 'IN_PROGRESS' | 'NOT_STARTED' | 'DONE' | 'NOT_ENROLLED' | 'UPGRADED';

/** A course as it appears on My Courses. */
export interface LearnerCourse {
  course_id: string;
  title: string;
  /** e.g. "CCS-100" */
  code: string;
  publisher: string;
  /** ISO date */
  ends_on: string;
  /** ISO timestamp — "Last enrolled" sort */
  enrolled_at: string;
  status: CourseStatus;
  /** true -> "You meet certificate criteria…"; false -> "You are not eligible for a certificate." */
  certificate_eligible: boolean;
}

export type OutlineItemKind = 'skill' | 'summary' | 'quiz' | 'lab';

export interface OutlineItem {
  id: string;
  title: string;
  kind: OutlineItemKind;
  completed: boolean;
}

export type OutlineSectionKind = 'overview' | 'lesson' | 'practice_exam' | 'certificate';

export interface OutlineSection {
  id: string;
  title: string;
  kind: OutlineSectionKind;
  items: OutlineItem[];
}

export interface OutlineResume {
  section_id: string;
  item_id: string;
  /** e.g. "Lesson 1 · Skill 1.4" */
  label: string;
}

export interface CourseHandout {
  id: string;
  title: string;
  url: string;
}

/**
 * Multi-role course view: staff can look at a course as themselves (`staff`), as one particular learner (`student`),
 * or as an `honor` user (a plain learner with no progress and no staff tools).
 */
export type CourseViewMode = 'staff' | 'student' | 'honor';

export interface CourseStudent {
  student_id: number;
  name: string;
  email: string;
}

/** The Course tab: where the learner left off, the lessons, and the sidebar content. */
export interface CourseOutline {
  course: LearnerCourse;
  resume: OutlineResume | null;
  sections: OutlineSection[];
  handouts: CourseHandout[];
}
