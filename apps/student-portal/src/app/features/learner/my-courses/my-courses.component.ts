import { ChangeDetectionStrategy, Component, ElementRef, HostListener, computed, inject, signal } from '@angular/core';
import { Router, RouterLink } from '@angular/router';
import { LmsBannerComponent, LmsButtonComponent } from '@lms/ui';
import { getMyCourses } from '@lms/services';
import { formatDisplayDate } from '@lms/utils';
import type { CourseStatus, LearnerCourse } from '@lms/types';

type SortKey = 'enrolled' | 'title';

const STATUS_OPTIONS: readonly { value: CourseStatus; label: string }[] = [
  { value: 'IN_PROGRESS', label: 'In-Progress' },
  { value: 'NOT_STARTED', label: 'Not Started' },
  { value: 'DONE', label: 'Done' },
  { value: 'NOT_ENROLLED', label: 'Not Enrolled' },
  { value: 'UPGRADED', label: 'Upgraded' },
];

/**
 * My Courses. One page covers both mockup states: a course that is not certificate-eligible (L1) and one that is (L1b),
 * decided by the course's `certificate_eligible`. "Refine" filters by status and sorts.
 */
@Component({
  selector: 'lms-my-courses',
  standalone: true,
  imports: [RouterLink, LmsBannerComponent, LmsButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './my-courses.component.html',
  styleUrl: './my-courses.component.css',
})
export class MyCoursesComponent {
  private readonly router = inject(Router);
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);

  protected readonly statusOptions = STATUS_OPTIONS;
  protected readonly date = formatDisplayDate;

  protected readonly loading = signal(true);
  protected readonly error = signal<string | null>(null);
  protected readonly courses = signal<readonly LearnerCourse[]>([]);
  /** Shown when something points at a page that is not built yet. */
  protected readonly notice = signal<string | null>(null);

  protected readonly refineOpen = signal(false);
  protected readonly statusFilter = signal<ReadonlySet<CourseStatus>>(new Set());
  protected readonly sort = signal<SortKey>('enrolled');

  protected readonly filtersActive = computed(() => this.statusFilter().size > 0);
  protected readonly visible = computed(() => {
    const filter = this.statusFilter();
    const list = this.courses().filter((c) => filter.size === 0 || filter.has(c.status));
    return [...list].sort((a, b) =>
      this.sort() === 'title' ? a.title.localeCompare(b.title) : b.enrolled_at.localeCompare(a.enrolled_at),
    );
  });

  constructor() {
    void this.load();
  }

  protected async load(): Promise<void> {
    this.loading.set(true);
    this.error.set(null);
    const res = await getMyCourses();
    this.loading.set(false);
    if (res.status === 'success') this.courses.set(res.data.courses);
    else this.error.set(res.message);
  }

  protected toggleStatus(status: CourseStatus): void {
    this.statusFilter.update((current) => {
      const next = new Set(current);
      if (next.has(status)) next.delete(status);
      else next.add(status);
      return next;
    });
  }

  protected setSort(key: SortKey): void { this.sort.set(key); }
  protected clearFilters(): void { this.statusFilter.set(new Set()); }

  protected open(course: LearnerCourse): void {
    void this.router.navigate(['/courses', course.course_id]);
  }

  protected soon(what: string): void {
    this.notice.set(`${what} is not built yet.`);
  }

  @HostListener('document:keydown.escape')
  protected onEscape(): void { this.refineOpen.set(false); }

  @HostListener('document:click', ['$event'])
  protected onDocumentClick(event: Event): void {
    const panel = this.host.nativeElement.querySelector('.refine');
    if (this.refineOpen() && panel && !panel.contains(event.target as Node)) this.refineOpen.set(false);
  }
}
