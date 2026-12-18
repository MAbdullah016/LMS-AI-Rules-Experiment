import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import '../test/index';
import { dispatch, issueTokenPair } from '../test/testRouter';
import { toEnvelope } from '../request/errorHandler';
import type { MyCoursesListResponse } from '../../api/response-models/my-courses.response';

describe('myCourses test API', () => {
  it('returns enrollments for the authenticated learner', async () => {
    const token = issueTokenPair('user', 1).access;
    const http = await dispatch('GET', '/api/v1/learners/me/courses/', {
      headers: { authorization: `Bearer ${token}` },
    });
    const envelope = toEnvelope<MyCoursesListResponse>(http);

    assert.equal(http.status, 200);
    assert.equal(envelope.status, 'success');
    if (envelope.status !== 'success') return;

    assert.ok(envelope.data.enrollments.length >= 2);
    assert.ok(envelope.data.enrollments.every((row) => row.title.length > 0));
    assert.ok(envelope.data.enrollments.some((row) => row.status === 'not_started'));
    assert.ok(!envelope.data.enrollments.some((row) => row.enrollment_id === 'enr-2001'));
  });

  it('returns only the signed-in learner rows', async () => {
    const token = issueTokenPair('user', 3).access;
    const http = await dispatch('GET', '/api/v1/learners/me/courses/', {
      headers: { authorization: `Bearer ${token}` },
    });
    const envelope = toEnvelope<MyCoursesListResponse>(http);
    assert.equal(envelope.status, 'success');
    if (envelope.status !== 'success') return;
    assert.equal(envelope.data.enrollments.length, 1);
    assert.equal(envelope.data.enrollments[0]?.enrollment_id, 'enr-2001');
  });

  it('rejects unauthenticated requests', async () => {
    const http = await dispatch('GET', '/api/v1/learners/me/courses/', {});
    assert.equal(http.status, 401);
  });
});