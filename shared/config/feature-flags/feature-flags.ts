export const FEATURE_FLAGS = {
  /** Sign-in screen (S1) is not built yet. */
  SIGN_IN: false,
  /** Re-apply / appeal after "not eligible" — "to be decided" in the spec. */
  APPEAL_AFTER_INELIGIBLE: false,
  /** Learner orientation (S2) is not built yet. */
  ORIENTATION: false,
} as const;

export type FeatureFlag = keyof typeof FEATURE_FLAGS;
