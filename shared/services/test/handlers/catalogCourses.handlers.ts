import type { CatalogCourse } from '../../../types/course/catalog-course.types';
import type { CatalogCoursesPageResponse } from '../../../api/response-models/catalog-courses.response';
import { readJSON } from '../db';
import { registerRoute } from '../testRouter';

interface CatalogCoursesDb {
  courses: CatalogCourse[];
}

const loadDb = (): CatalogCoursesDb =>
  readJSON<CatalogCoursesDb>('catalog_courses.json', { courses: [] });

function publishedOrdered(courses: CatalogCourse[]): CatalogCourse[] {
  return courses
    .filter((row) => row.status === 'published')
    .sort((a, b) => {
      if (a.sort_order !== b.sort_order) return a.sort_order - b.sort_order;
      return a.title.localeCompare(b.title);
    });
}

function parsePagination(params: Record<string, string>): { limit: number; offset: number } {
  const limit = Math.min(100, Math.max(1, Number(params['limit'] ?? 50) || 50));
  const offset = Math.max(0, Number(params['offset'] ?? 0) || 0);
  return { limit, offset };
}

// GET /api/v1/catalog/courses/
registerRoute(
  'GET',
  '/api/v1/catalog/courses/',
  ({ body }) => {
  const query = (body['params'] ?? {}) as Record<string, string>;
  const { limit, offset } = parsePagination(query);
  const ordered = publishedOrdered(loadDb().courses);
  const page = ordered.slice(offset, offset + limit);
  const payload: CatalogCoursesPageResponse = {
    count: ordered.length,
    limit,
    offset,
    results: page,
  };
  return { status: 200, body: payload };
  },
  { requireAuth: false },
);

// GET /api/v1/catalog/courses/:id/
registerRoute(
  'GET',
  '/api/v1/catalog/courses/:courseId/',
  ({ params }) => {
  const rawId = params?.courseId;
  const courseId = Number(rawId);
  if (!Number.isFinite(courseId)) {
    return { status: 400, body: { code: 'VALIDATION_ERROR', message: 'Course is not available.' } };
  }

  const row = loadDb().courses.find((c) => c.id === courseId);
  if (!row || row.status !== 'published') {
    return { status: 400, body: { code: 'VALIDATION_ERROR', message: 'Course is not available.' } };
  }

  return { status: 200, body: row };
  },
  { requireAuth: false },
);