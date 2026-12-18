import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import type { CatalogCourse } from '@lms/types';
import { applyRegisterRoute, catalogDetailRoute } from './catalog-navigation';
import {
  catalogDetailPhase,
  isCatalogCourseNotAvailable,
} from './catalog-detail-view.model';

const sample = (overrides: Partial<CatalogCourse> = {}): CatalogCourse => ({
  id: 1,
  title: 'Beta track',
  vendor_name: 'Microsoft',
  vue_exam_number: 'AZ-104',
  passing_grade_label: '700/1000',
  description: 'Full description',
  sort_order: 0,
  status: 'published',
  ...overrides,
});

describe('Catalog detail view model', () => {
  it('shows loading, ready, error, and not-found phases', () => {
    assert.equal(catalogDetailPhase(true, null, false, null), 'loading');
    assert.equal(catalogDetailPhase(false, null, true, null), 'notFound');
    assert.equal(catalogDetailPhase(false, null, false, 'Failed'), 'error');
    assert.equal(catalogDetailPhase(false, sample(), false, null), 'ready');
  });

  it('detects not-available provider errors', () => {
    assert.equal(
      isCatalogCourseNotAvailable('VALIDATION_ERROR', 'Course is not available.'),
      true,
    );
    assert.equal(isCatalogCourseNotAvailable('SERVER_ERROR', 'Timeout'), false);
  });
});

describe('Catalog navigation (detail)', () => {
  it('builds catalog detail path', () => {
    assert.equal(catalogDetailRoute(42), '/courses/42');
  });

  it('builds apply register query from detail context', () => {
    assert.equal(applyRegisterRoute(1), '/apply/register?course_id=1');
  });
});