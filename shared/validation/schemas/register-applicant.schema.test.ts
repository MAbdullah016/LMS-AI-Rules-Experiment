import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import { validateRegisterApplicant } from './register-applicant.schema';

const valid = {
  full_name: 'Sample Applicant',
  cnic: '35202-1234567-1',
  email: 'you@example.com',
  mobile: '',
  province: 'Punjab',
  gender: 'Male',
  disability: '',
  segment: 'Student',
  heard_about: 'Social media',
};

describe('validateRegisterApplicant', () => {
  it('returns no errors for a valid body', () => {
    assert.deepEqual(validateRegisterApplicant(valid), {});
  });

  it('requires core fields', () => {
    const errors = validateRegisterApplicant({});
    assert.equal(errors['full_name'], 'This field is required');
    assert.equal(errors['cnic'], 'This field is required');
    assert.equal(errors['email'], 'This field is required');
  });

  it('rejects invalid CNIC format', () => {
    const errors = validateRegisterApplicant({ ...valid, cnic: 'bad' });
    assert.equal(errors['cnic'], 'Use the format 00000-0000000-0');
  });

  it('rejects invalid mobile when provided', () => {
    const errors = validateRegisterApplicant({ ...valid, mobile: '123' });
    assert.equal(errors['mobile'], 'Mobile must look like 03XX-XXXXXXX');
  });

  it('rejects invalid email format', () => {
    const errors = validateRegisterApplicant({ ...valid, email: 'not-an-email' });
    assert.equal(errors['email'], 'Enter a valid email address');
  });
});