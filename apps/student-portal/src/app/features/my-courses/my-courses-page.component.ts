import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { LmsBannerComponent, LmsButtonComponent, LmsRadioGroupComponent } from '@lms/ui';
import { getMyCourses } from '@lms/services';
import type { LearnerCourseEnrollment } from '@lms/types';
import { PortalHeaderComponent } from '../../layouts/portal-header/portal-header.component';
import {
  MY_COURSES_SORT_OPTIONS,
  MY_COURSES_STATUS_FILTER_OPTIONS,
  applyRefine,
  courseCardActionLabel,
  myCoursesListPhase,
  type MyCoursesSortMode,
  type MyCoursesStatusFilter,
} from './my-courses-view.model';
import { courseEntryRoute } from './my-courses-navigation';

/** Learner dashboard: enrolled courses as cards with loading, empty, error, and Refine states. */
@Component({
  selector: 'lms-my-courses-page',
  standalone: true,
  imports: [PortalHeaderComponent, LmsBannerComponent, LmsButtonComponent, LmsRadioGroupComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './my-courses-page.component.html',
  styleUrl: './my-courses-page.component.css',
})
export class MyCoursesPageComponent {
  private readonly router = inject(Router);

  protected readonly actionLabel = courseCardActionLabel;
  protected readonly statusOptions = MY_COURSES_STATUS_FILTER_OPTIONS;
  protected readonly sortOptions = MY_COURSES_SORT_OPTIONS;

  protected readonly loading = signal(true);
  protected readonly sourceEnrollments = signal<readonly LearnerCourseEnrollment[]>([]);
  protected readonly error = signal<string | null>(null);

  protected readonly refineOpen = signal(false);
  protected readonly statusFilter = signal<MyCoursesStatusFilter>('all');
  protected readonly sortMode = signal<MyCoursesSortMode>('last_enrolled');

  protected readonly visibleEnrollments = computed(() =>
    applyRefine(this.sourceEnrollments(), this.statusFilter(), this.sortMode()),
  );

  protected readonly listPhase = computed(() =>
    myCoursesListPhase(
      this.loading(),
      this.error(),
      this.sourceEnrollments().length,
      this.visibleEnrollments().length,
    ),
  );

  constructor() {
    void this.load();
  }

  protected async load(): Promise<void> {
    this.loading.set(true);
    this.error.set(null);
    const res = await getMyCourses();
    this.loading.set(false);

    if (res.status === 'success') {
      this.sourceEnrollments.set(res.data.enrollments);
    } else {
      this.sourceEnrollments.set([]);
      this.error.set(res.message);
    }
  }

  protected toggleRefine(): void {
    this.refineOpen.update((open) => !open);
  }

  protected setStatusFilter(value: string): void {
    this.statusFilter.set(value as MyCoursesStatusFilter);
  }

  protected setSortMode(value: string): void {
    this.sortMode.set(value as MyCoursesSortMode);
  }

  protected openCourse(course: LearnerCourseEnrollment): void {
    void this.router.navigateByUrl(courseEntryRoute(course.course_entry_id));
  }
}