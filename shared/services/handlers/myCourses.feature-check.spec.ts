/**
 * Feature-check exam for L01-0 API contract (not the builder colocated spec).
 * Try/See: authenticated learner enrollment list matches MyCoursesListResponse wire shape.
 */
import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import '../test/index';
import { dispatch, issueTokenPair } from '../test/testRouter';
import { toEnvelope } from '../request/errorHandler';
import type { MyCoursesListResponse } from '../../api/response-models/my-courses.response';

const REQUIRED_KEYS = [
  'enrollment_id',
  'course_id',
  'title',
  'vue_exam_number',
  'passing_grade_label',
  'status',
  'last_enrolled_at',
  'vendor_name',
  'course_entry_id',
] as const;

describe('L01-0 feature-check — GET learners/me/courses', () => {
  it('returns MyCoursesListResponse enrollments for the signed-in learner only', async () => {
    const token = issueTokenPair('user', 1).access;
    const http = await dispatch('GET', '/api/v1/learners/me/courses/', {
      headers: { authorization: `Bearer ${token}` },
    });
    const envelope = toEnvelope<MyCoursesListResponse>(http);

    assert.equal(envelope.status, 'success');
    if (envelope.status !== 'success') return;

    assert.ok(Array.isArray(envelope.data.enrollments));
    assert.ok(envelope.data.enrollments.length >= 1);

    for (const row of envelope.data.enrollments) {
      for (const key of REQUIRED_KEYS) {
        assert.ok(key in row, `missing ${key}`);
      }
      assert.notEqual(row.title, '');
      assert.ok(['not_started', 'in_progress', 'done', 'not_enrolled', 'upgraded'].includes(row.status));
    }

    assert.ok(!envelope.data.enrollments.some((r) => r.enrollment_id === 'enr-2001'));
  });
});