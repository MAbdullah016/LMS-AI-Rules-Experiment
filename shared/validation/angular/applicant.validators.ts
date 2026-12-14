import { AbstractControl, ValidationErrors, ValidatorFn } from '@angular/forms';
import { isValidEmail } from '../../utils/validation/validation';
import { isValidCnic, isValidPkMobile } from '../rules/applicant.rules';

/** Angular wrappers around the framework-free rules (browser only — never import from the Node test API). */
export const cnicValidator: ValidatorFn = (c: AbstractControl): ValidationErrors | null =>
  !c.value || isValidCnic(c.value) ? null : { cnic: true };

export const emailValidator: ValidatorFn = (c: AbstractControl): ValidationErrors | null =>
  !c.value || isValidEmail(String(c.value).trim()) ? null : { email: true };

/** Mobile is optional: an empty value is fine, a filled one must look like 03XX-XXXXXXX. */
export const pkMobileValidator: ValidatorFn = (c: AbstractControl): ValidationErrors | null =>
  !c.value || isValidPkMobile(String(c.value).trim()) ? null : { pkMobile: true };
