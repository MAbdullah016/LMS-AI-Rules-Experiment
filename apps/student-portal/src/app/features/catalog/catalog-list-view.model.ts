import type { CatalogCourse } from '@lms/types';

export type CatalogListPhase = 'loading' | 'ready' | 'empty' | 'error';

export function catalogListPhase(
  loading: boolean,
  error: string | null,
  publishedCount: number,
): CatalogListPhase {
  if (loading) return 'loading';
  if (error) return 'error';
  if (publishedCount === 0) return 'empty';
  return 'ready';
}

/** R-C01-13 — API sort_order ascending, title tie-break. */
export function orderCatalogCourses(
  courses: readonly CatalogCourse[],
): CatalogCourse[] {
  return [...courses].sort((a, b) => {
    if (a.sort_order !== b.sort_order) return a.sort_order - b.sort_order;
    return a.title.localeCompare(b.title);
  });
}