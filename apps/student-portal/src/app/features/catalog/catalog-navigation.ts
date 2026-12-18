/** Public marketing catalog routes (guest-safe). */
export function catalogDetailRoute(courseId: number | string): string {
  return `/courses/${encodeURIComponent(String(courseId))}`;
}

/** Apply handoff with selected catalog course id (R-C01-20, R-C01-21). */
export function applyRegisterRoute(courseId: number | string): string {
  const id = encodeURIComponent(String(courseId));
  return `/apply/register?course_id=${id}`;
}

/** Learner enrollment shell stub (relocated off `/courses/` for public catalog). */
export function courseEntryRoute(courseEntryId: string): string {
  return `/course-entry/${encodeURIComponent(courseEntryId)}`;
}