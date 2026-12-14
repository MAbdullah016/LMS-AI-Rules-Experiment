import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { LmsBackButtonComponent, LmsBannerComponent, LmsButtonComponent, LmsRadioGroupComponent } from '@lms/ui';
import { getQuestions, submitAssessment } from '@lms/services';
import { ERROR_CODES, fieldErrorsOf } from '@lms/utils';
import type { TnaQuestion } from '@lms/types';
import { ApplyFlowService } from '../apply-flow.service';

/** Needs assessment (Training Needs Analysis): questions come from the server, one shown at a time. */
@Component({
  selector: 'lms-needs-assessment',
  standalone: true,
  imports: [LmsRadioGroupComponent, LmsButtonComponent, LmsBackButtonComponent, LmsBannerComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './needs-assessment.component.html',
  styleUrl: './needs-assessment.component.css',
})
export class NeedsAssessmentComponent {
  private readonly router = inject(Router);
  protected readonly flow = inject(ApplyFlowService);

  protected readonly questions = signal<readonly TnaQuestion[]>([]);
  protected readonly loading = signal(true);
  protected readonly loadError = signal<string | null>(null);
  protected readonly submitting = signal(false);
  protected readonly submitError = signal<string | null>(null);
  protected readonly index = signal(0);

  protected readonly total = computed(() => this.questions().length);
  protected readonly question = computed(() => this.questions()[this.index()] ?? null);
  protected readonly answer = computed(() => {
    const q = this.question();
    return q ? (this.flow.answers()[q.id] ?? '') : '';
  });
  protected readonly progress = computed(() => (this.total() ? ((this.index() + 1) / this.total()) * 100 : 0));
  protected readonly isLast = computed(() => this.index() === this.total() - 1);

  constructor() {
    this.flow.step.set(3);
    void this.load();
  }

  protected async load(): Promise<void> {
    this.loading.set(true);
    this.loadError.set(null);
    const res = await getQuestions();
    this.loading.set(false);
    if (res.status === 'success') this.questions.set(res.data.questions);
    else this.loadError.set(res.message);
  }

  protected choose(value: string): void {
    const q = this.question();
    if (!q) return;
    this.submitError.set(null);
    this.flow.answers.update((a) => ({ ...a, [q.id]: value }));
  }

  protected async next(): Promise<void> {
    if (!this.answer() || this.submitting()) return;
    if (!this.isLast()) {
      this.index.update((i) => i + 1);
      return;
    }

    this.submitting.set(true);
    this.submitError.set(null);
    const res = await submitAssessment(this.flow.answers());
    this.submitting.set(false);

    if (res.status === 'success') {
      this.flow.applicationStatus.set(res.data.application_status);
      await this.router.navigateByUrl('/apply/placement');
      return;
    }
    // The server says which questions are unanswered: jump back to the first one.
    if (res.code === ERROR_CODES.VALIDATION_FAILED) {
      const firstMissing = this.questions().findIndex((q) => q.id in fieldErrorsOf(res));
      if (firstMissing >= 0) this.index.set(firstMissing);
    }
    this.submitError.set(res.message);
  }

  protected back(): void {
    if (this.index() === 0) void this.router.navigateByUrl('/apply/eligibility');
    else this.index.update((i) => i - 1);
  }
}
