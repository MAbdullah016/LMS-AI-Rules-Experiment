import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { LmsButtonComponent, LmsInputComponent } from '@lms/ui';
import { createPassword, signOut } from '@lms/services';
import { ERROR_CODES, fieldErrorsOf } from '@lms/utils';
import { PASSWORD_HINT, passwordValidator, passwordsMatchValidator } from '@lms/validation';
import { ApplyFlowService } from '../apply-flow.service';

/**
 * Create password: the last application step. Enrolment is confirmed, so the applicant now sets the password
 * of their new account. Afterwards they are signed out of the application and sent to Sign in.
 */
@Component({
  selector: 'lms-create-password',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink, LmsInputComponent, LmsButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './create-password.component.html',
  styleUrl: './create-password.component.css',
})
export class CreatePasswordComponent {
  private readonly fb = inject(FormBuilder).nonNullable;
  private readonly router = inject(Router);
  private readonly flow = inject(ApplyFlowService);

  protected readonly hint = PASSWORD_HINT;
  protected readonly submitting = signal(false);
  protected readonly formError = signal<string | null>(null);
  protected readonly accountExists = signal(false);
  protected readonly serverPasswordError = signal<string | null>(null);

  protected readonly form = this.fb.group(
    {
      newPassword: ['', [Validators.required, passwordValidator]],
      confirmPassword: ['', Validators.required],
    },
    { validators: passwordsMatchValidator },
  );

  private submitAttempted = false;
  private shown(c: { touched: boolean }): boolean { return c.touched || this.submitAttempted; }

  constructor() { this.flow.step.set(6); }

  protected newPasswordError(): string | null {
    const c = this.form.controls.newPassword;
    if (this.serverPasswordError()) return this.serverPasswordError();
    if (!this.shown(c)) return null;
    if (c.hasError('required')) return 'Enter a password';
    if (c.hasError('password')) return this.hint;
    return null;
  }

  protected confirmError(): string | null {
    const c = this.form.controls.confirmPassword;
    if (!this.shown(c)) return null;
    if (c.hasError('required')) return 'Re-enter the password';
    if (this.form.hasError('mismatch')) return 'Passwords do not match';
    return null;
  }

  protected async submit(): Promise<void> {
    if (this.submitting()) return;
    this.submitAttempted = true;
    this.form.markAllAsTouched();
    this.serverPasswordError.set(null);
    if (this.form.invalid) return;

    this.submitting.set(true);
    this.formError.set(null);
    const res = await createPassword(this.form.controls.newPassword.value);
    this.submitting.set(false);

    if (res.status === 'success') {
      await signOut(); // the application session ends here; the learner signs in with the new password
      this.flow.reset();
      await this.router.navigateByUrl('/sign-in?created=1');
      return;
    }
    if (res.code === ERROR_CODES.ACCOUNT_EXISTS) this.accountExists.set(true);
    const passwordMessage = fieldErrorsOf(res)['password'];
    if (passwordMessage) this.serverPasswordError.set(passwordMessage);
    else this.formError.set(res.message);
  }
}
