/**
 * Feature-check exam for L01-2 navigation (not the builder colocated spec).
 */
import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import { learnerSignInDestination } from '../auth/learner-sign-in.navigation';
import { courseEntryRoute } from './my-courses-navigation';

describe('L01-2 feature-check — navigation', () => {
  it('routes returning learners to My Courses and others to orientation', () => {
    assert.equal(learnerSignInDestination(false), '/my-courses');
    assert.equal(learnerSignInDestination(true), '/orientation/overview');
  });

  it('builds stub path from enrollment course_entry_id', () => {
    assert.equal(courseEntryRoute('entry-data-literacy-1'), '/course-entry/entry-data-literacy-1');
  });
});