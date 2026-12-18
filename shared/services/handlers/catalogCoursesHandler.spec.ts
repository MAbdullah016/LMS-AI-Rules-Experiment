import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import '../test/index';
import { dispatch } from '../test/testRouter';
import { toEnvelope } from '../request/errorHandler';
import type {
  CatalogCourseDetailResponse,
  CatalogCoursesPageResponse,
} from '../../api/response-models/catalog-courses.response';

describe('catalogCourses test API', () => {
  it('returns only published courses sorted', async () => {
    const http = await dispatch('GET', '/api/v1/catalog/courses/', {});
    const envelope = toEnvelope<CatalogCoursesPageResponse>(http);

    assert.equal(http.status, 200);
    assert.equal(envelope.status, 'success');
    if (envelope.status !== 'success') return;

    assert.equal(envelope.data.count, 2);
    assert.ok(envelope.data.results.every((row) => row.status === 'published'));
    assert.equal(envelope.data.results[0]?.title, 'Microsoft Azure Administrator (AZ-104)');
  });

  it('allows unauthenticated catalog list', async () => {
    const http = await dispatch('GET', '/api/v1/catalog/courses/', {});
    assert.equal(http.status, 200);
  });

  it('returns published course detail by id', async () => {
    const http = await dispatch('GET', '/api/v1/catalog/courses/1/', {});
    const envelope = toEnvelope<CatalogCourseDetailResponse>(http);
    assert.equal(envelope.status, 'success');
    if (envelope.status !== 'success') return;
    assert.equal(envelope.data.id, 1);
    assert.equal(envelope.data.status, 'published');
  });
});