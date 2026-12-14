import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { LmsBannerComponent, LmsButtonComponent } from '@lms/ui';
import { formatDays, formatDisplayDate, formatLearningHours } from '@lms/utils';
import { ApplyFlowService } from '../apply-flow.service';

/** Enrol: the result of confirming enrolment on the Placement page. */
@Component({
  selector: 'lms-enrol',
  standalone: true,
  imports: [LmsBannerComponent, LmsButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './enrol.component.html',
  styleUrl: './enrol.component.css',
})
export class EnrolComponent {
  private readonly flow = inject(ApplyFlowService);
  private readonly router = inject(Router);

  protected readonly enrolment = this.flow.enrolment;
  protected readonly placement = this.flow.placement;
  protected readonly applicantName = this.flow.applicant()?.fullName ?? null;

  protected readonly hours = formatLearningHours;
  protected readonly date = formatDisplayDate;
  protected readonly days = formatDays;

  constructor() {
    this.flow.step.set(5);
  }

  protected next(): void {
    void this.router.navigateByUrl('/apply/create-password');
  }
}
