import type { CatalogCourse } from '@lms/types';

export type CatalogDetailPhase = 'loading' | 'ready' | 'error' | 'notFound';

export function catalogDetailPhase(
  loading: boolean,
  course: CatalogCourse | null,
  notAvailable: boolean,
  error: string | null,
): CatalogDetailPhase {
  if (loading) return 'loading';
  if (notAvailable) return 'notFound';
  if (error) return 'error';
  if (course) return 'ready';
  return 'notFound';
}

/** Maps provider not-available envelopes to DetailNotFound (R-C01-19, R-C01-24). */
export function isCatalogCourseNotAvailable(
  code: string | undefined,
  message: string | undefined,
): boolean {
  if (code === 'VALIDATION_ERROR') return true;
  const text = (message ?? '').toLowerCase();
  return text.includes('not available');
}