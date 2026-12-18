import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { AbstractControl, FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { LmsBackButtonComponent, LmsButtonComponent, LmsInputComponent, LmsRadioCollapseComponent } from '@lms/ui';
import {
  DISABILITY, ERROR_CODES, GENDERS, HEARD_ABOUT, PROVINCES, SEGMENTS, fieldErrorsOf,
} from '@lms/utils';
import { cnicValidator, emailValidator, pkMobileValidator } from '@lms/validation';
import { registerApplicant } from '@lms/services';
import type { ErrorEnvelope } from '@lms/api';
import type { ApplicantRegistration } from '@lms/types';
import { ApplyFlowService } from '../apply-flow.service';

type FieldName = 'fullName' | 'cnic' | 'email' | 'mobile' | 'province' | 'gender' | 'disability' | 'segment' | 'heardAbout';

/** API field name (snake_case) -> form control. */
const SERVER_FIELD: Record<string, FieldName> = {
  name: 'fullName', cnic: 'cnic', email: 'email', mobile: 'mobile',
  province: 'province', gender: 'gender', disability: 'disability', segment: 'segment', heard_about: 'heardAbout',
};

/** Apply (registration form). Submits through registerApplicant(); registration also signs the applicant in. */
@Component({
  selector: 'lms-register',
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink, LmsInputComponent, LmsRadioCollapseComponent, LmsButtonComponent, LmsBackButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './register.component.html',
  styleUrl: './register.component.css',
})
export class RegisterComponent {
  private readonly fb = inject(FormBuilder).nonNullable;
  private readonly router = inject(Router);
  private readonly route = inject(ActivatedRoute);
  private readonly flow = inject(ApplyFlowService);

  protected readonly provinces = PROVINCES;
  protected readonly genders = GENDERS;
  protected readonly disability = DISABILITY;
  protected readonly segments = SEGMENTS;
  protected readonly heardAbout = HEARD_ABOUT;

  protected readonly submitting = signal(false);
  /** Errors the server returned, by form control (duplicate CNIC, validation failures…). */
  protected readonly serverErrors = signal<Partial<Record<FieldName, string>>>({});
  /** A problem that isn't tied to a field (server down, unexpected error). */
  protected readonly formError = signal<string | null>(null);

  protected readonly form = this.fb.group({
    fullName: ['', [Validators.required, Validators.minLength(3)]],
    cnic: ['', [Validators.required, cnicValidator]],
    email: ['', [Validators.required, emailValidator]],
    mobile: ['', pkMobileValidator], // optional
    province: ['', Validators.required],
    gender: ['', Validators.required],
    disability: [''], // optional
    segment: ['', Validators.required],
    heardAbout: ['', Validators.required],
  });

  private submitAttempted = false;

  constructor() {
    this.flow.step.set(1);
    // Editing anything clears the server's complaints so they don't linger on corrected fields.
    this.form.valueChanges.pipe(takeUntilDestroyed()).subscribe(() => {
      if (Object.keys(this.serverErrors()).length > 0) this.serverErrors.set({});
      if (this.formError()) this.formError.set(null);
    });
  }

  /** Error text for a control: the server's message first, then local validation once touched or submitted. */
  protected err(name: FieldName): string | null {
    const fromServer = this.serverErrors()[name];
    if (fromServer) return fromServer;

    const c: AbstractControl = this.form.controls[name];
    if (!c.invalid || !(c.touched || this.submitAttempted)) return null;
    if (c.hasError('required')) return 'This field is required';
    if (c.hasError('minlength')) return 'Enter your full name as on your CNIC';
    if (c.hasError('cnic')) return 'Use the format 00000-0000000-0';
    if (c.hasError('email')) return 'Enter a valid email address';
    if (c.hasError('pkMobile')) return 'Mobile must look like 03XX-XXXXXXX';
    return 'Invalid value';
  }

  protected async submit(): Promise<void> {
    if (this.submitting()) return;
    this.submitAttempted = true;
    this.form.markAllAsTouched();
    if (this.form.invalid) {
      this.focusFirstInvalid();
      return;
    }

    const rawCourseId = this.route.snapshot.queryParamMap.get('course_id');
    const courseId = rawCourseId != null ? Number(rawCourseId) : NaN;
    if (!Number.isInteger(courseId) || courseId <= 0) {
      this.formError.set('Choose a course from the catalog before applying.');
      return;
    }

    const payload: ApplicantRegistration = {
      ...this.form.getRawValue(),
      courseId,
    };

    this.submitting.set(true);
    this.formError.set(null);
    this.serverErrors.set({});
    const res = await registerApplicant(payload);
    this.submitting.set(false);

    if (res.status === 'success') {
      this.flow.applicant.set(payload);
      await this.router.navigateByUrl('/apply/eligibility');
      return;
    }
    this.showServerError(res);
  }

  private showServerError(res: ErrorEnvelope): void {
    const errors: Partial<Record<FieldName, string>> = {};

    for (const [apiField, message] of Object.entries(fieldErrorsOf(res))) {
      const control = SERVER_FIELD[apiField];
      if (control && !errors[control]) errors[control] = message;
    }
    if (res.code === ERROR_CODES.DUPLICATE_CNIC) errors.cnic = res.message;
    else if (res.code === ERROR_CODES.DUPLICATE_EMAIL) errors.email = res.message;
    else if (res.code === ERROR_CODES.DUPLICATE_MOBILE) errors.mobile = res.message;

    this.serverErrors.set(errors);
    if (Object.keys(errors).length === 0) this.formError.set(res.message);
    else this.focusFirstInvalid();
  }

  private focusFirstInvalid(): void {
    setTimeout(() => document.querySelector<HTMLElement>('[aria-invalid="true"]')?.focus());
  }

  protected back(): void {
    void this.router.navigateByUrl('/sign-in');
  }
}
