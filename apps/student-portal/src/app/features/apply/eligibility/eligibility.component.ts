import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { LmsBannerComponent, LmsButtonComponent } from '@lms/ui';
import { getEligibility } from '@lms/services';
import type { EligibilityResult } from '@lms/types';
import { ApplyFlowService } from '../apply-flow.service';

/** Eligibility result ("Application status"), read from the server's automatic verification. */
@Component({
  selector: 'lms-eligibility',
  standalone: true,
  imports: [LmsBannerComponent, LmsButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './eligibility.component.html',
  styleUrl: './eligibility.component.css',
})
export class EligibilityComponent {
  private readonly router = inject(Router);

  protected readonly loading = signal(true);
  protected readonly result = signal<EligibilityResult | null>(null);
  protected readonly error = signal<string | null>(null);

  private readonly flow = inject(ApplyFlowService);

  constructor() {
    this.flow.step.set(2);
    void this.load();
  }

  protected async load(): Promise<void> {
    this.loading.set(true);
    this.error.set(null);
    const res = await getEligibility();
    this.loading.set(false);
    if (res.status === 'success') {
      this.result.set(res.data);
      this.flow.applicationStatus.set(res.data.application_status);
    }
    else this.error.set(res.message);
  }

  protected next(): void {
    void this.router.navigateByUrl('/apply/needs-assessment');
  }
}
