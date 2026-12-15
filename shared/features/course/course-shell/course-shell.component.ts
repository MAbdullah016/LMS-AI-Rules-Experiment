import { ChangeDetectionStrategy, Component, computed, inject, input } from '@angular/core';
import { Router, RouterOutlet } from '@angular/router';
import { LmsBannerComponent, LmsTabsComponent, type LmsTab } from '@lms/ui';
import { tokenStore } from '@lms/services';
import { COURSE_TABS, STAFF_ROLES } from '@lms/utils';
import { LMS_APP_CONFIG } from '../../app-config';
import { PortalHeaderComponent } from '../../chrome/portal-header/portal-header.component';
import { CourseContextService } from '../course-context.service';
import { ViewAsService } from '../view-as.service';
import { ViewSwitcherComponent } from '../view-switcher/view-switcher.component';

/**
 * Frame for a course: header (course title), the Course / Progress / Dates… tabs, then the tab's page.
 * Staff additionally get the view switcher, a banner while looking through someone else's eyes, and a way back home.
 */
@Component({
  selector: 'lms-course-shell',
  standalone: true,
  imports: [RouterOutlet, PortalHeaderComponent, LmsTabsComponent, LmsBannerComponent, ViewSwitcherComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './course-shell.component.html',
  styleUrl: './course-shell.component.css',
})
export class CourseShellComponent {
  private readonly router = inject(Router);
  private readonly config = inject(LMS_APP_CONFIG);
  protected readonly context = inject(CourseContextService);
  protected readonly viewAs = inject(ViewAsService);

  /** From the URL: /courses/:courseId */
  readonly courseId = input.required<string>();

  private readonly user = tokenStore.getUser();
  protected readonly isStaff = !!this.user && STAFF_ROLES.includes(this.user.role);
  protected readonly backTo = this.user && this.isStaff ? this.config.homeFor(this.user) : null;

  /** Only the Course tab exists so far; the rest are shown but disabled. Staff also see CCX Coach, in their own view. */
  protected readonly tabs = computed<readonly LmsTab[]>(() => {
    const base = COURSE_TABS.map((t) => ({ ...t, disabled: t.id !== 'course' }));
    return this.isStaff && this.viewAs.mode() === 'staff' ? [...base, { id: 'ccx-coach', label: 'CCX Coach', disabled: true }] : base;
  });

  protected select(id: string): void {
    if (id === 'course') void this.router.navigate(['/courses', this.courseId()]);
  }

  protected back(): void {
    if (this.backTo) void this.router.navigateByUrl(this.backTo);
  }
}
