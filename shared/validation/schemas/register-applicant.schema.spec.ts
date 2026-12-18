import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import { validateRegisterApplicant } from './register-applicant.schema';

const validBody = {
  name: 'Test Guest',
  cnic: '35202-1234567-8',
  email: 'guest@example.com',
  mobile: '0300-1234567',
  province: 'punjab',
  gender: 'male',
  segment: 'student',
  heard_about: 'social',
  course_id: 42,
};

describe('validateRegisterApplicant', () => {
  it('accepts valid payload including course_id', () => {
    assert.deepEqual(validateRegisterApplicant(validBody), {});
  });

  it('requires course_id', () => {
    const { course_id: _omit, ...without } = validBody;
    const errors = validateRegisterApplicant(without);
    assert.equal(errors['course_id'], 'This field is required');
  });

  it('rejects non-positive course_id', () => {
    const errors = validateRegisterApplicant({ ...validBody, course_id: 0 });
    assert.equal(errors['course_id'], 'Enter a valid course id');
  });
});