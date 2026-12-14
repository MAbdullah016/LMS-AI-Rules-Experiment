/** Generic form-validation primitives. Frontend checks are UX-only — the backend re-validates everything. */
export function isRequired(value: unknown): boolean {
  return value !== undefined && value !== null && String(value).trim().length > 0;
}

export function isPositiveInteger(value: unknown): boolean {
  return Number.isInteger(Number(value)) && Number(value) > 0;
}

export function isValidEmail(value: string): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}
