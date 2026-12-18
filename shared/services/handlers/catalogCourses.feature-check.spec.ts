/**
 * Feature-check exam for C012-0 / C012-1 — public catalog list + detail wire.
 */
import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import '../test/index';
import { dispatch } from '../test/testRouter';
import { toEnvelope } from '../request/errorHandler';
import type {
  CatalogCourseDetailResponse,
  CatalogCoursesPageResponse,
} from '../../api/response-models/catalog-courses.response';

const CATALOG_KEYS = [
  'id',
  'title',
  'vendor_name',
  'vue_exam_number',
  'passing_grade_label',
  'description',
  'sort_order',
  'status',
] as const;

describe('C012-0 feature-check — GET catalog/courses', () => {
  it('returns CatalogCoursesPageResponse with published rows only', async () => {
    const http = await dispatch('GET', '/api/v1/catalog/courses/', {});
    const envelope = toEnvelope<CatalogCoursesPageResponse>(http);

    assert.equal(envelope.status, 'success');
    if (envelope.status !== 'success') return;

    assert.equal(envelope.data.count, 2);
    assert.ok(envelope.data.results.every((row) => row.status === 'published'));

    for (const row of envelope.data.results) {
      for (const key of CATALOG_KEYS) {
        assert.ok(key in row, `missing ${key}`);
      }
    }

    assert.equal(
      envelope.data.results[0]?.title,
      'Microsoft Azure Administrator (AZ-104)',
    );
  });

  it('rejects draft id on detail', async () => {
    const http = await dispatch('GET', '/api/v1/catalog/courses/3/', {});
    assert.equal(http.status, 400);
  });

  it('returns published CatalogCourseDetailResponse by id (C012-1)', async () => {
    const http = await dispatch('GET', '/api/v1/catalog/courses/1/', {});
    const envelope = toEnvelope<CatalogCourseDetailResponse>(http);
    assert.equal(envelope.status, 'success');
    if (envelope.status !== 'success') return;
    assert.equal(envelope.data.id, 1);
    assert.equal(envelope.data.description, 'Prepare for the Azure administrator certification.');
  });
});