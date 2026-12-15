import type { SelectOption } from '../../types/common/option.types';

// PLACEHOLDER option lists — confirm final values with the programme team.
export const PROVINCES: readonly SelectOption[] = [
  { value: 'punjab', label: 'Punjab' },
  { value: 'sindh', label: 'Sindh' },
  { value: 'kp', label: 'Khyber Pakhtunkhwa' },
  { value: 'balochistan', label: 'Balochistan' },
  { value: 'gb', label: 'Gilgit-Baltistan' },
  { value: 'ajk', label: 'Azad Jammu & Kashmir' },
  { value: 'ict', label: 'Islamabad Capital Territory' },
];
export const GENDERS: readonly SelectOption[] = [
  { value: 'female', label: 'Female' },
  { value: 'male', label: 'Male' },
  { value: 'other', label: 'Other' },
  { value: 'na', label: 'Prefer not to say' },
];
export const DISABILITY: readonly SelectOption[] = [
  { value: 'yes', label: 'Yes' },
  { value: 'no', label: 'No' },
  { value: 'na', label: 'Prefer not to say' },
];
export const SEGMENTS: readonly SelectOption[] = [
  { value: 'student', label: 'Student' },
  { value: 'fresh-graduate', label: 'Fresh graduate' },
  { value: 'freelancer', label: 'Freelancer' },
  { value: 'government', label: 'Government official' },
  { value: 'other', label: 'Other' },
];
export const HEARD_ABOUT: readonly SelectOption[] = [
  { value: 'social', label: 'Social media' },
  { value: 'friend', label: 'Friend or colleague' },
  { value: 'institution', label: 'University or institution' },
  { value: 'message', label: 'Email or SMS' },
  { value: 'other', label: 'Other' },
];
