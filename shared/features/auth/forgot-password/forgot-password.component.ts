import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { LmsBackButtonComponent, LmsBannerComponent, LmsButtonComponent, LmsInputComponent } from '@lms/ui';
import { requestPasswordReset } from '@lms/services';
import { CURRENT_ENV, ENV } from '@lms/config';

/** Forgot password: ask for the Email or CNIC, then confirm that a reset link was sent. */
@Component({
  selector: 'lms-forgot-password',
  standalone: true,
  imports: [ReactiveFormsModule, LmsInputComponent, LmsButtonComponent, LmsBackButtonComponent, LmsBannerComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './forgot-password.component.html',
  styleUrl: './forgot-password.component.css',
})
export class ForgotPasswordComponent {
  private readonly fb = inject(FormBuilder).nonNullable;
  private readonly router = inject(Router);

  protected readonly submitting = signal(false);
  protected readonly formError = signal<string | null>(null);
  /** The server's confirmation message; set once the request succeeded. */
  protected readonly sentMessage = signal<string | null>(null);
  /** Test API only: the link that would have been emailed, so it can be followed without an inbox. */
  protected readonly devLink = signal<string | null>(null);

  protected readonly form = this.fb.group({ identifier: ['', Validators.required] });
  private submitAttempted = false;

  protected err(): string | null {
    const c = this.form.controls.identifier;
    return c.invalid && (c.touched || this.submitAttempted) ? 'Enter your email or CNIC' : null;
  }

  protected async submit(): Promise<void> {
    if (this.submitting()) return;
    this.submitAttempted = true;
    this.form.markAllAsTouched();
    if (this.form.invalid) return;

    this.submitting.set(true);
    this.formError.set(null);
    const res = await requestPasswordReset(this.form.controls.identifier.value);
    this.submitting.set(false);

    if (res.status === 'success') {
      this.sentMessage.set(res.data.message);
      if (ENV[CURRENT_ENV].USE_TEST_API) this.devLink.set(res.data.dev_reset_link ?? null);
    }
    else this.formError.set(res.message);
  }

  protected toSignIn(): void {
    void this.router.navigateByUrl('/sign-in');
  }
}
