import { ChangeDetectionStrategy, Component, inject, input } from '@angular/core';
import { Router, RouterOutlet } from '@angular/router';
import { LmsTabsComponent, type LmsTab } from '@lms/ui';
import { COURSE_TABS } from '@lms/utils';
import { LearnerContextService } from '../../features/learner/learner-context.service';
import { PortalHeaderComponent } from '../portal-header/portal-header.component';

/** Frame for a course: header (course title), the Course / Progress / Dates… tabs, then the tab's page. */
@Component({
  selector: 'lms-course-shell',
  standalone: true,
  imports: [RouterOutlet, PortalHeaderComponent, LmsTabsComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './course-shell.component.html',
  styleUrl: './course-shell.component.css',
})
export class CourseShellComponent {
  private readonly router = inject(Router);
  protected readonly context = inject(LearnerContextService);

  /** From the URL: /courses/:courseId */
  readonly courseId = input.required<string>();

  /** Only the Course tab exists so far; the rest are shown but disabled. */
  protected readonly tabs: readonly LmsTab[] = COURSE_TABS.map((t) => ({ ...t, disabled: t.id !== 'course' }));

  protected select(id: string): void {
    if (id === 'course') void this.router.navigate(['/courses', this.courseId()]);
  }
}
