import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { LmsBackButtonComponent, LmsBannerComponent } from '@lms/ui';
import { PortalHeaderComponent } from '../../layouts/portal-header/portal-header.component';

/** Stand-in until the full course shell spec ships. */
@Component({
  selector: 'lms-course-entry-stub',
  standalone: true,
  imports: [PortalHeaderComponent, LmsBannerComponent, LmsBackButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <lms-portal-header title="AI Capacity Building LMS" />
    <main class="course-stub">
      <lms-back-button (pressed)="backToMyCourses()" />
      <h1 class="lms-title">Course</h1>
      <lms-banner>Course entry: {{ entryId() }}</lms-banner>
      <p class="lms-muted">The course experience will open here in a later release.</p>
    </main>
  `,
  styles: `
    .course-stub {
      max-width: 720px;
      margin: 0 auto;
      padding: 24px 16px 48px;
    }
  `,
})
export class CourseEntryStubComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  protected readonly entryId = () => this.route.snapshot.paramMap.get('courseEntryId') ?? '';

  protected backToMyCourses(): void {
    void this.router.navigateByUrl('/my-courses');
  }
}