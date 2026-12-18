import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { LmsBackButtonComponent, LmsBannerComponent, LmsButtonComponent } from '@lms/ui';
import { OrientationFlowService } from '../orientation-flow.service';

/** Orientation 4/4 — Start: recap, then on to My Courses. */
@Component({
  selector: 'lms-orientation-start',
  standalone: true,
  imports: [LmsButtonComponent, LmsBackButtonComponent, LmsBannerComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './start.component.html',
  styleUrl: './start.component.css',
})
export class OrientationStartComponent {
  private readonly router = inject(Router);
  private readonly flow = inject(OrientationFlowService);

  protected readonly checklist = [
    'You know your schedule and weekly time commitment.',
    'You know how lessons, quizzes, labs and grades work.',
    'You know where to get help.',
  ] as const;
  constructor() { this.flow.step.set(4); }

  protected back(): void { void this.router.navigateByUrl('/orientation/support'); }

  protected start(): void {
    this.flow.step.set(5);
    void this.router.navigateByUrl('/my-courses');
  }
}
