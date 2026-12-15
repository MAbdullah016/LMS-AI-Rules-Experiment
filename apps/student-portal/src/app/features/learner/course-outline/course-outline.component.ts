import { ChangeDetectionStrategy, Component, OnInit, computed, inject, input, signal } from '@angular/core';
import { LmsBannerComponent, LmsButtonComponent } from '@lms/ui';
import { getCourseOutline } from '@lms/services';
import type { CourseOutline } from '@lms/types';
import { LearnerContextService } from '../learner-context.service';

/** Course tab (L2): where you left off, the expandable lesson outline, and the Course Tools / Handouts sidebar. */
@Component({
  selector: 'lms-course-outline',
  standalone: true,
  imports: [LmsBannerComponent, LmsButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './course-outline.component.html',
  styleUrl: './course-outline.component.css',
})
export class CourseOutlineComponent implements OnInit {
  private readonly context = inject(LearnerContextService);

  /** From the URL: /courses/:courseId */
  readonly courseId = input.required<string>();

  protected readonly loading = signal(true);
  protected readonly error = signal<string | null>(null);
  protected readonly outline = signal<CourseOutline | null>(null);
  protected readonly expanded = signal<ReadonlySet<string>>(new Set());
  /** Shown when something points at a page that is not built yet. */
  protected readonly notice = signal<string | null>(null);

  protected readonly allExpanded = computed(() => {
    const o = this.outline();
    return !!o && o.sections.every((s) => this.expanded().has(s.id));
  });

  ngOnInit(): void {
    void this.load();
  }

  protected async load(): Promise<void> {
    this.loading.set(true);
    this.error.set(null);
    const res = await getCourseOutline(this.courseId());
    this.loading.set(false);
    if (res.status !== 'success') {
      this.error.set(res.message);
      return;
    }
    this.outline.set(res.data);
    this.context.courseTitle.set(res.data.course.title);
    // Open the lesson the learner is in, as in the mockup.
    this.expanded.set(new Set(res.data.resume ? [res.data.resume.section_id] : []));
  }

  protected isOpen(id: string): boolean {
    return this.expanded().has(id);
  }

  protected toggle(id: string): void {
    this.expanded.update((current) => {
      const next = new Set(current);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  protected toggleAll(): void {
    const o = this.outline();
    if (!o) return;
    this.expanded.set(this.allExpanded() ? new Set() : new Set(o.sections.map((s) => s.id)));
  }

  protected soon(what: string): void {
    this.notice.set(`${what} is not built yet.`);
  }
}
