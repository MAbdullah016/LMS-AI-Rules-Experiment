import { ChangeDetectionStrategy, Component, inject, input, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { LmsBannerComponent, LmsButtonComponent, LmsInputComponent } from '@lms/ui';
import { signIn, signOut } from '@lms/services';
import { portalUrl } from '@lms/config';
import { PORTAL_LABELS, ROLE_PORTAL } from '@lms/utils';
import { LMS_APP_CONFIG } from '../../app-config';

/**
 * Sign in with Email or CNIC + password. The same page serves every role: the app's config decides where the
 * user lands, and a user whose portal is a different app is pointed to it.
 */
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
  private readonly config = inject(LMS_APP_CONFIG);

  /** `?created=1` — arriving here right after creating a password. */
  readonly created = input<string>();

  protected readonly submitting = signal(false);
  protected readonly formError = signal<string | null>(null);
  /** Signed in fine, but the account belongs to another portal (app). */
  protected readonly otherPortal = signal<{ label: string; url: string } | null>(null);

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
    this.otherPortal.set(null);
    const res = await signIn(this.form.getRawValue());
    this.submitting.set(false);

    if (res.status === 'error') {
      this.formError.set(res.message);
      return;
    }

    const user = res.data.user;
    const home = this.config.homeFor(user);
    if (home) {
      await this.router.navigateByUrl(home);
      return;
    }

    // Wrong app for this role: end the session here and point to the right portal.
    await signOut();
    const portal = ROLE_PORTAL[user.role];
    if (portal) this.otherPortal.set({ label: PORTAL_LABELS[portal], url: portalUrl(portal) });
    else this.formError.set('This account cannot sign in here.');
  }
}
