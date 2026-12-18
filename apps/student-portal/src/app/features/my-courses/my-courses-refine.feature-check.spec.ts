/**
 * Feature-check exam for L01-1 Refine (not the builder colocated spec).
 * Asserts Try/See: in-memory filter/sort; source enrollments unchanged.
 */
import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import type { LearnerCourseEnrollment } from '@lms/types';
import { applyRefine } from './my-courses-view.model';

const row = (id: string, title: string, status: LearnerCourseEnrollment['status']): LearnerCourseEnrollment => ({
  enrollment_id: id,
  course_id: `c-${id}`,
  title,
  vue_exam_number: null,
  passing_grade_label: 'Pass',
  status,
  last_enrolled_at: '2026-05-01',
  vendor_name: null,
  course_entry_id: `e-${id}`,
});

describe('L01-1 feature-check — applyRefine', () => {
  it('filters and sorts in memory without mutating source (R-L01-23, R-L01-27)', () => {
    const source = [
      row('1', 'Zulu', 'not_started'),
      row('2', 'Alpha', 'in_progress'),
      row('3', 'Mike', 'done'),
    ];
    const idsBefore = source.map((r) => r.enrollment_id);

    const visible = applyRefine(source, 'in_progress', 'title_az');
    assert.deepEqual(
      source.map((r) => r.enrollment_id),
      idsBefore,
    );
    assert.equal(visible.length, 1);
    assert.equal(visible[0]?.title, 'Alpha');
    assert.equal(source.length, 3);
  });
});