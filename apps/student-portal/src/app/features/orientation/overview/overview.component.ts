import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { LmsBackButtonComponent, LmsButtonComponent } from '@lms/ui';
import { ORIENTATION, PLACEMENT_SEED, formatDays } from '@lms/utils';
import { ApplyFlowService } from '../../apply/apply-flow.service';
import { OrientationFlowService } from '../orientation-flow.service';

/** Orientation 1/4 — Overview: schedule, time commitment, class, office hours. */
@Component({
  selector: 'lms-orientation-overview',
  standalone: true,
  imports: [LmsButtonComponent, LmsBackButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './overview.component.html',
  styleUrl: './overview.component.css',
})
export class OrientationOverviewComponent {
  private readonly router = inject(Router);

  protected readonly facts = ORIENTATION;
  protected readonly days = formatDays;
  // TODO(backend): the learner's class comes from their profile. Until then: the class they just enrolled in, else the sample class.
  protected readonly classCode = inject(ApplyFlowService).enrolment()?.class_code ?? PLACEMENT_SEED.class_code;

  constructor() { inject(OrientationFlowService).step.set(1); }

  protected next(): void { void this.router.navigateByUrl('/orientation/how-to-learn'); }
}
