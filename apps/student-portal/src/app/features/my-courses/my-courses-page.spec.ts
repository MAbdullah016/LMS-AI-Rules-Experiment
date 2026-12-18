import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import type { LearnerCourseEnrollment } from '@lms/types';
import { learnerSignInDestination } from '../auth/learner-sign-in.navigation';
import { learnerMayOpenMyCourses } from './learner-session.access';
import { courseEntryRoute } from './my-courses-navigation';
import {
  applyRefine,
  courseCardActionLabel,
  myCoursesListPhase,
  sortEnrollmentsForList,
} from './my-courses-view.model';

const sample = (overrides: Partial<LearnerCourseEnrollment> = {}): LearnerCourseEnrollment => ({
  enrollment_id: 'enr-1',
  course_id: 'course-1',
  title: 'Sample course',
  vue_exam_number: 'VUE-1',
  passing_grade_label: 'Pass: 60%',
  status: 'not_started',
  last_enrolled_at: '2026-06-01',
  vendor_name: 'Pearson',
  course_entry_id: 'entry-1',
  ...overrides,
});

const multi = (): LearnerCourseEnrollment[] => [
  sample({ enrollment_id: 'a', title: 'Zebra course', status: 'not_started', last_enrolled_at: '2026-01-01' }),
  sample({ enrollment_id: 'b', title: 'Alpha course', status: 'in_progress', last_enrolled_at: '2026-12-01' }),
  sample({ enrollment_id: 'c', title: 'Beta course', status: 'done', last_enrolled_at: '2026-06-01' }),
];

describe('My Courses view model', () => {
  it('shows loading, error, empty, emptyFiltered, and ready phases', () => {
    assert.equal(myCoursesListPhase(true, null, 0, 0), 'loading');
    assert.equal(myCoursesListPhase(false, 'Failed', 1, 1), 'error');
    assert.equal(myCoursesListPhase(false, null, 0, 0), 'empty');
    assert.equal(myCoursesListPhase(false, null, 3, 0), 'emptyFiltered');
    assert.equal(myCoursesListPhase(false, null, 3, 2), 'ready');
  });

  it('maps not started and in progress to the required action labels', () => {
    assert.equal(courseCardActionLabel('not_started'), 'Begin Course');
    assert.equal(courseCardActionLabel('in_progress'), 'Resume');
    assert.equal(courseCardActionLabel('done'), 'Resume Course');
  });

  it('filters by status without changing the source list (R-L01-23, R-L01-27)', () => {
    const source = multi();
    const before = source.map((r) => r.enrollment_id);
    const filtered = applyRefine(source, 'in_progress', 'last_enrolled');
    assert.deepEqual(
      source.map((r) => r.enrollment_id),
      before,
    );
    assert.equal(filtered.length, 1);
    assert.equal(filtered[0]?.status, 'in_progress');
  });

  it('sorts by title A–Z and by last enrolled', () => {
    const byTitle = applyRefine(multi(), 'all', 'title_az');
    assert.equal(byTitle[0]?.title, 'Alpha course');
    assert.equal(byTitle[2]?.title, 'Zebra course');

    const byDate = applyRefine(multi(), 'all', 'last_enrolled');
    assert.equal(byDate[0]?.enrollment_id, 'b');
  });

  it('empty filter result is detectable for the empty-filter message (R-L01-24)', () => {
    const source = multi();
    const none = applyRefine(source, 'upgraded', 'last_enrolled');
    assert.equal(none.length, 0);
    assert.equal(myCoursesListPhase(false, null, source.length, none.length), 'emptyFiltered');
  });

  it('sorts enrollments by last enrolled descending via default helper', () => {
    const sorted = sortEnrollmentsForList([
      { ...sample({ enrollment_id: 'a' }), last_enrolled_at: '2026-01-01' },
      { ...sample({ enrollment_id: 'b' }), last_enrolled_at: '2026-12-01' },
    ]);
    assert.equal(sorted[0]?.enrollment_id, 'b');
  });
});

describe('L01-2 navigation targets', () => {
  it('sends first-login learners to orientation and returning learners to My Courses', () => {
    assert.equal(learnerSignInDestination(true), '/orientation/overview');
    assert.equal(learnerSignInDestination(undefined), '/orientation/overview');
    assert.equal(learnerSignInDestination(false), '/my-courses');
  });

  it('builds course entry stub routes from course_entry_id', () => {
    assert.equal(courseEntryRoute('entry-ai-foundations-1'), '/course-entry/entry-ai-foundations-1');
  });
});

describe('learner session guard', () => {
  it('allows only learners (R-L01-04)', () => {
    assert.equal(learnerMayOpenMyCourses('LEARNER'), true);
    assert.equal(learnerMayOpenMyCourses(undefined), false);
    assert.equal(learnerMayOpenMyCourses('APPLICANT'), false);
    assert.equal(learnerMayOpenMyCourses('ADMIN'), false);
  });
});