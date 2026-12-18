import type { LearnerCourseEnrollment, LearnerCourseStatus } from '@lms/types';
import type { SelectOption } from '@lms/types';

export type MyCoursesListPhase = 'loading' | 'error' | 'empty' | 'emptyFiltered' | 'ready';

export type MyCoursesStatusFilter = 'all' | LearnerCourseStatus;

export type MyCoursesSortMode = 'last_enrolled' | 'title_az';

export const MY_COURSES_STATUS_FILTER_OPTIONS: readonly SelectOption[] = [
  { value: 'all', label: 'All statuses' },
  { value: 'in_progress', label: 'In-Progress' },
  { value: 'not_started', label: 'Not Started' },
  { value: 'done', label: 'Done' },
  { value: 'not_enrolled', label: 'Not Enrolled' },
  { value: 'upgraded', label: 'Upgraded' },
];

export const MY_COURSES_SORT_OPTIONS: readonly SelectOption[] = [
  { value: 'last_enrolled', label: 'Last enrolled' },
  { value: 'title_az', label: 'Title (A–Z)' },
];

/** Which list phase the page should show (R-L01-06–10, R-L01-24). */
export function myCoursesListPhase(
  loading: boolean,
  errorMessage: string | null,
  sourceCount: number,
  visibleCount: number,
): MyCoursesListPhase {
  if (loading) return 'loading';
  if (errorMessage) return 'error';
  if (sourceCount === 0) return 'empty';
  if (visibleCount === 0) return 'emptyFiltered';
  return 'ready';
}

/** Client-side filter + sort over the loaded list (R-L01-21–23). Does not mutate `source`. */
export function applyRefine(
  source: readonly LearnerCourseEnrollment[],
  statusFilter: MyCoursesStatusFilter,
  sortMode: MyCoursesSortMode,
): LearnerCourseEnrollment[] {
  const filtered =
    statusFilter === 'all' ? [...source] : source.filter((row) => row.status === statusFilter);

  if (sortMode === 'title_az') {
    return filtered.sort((a, b) => a.title.localeCompare(b.title, undefined, { sensitivity: 'base' }));
  }
  return filtered.sort((a, b) => Date.parse(b.last_enrolled_at) - Date.parse(a.last_enrolled_at));
}

/** Primary card action label per enrollment status (R-L01-14–16). */
export function courseCardActionLabel(status: LearnerCourseStatus): string {
  switch (status) {
    case 'not_started':
      return 'Begin Course';
    case 'in_progress':
      return 'Resume';
    case 'done':
      return 'Resume Course';
    case 'not_enrolled':
      return 'View course';
    case 'upgraded':
      return 'Resume Course';
    default:
      return 'View course';
  }
}

/** Default API load ordering (last enrolled desc) — refine may re-order in memory. */
export function sortEnrollmentsForList(enrollments: readonly LearnerCourseEnrollment[]): LearnerCourseEnrollment[] {
  return applyRefine(enrollments, 'all', 'last_enrolled');
}