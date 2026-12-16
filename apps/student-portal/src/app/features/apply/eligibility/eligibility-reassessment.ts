import type { EligibilityResult } from '@lms/types';

export type ReassessmentAffordance = {
  label: string;
  activate: () => void | Promise<void>;
};

/**
 * Server-permitted reassessment UI only (R-A02-11). Wire fields are not defined on
 * EligibilityResult yet — returns null so no affordance is shown (R-A02-13).
 */
export function reassessmentAffordance(
  result: EligibilityResult,
  activateDefault: () => void | Promise<void>,
): ReassessmentAffordance | null {
  if (result.eligible) return null;
  // Permission metadata will be read here when Applicants defines the contract.
  void activateDefault;
  return null;
}