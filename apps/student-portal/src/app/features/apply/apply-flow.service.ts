import { Injectable, signal } from '@angular/core';
import type { ApplicantRegistration, Enrolment, Placement } from '@lms/types';

/**
 * In-memory UI state for the apply flow. The data itself lives on the server (reached through
 * @lms/services handlers); this only carries what pages hand to each other. Resets on refresh,
 * like the auth session in tokenStore, and the guards send a refreshed browser back to Register.
 */
@Injectable({ providedIn: 'root' })
export class ApplyFlowService {
  /** 1-based step shown in the shell stepper. 6 = every step complete. */
  readonly step = signal(1);
  readonly applicant = signal<ApplicantRegistration | null>(null);
  /** Needs-assessment answers keyed by question id. */
  readonly answers = signal<Record<string, string>>({});
  readonly placement = signal<Placement | null>(null);
  readonly enrolment = signal<Enrolment | null>(null);

  /** Forget everything (sign out). */
  reset(): void {
    this.step.set(1);
    this.applicant.set(null);
    this.answers.set({});
    this.placement.set(null);
    this.enrolment.set(null);
  }
}
