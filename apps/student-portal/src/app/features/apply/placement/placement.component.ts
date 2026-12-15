import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { LmsBannerComponent, LmsButtonComponent } from '@lms/ui';
import { confirmEnrolment, getPlacement } from '@lms/services';
import { formatDays, formatDisplayDate, formatLearningHours } from '@lms/utils';
import type { Placement } from '@lms/types';
import { ApplyFlowService } from '../apply-flow.service';

/** Placement: the track and cohort the applicant was placed in. Confirming here enrols them. */
@Component({
  selector: 'lms-placement',
  standalone: true,
  imports: [LmsBannerComponent, LmsButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './placement.component.html',
  styleUrl: './placement.component.css',
})
export class PlacementComponent {
  private readonly router = inject(Router);
  private readonly flow = inject(ApplyFlowService);

  protected readonly hours = formatLearningHours;
  protected readonly date = formatDisplayDate;
  protected readonly days = formatDays;

  protected readonly loading = signal(true);
  protected readonly placement = signal<Placement | null>(null);
  protected readonly error = signal<string | null>(null);
  protected readonly confirming = signal(false);
  protected readonly confirmError = signal<string | null>(null);

  constructor() {
    this.flow.step.set(4);
    void this.load();
  }

  protected async load(): Promise<void> {
    this.loading.set(true);
    this.error.set(null);
    const res = await getPlacement();
    this.loading.set(false);
    if (res.status === 'success') {
      this.placement.set(res.data);
      this.flow.placement.set(res.data);
    } else {
      this.error.set(res.message);
    }
  }

  protected async confirm(): Promise<void> {
    if (this.confirming()) return;
    this.confirming.set(true);
    this.confirmError.set(null);
    const res = await confirmEnrolment();
    this.confirming.set(false);

    if (res.status === 'success') {
      this.flow.enrolment.set(res.data);
      this.flow.applicationStatus.set(res.data.status); // ENROLLED or WAITLISTED
      await this.router.navigateByUrl('/apply/enrol');
    } else {
      this.confirmError.set(res.message);
    }
  }
}
