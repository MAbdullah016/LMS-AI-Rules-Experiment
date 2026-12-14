import { AbstractControl, ValidationErrors, ValidatorFn } from '@angular/forms';

export const CNIC_PATTERN = /^\d{5}-\d{7}-\d$/;
export const PK_MOBILE_PATTERN = /^03\d{2}-\d{7}$/;

export const cnicValidator: ValidatorFn = (c: AbstractControl): ValidationErrors | null =>
  !c.value || CNIC_PATTERN.test(c.value) ? null : { cnic: true };

export const pkMobileValidator: ValidatorFn = (c: AbstractControl): ValidationErrors | null =>
  !c.value || PK_MOBILE_PATTERN.test(c.value) ? null : { pkMobile: true };

export const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/** True when the value is a plain mobile number (digits/hyphens only). */
export function looksLikeMobile(v: string): boolean {
  return /^[\d\s-]+$/.test(v.trim());
}

/** "Email / Mobile" — accepts either a valid email OR a valid 03XX-XXXXXXX mobile. */
export const emailOrMobileValidator: ValidatorFn = (c: AbstractControl): ValidationErrors | null => {
  const v = String(c.value ?? '').trim();
  if (!v) return null; // required is handled separately
  if (looksLikeMobile(v)) return PK_MOBILE_PATTERN.test(v) ? null : { pkMobile: true };
  return EMAIL_PATTERN.test(v) ? null : { email: true };
};

/** Splits the single contact value into the field it actually is. */
export function splitContact(v: string): { email: string; mobile: string } {
  const t = v.trim();
  return looksLikeMobile(t) ? { email: '', mobile: t } : { email: t, mobile: '' };
}
