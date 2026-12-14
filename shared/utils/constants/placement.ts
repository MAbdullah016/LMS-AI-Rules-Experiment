import type { Placement } from '../../types/placement/placement.types';

/** PLACEHOLDER placement taken from the mockup. The test API hands this out until a real placement engine exists. */
export const PLACEMENT_SEED: Placement = {
  track: 'Students & Fresh Graduates',
  track_hours: 24,
  cohort: 'Cohort 3',
  class_code: 'SFG-07',
  start_date: '2026-12-01',
  duration_days: 30,
  waitlisted: false,
};
