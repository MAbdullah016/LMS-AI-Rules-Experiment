/** PLACEHOLDER password policy — the spec does not define one. Confirm with the programme / backend team. */
export const PASSWORD_MIN_LENGTH = 8;
export const PASSWORD_HINT = `Use at least ${PASSWORD_MIN_LENGTH} characters, with a letter and a number.`;

export type PasswordIssue = 'minlength' | 'letter' | 'digit';

/** First policy problem with a password, or null when it is acceptable. */
export function passwordIssue(value: string): PasswordIssue | null {
  if (value.length < PASSWORD_MIN_LENGTH) return 'minlength';
  if (!/[A-Za-z]/.test(value)) return 'letter';
  if (!/\d/.test(value)) return 'digit';
  return null;
}
