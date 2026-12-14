import { ChangeDetectionStrategy, Component, inject, input, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { LmsBannerComponent, LmsButtonComponent, LmsInputComponent } from '@lms/ui';
import { signIn } from '@lms/services';
import { ROLE_LABELS } from '@lms/utils';

/** Sign in with Email or CNIC + password. */
@Component({
  selector: 'lms-sign-in',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink, LmsInputComponent, LmsButtonComponent, LmsBannerComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './sign-in.component.html',
  styleUrl: './sign-in.component.css',
})
export class SignInComponent {
  private readonly fb = inject(FormBuilder).nonNullable;
  private readonly router = inject(Router);

  /** `?created=1` — arriving here right after creating a password. */
  readonly created = input<string>();

  protected readonly submitting = signal(false);
  protected readonly formError = signal<string | null>(null);
  /** Signed in, but there is nowhere to go yet (portal not built). */
  protected readonly notice = signal<string | null>(null);

  protected readonly form = this.fb.group({
    identifier: ['', Validators.required],
    password: ['', Validators.required],
  });

  private submitAttempted = false;

  protected err(name: 'identifier' | 'password'): string | null {
    const c = this.form.controls[name];
    return c.invalid && (c.touched || this.submitAttempted) ? 'This field is required' : null;
  }

  protected async submit(): Promise<void> {
    if (this.submitting()) return;
    this.submitAttempted = true;
    this.form.markAllAsTouched();
    if (this.form.invalid) return;

    this.submitting.set(true);
    this.formError.set(null);
    this.notice.set(null);
    const res = await signIn(this.form.getRawValue());
    this.submitting.set(false);

    if (res.status === 'error') {
      this.formError.set(res.message);
      return;
    }

    const user = res.data.user;
    if (user.role === 'LEARNER' && user.first_login !== false) {
      await this.router.navigateByUrl('/orientation/overview');
    } else if (user.role === 'LEARNER') {
      await this.router.navigateByUrl('/courses'); // already did the orientation
    } else {
      this.notice.set(`Signed in as ${user.name}. The ${ROLE_LABELS[user.role].toLowerCase()} portal is not part of this app yet.`);
    }
  }
}
