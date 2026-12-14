import { ChangeDetectionStrategy, Component, inject, input, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { LmsBannerComponent, LmsButtonComponent, LmsInputComponent } from '@lms/ui';
import { resetPassword } from '@lms/services';
import { ERROR_CODES, fieldErrorsOf } from '@lms/utils';
import { PASSWORD_HINT, passwordValidator, passwordsMatchValidator } from '@lms/validation';

/**
 * Reset password: the page the emailed link opens (/reset-password?token=...).
 * The token arrives as a route query param (withComponentInputBinding binds it to `token`).
 */
@Component({
  selector: 'lms-reset-password',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink, LmsInputComponent, LmsButtonComponent, LmsBannerComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './reset-password.component.html',
  styleUrl: './reset-password.component.css',
})
export class ResetPasswordComponent {
  private readonly fb = inject(FormBuilder).nonNullable;
  private readonly router = inject(Router);

  /** From the link. Missing when someone opens /reset-password directly. */
  readonly token = input<string>();

  protected readonly hint = PASSWORD_HINT;
  protected readonly submitting = signal(false);
  protected readonly formError = signal<string | null>(null);
  /** The link is unusable (unknown, used or expired): offer a new one. */
  protected readonly linkBroken = signal(false);
  protected readonly serverPasswordError = signal<string | null>(null);
  protected readonly doneMessage = signal<string | null>(null);

  protected readonly form = this.fb.group(
    {
      newPassword: ['', [Validators.required, passwordValidator]],
      confirmPassword: ['', Validators.required],
    },
    { validators: passwordsMatchValidator },
  );

  private submitAttempted = false;
  private shown(c: { touched: boolean }): boolean { return c.touched || this.submitAttempted; }

  protected newPasswordError(): string | null {
    const c = this.form.controls.newPassword;
    if (this.serverPasswordError()) return this.serverPasswordError();
    if (!this.shown(c)) return null;
    if (c.hasError('required')) return 'Enter a new password';
    if (c.hasError('password')) return this.hint;
    return null;
  }

  protected confirmError(): string | null {
    const c = this.form.controls.confirmPassword;
    if (!this.shown(c)) return null;
    if (c.hasError('required')) return 'Re-enter the new password';
    if (this.form.hasError('mismatch')) return 'Passwords do not match';
    return null;
  }

  protected async submit(): Promise<void> {
    const token = this.token();
    if (this.submitting() || !token) return;
    this.submitAttempted = true;
    this.form.markAllAsTouched();
    this.serverPasswordError.set(null);
    if (this.form.invalid) return;

    this.submitting.set(true);
    this.formError.set(null);
    const res = await resetPassword(token, this.form.controls.newPassword.value);
    this.submitting.set(false);

    if (res.status === 'success') {
      this.doneMessage.set(res.data.message);
      return;
    }
    if (res.code === ERROR_CODES.INVALID_RESET_TOKEN) this.linkBroken.set(true);
    const passwordMessage = fieldErrorsOf(res)['new_password'];
    if (passwordMessage) this.serverPasswordError.set(passwordMessage);
    else this.formError.set(res.message);
  }

  protected toSignIn(): void {
    void this.router.navigateByUrl('/sign-in');
  }

  protected toForgot(): void {
    void this.router.navigateByUrl('/forgot-password');
  }
}
