import { ChangeDetectionStrategy, Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { LmsBackButtonComponent, LmsBannerComponent, LmsButtonComponent } from '@lms/ui';
import { completeOrientation } from '@lms/services';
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
  protected readonly starting = signal(false);
  protected readonly error = signal<string | null>(null);

  constructor() { this.flow.step.set(4); }

  protected back(): void { void this.router.navigateByUrl('/orientation/support'); }

  protected async start(): Promise<void> {
    if (this.starting()) return;
    this.starting.set(true);
    this.error.set(null);
    const res = await completeOrientation(); // so the orientation is not shown again next sign-in
    this.starting.set(false);

    if (res.status === 'error') {
      this.error.set(res.message);
      return;
    }
    this.flow.step.set(5); // every step complete
    await this.router.navigateByUrl('/courses');
  }
}
