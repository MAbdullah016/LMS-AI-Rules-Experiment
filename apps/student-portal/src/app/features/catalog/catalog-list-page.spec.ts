import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import type { CatalogCourse } from '@lms/types';
import { applyRegisterRoute, catalogDetailRoute } from './catalog-navigation';
import { catalogListPhase, orderCatalogCourses } from './catalog-list-view.model';

const sample = (overrides: Partial<CatalogCourse> = {}): CatalogCourse => ({
  id: 1,
  title: 'Beta track',
  vendor_name: 'Microsoft',
  vue_exam_number: 'AZ-104',
  passing_grade_label: '700/1000',
  description: null,
  sort_order: 2,
  status: 'published',
  ...overrides,
});

describe('Catalog list view model', () => {
  it('shows loading, error, empty, and ready phases', () => {
    assert.equal(catalogListPhase(true, null, 0), 'loading');
    assert.equal(catalogListPhase(false, 'Failed', 1), 'error');
    assert.equal(catalogListPhase(false, null, 0), 'empty');
    assert.equal(catalogListPhase(false, null, 2), 'ready');
  });

  it('orders by sort_order then title', () => {
    const ordered = orderCatalogCourses([
      sample({ id: 1, title: 'Zed', sort_order: 1 }),
      sample({ id: 2, title: 'Alpha', sort_order: 1 }),
      sample({ id: 3, title: 'First', sort_order: 0 }),
    ]);
    assert.equal(ordered[0]?.id, 3);
    assert.equal(ordered[1]?.title, 'Alpha');
    assert.equal(ordered[2]?.title, 'Zed');
  });
});

describe('Catalog navigation', () => {
  it('builds apply register query for course_id', () => {
    assert.equal(applyRegisterRoute(42), '/apply/register?course_id=42');
  });

  it('builds catalog detail route for View (R-C01-14)', () => {
    assert.equal(catalogDetailRoute(7), '/courses/7');
  });
});