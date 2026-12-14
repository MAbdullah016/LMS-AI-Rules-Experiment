import { AbstractControl, ValidationErrors, ValidatorFn } from '@angular/forms';
import { passwordIssue } from '../rules/password.rules';

export const passwordValidator: ValidatorFn = (c: AbstractControl): ValidationErrors | null =>
  !c.value || !passwordIssue(String(c.value)) ? null : { password: true };

/** Form-group validator: `newPassword` and `confirmPassword` must be equal. */
export const passwordsMatchValidator: ValidatorFn = (group: AbstractControl): ValidationErrors | null => {
  const a = group.get('newPassword')?.value as string | undefined;
  const b = group.get('confirmPassword')?.value as string | undefined;
  return a && b && a !== b ? { mismatch: true } : null;
};
