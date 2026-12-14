import { Injectable, signal } from '@angular/core';
import { tokenStore } from '@lms/services';
import type { ApplicantRegistration, ApplicationStatus, Enrolment, Placement } from '@lms/types';

/**
 * In-memory UI state for the apply flow. The data itself lives on the server (reached through
 * @lms/services handlers); this only carries what pages hand to each other. Resets on refresh,
 * like the auth session in tokenStore, and the guards send a refreshed browser back to Register.
 */
@Injectable({ providedIn: 'root' })
export class ApplyFlowService {
  constructor() {
    // Signing out (or the application session ending) forgets everything.
    tokenStore.onSessionChange(() => { if (!tokenStore.hasSession()) this.reset(); });
  }

  /** 1-based step shown in the shell stepper. 6 = every step complete. */
  readonly step = signal(1);
  readonly applicant = signal<ApplicantRegistration | null>(null);
  /** The application's status as the server last reported it. null until the application is submitted. */
  readonly applicationStatus = signal<ApplicationStatus | null>(null);
  /** Needs-assessment answers keyed by question id. */
  readonly answers = signal<Record<string, string>>({});
  readonly placement = signal<Placement | null>(null);
  readonly enrolment = signal<Enrolment | null>(null);

  /** Forget everything (sign out). */
  reset(): void {
    this.step.set(1);
    this.applicant.set(null);
    this.applicationStatus.set(null);
    this.answers.set({});
    this.placement.set(null);
    this.enrolment.set(null);
  }
}
