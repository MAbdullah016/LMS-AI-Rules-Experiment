/**
 * Colocated unit checks for eligibility helpers (Node tsx — no Karma in repo).
 * Run: npm run test:eligibility-reassessment
 */
import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import { reassessmentAffordance } from './eligibility-reassessment';
import type { EligibilityResult } from '@lms/types';

const ineligible: EligibilityResult = {
  eligible: false,
  application_status: 'NOT_ELIGIBLE',
  reason: 'No match',
  notified_via: 'EMAIL',
};

describe('eligibility reassessment gating (R-A02-11, R-A02-13)', () => {
  it('returns null when wire has no reassessment permission (mock today)', () => {
    const affordance = reassessmentAffordance(ineligible, () => {});
    assert.equal(affordance, null);
  });

  it('returns null for eligible outcomes', () => {
    const eligible: EligibilityResult = {
      eligible: true,
      application_status: 'REGISTERED',
      reason: null,
      notified_via: null,
    };
    assert.equal(reassessmentAffordance(eligible, () => {}), null);
  });
});