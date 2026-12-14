import { ChangeDetectionStrategy, Component, computed, effect, inject, input, signal, untracked } from '@angular/core';
import { LmsBannerComponent, LmsButtonComponent } from '@lms/ui';
import { getCourseOutline, getStaffCourseOutline, tokenStore } from '@lms/services';
import type { CourseOutline } from '@lms/types';
import { CourseContextService } from '../course-context.service';
import { ViewAsService } from '../view-as.service';

/** Course tab (L2): where you left off, the expandable lesson outline, and the Course Tools / Handouts sidebar. */
@Component({
  selector: 'lms-course-outline',
  standalone: true,
  imports: [LmsBannerComponent, LmsButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './course-outline.component.html',
  styleUrl: './course-outline.component.css',
})
export class CourseOutlineComponent {
  private readonly context = inject(CourseContextService);
  private readonly viewAs = inject(ViewAsService);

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

  private loadedKey: string | null = null;
  private requestId = 0;
  private firstLoadDone = false;

  constructor() {
    // Load on arrival, and again when the course or (for staff) the perspective changes.
    effect(() => {
      const key = `${this.courseId()}|${this.viewAs.key()}`;
      untracked(() => {
        if (key === this.loadedKey) return;
        this.loadedKey = key;
        void this.load();
      });
    });
  }

  protected async load(): Promise<void> {
    const ticket = ++this.requestId;
    this.loading.set(true);
    this.error.set(null);
    // Learners see their own course; staff see it from the chosen perspective (Staff / Specific student / Honor user).
    const res =
      tokenStore.getUser()?.role === 'LEARNER'
        ? await getCourseOutline(this.courseId())
        : await getStaffCourseOutline(this.courseId(), this.viewAs.view());
    if (ticket !== this.requestId) return; // a newer request replaced this one
    this.loading.set(false);
    if (res.status !== 'success') {
      this.error.set(res.message);
      return;
    }
    this.outline.set(res.data);
    this.context.courseTitle.set(res.data.course.title);
    if (!this.firstLoadDone) {
      // Open the lesson the learner is in (or the first lesson), as in the mockup. Later reloads keep what the user opened.
      const open = res.data.resume?.section_id ?? res.data.sections.find((s) => s.kind === 'lesson')?.id;
      this.expanded.set(new Set(open ? [open] : []));
      this.firstLoadDone = true;
    }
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
