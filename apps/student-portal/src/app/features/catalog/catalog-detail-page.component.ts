import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { LmsButtonComponent } from '@lms/ui';
import { getCatalogCourseById } from '@lms/services';
import type { CatalogCourse } from '@lms/types';
import { PortalHeaderComponent } from '../../layouts/portal-header/portal-header.component';
import { applyRegisterRoute } from './catalog-navigation';
import {
  catalogDetailPhase,
  isCatalogCourseNotAvailable,
} from './catalog-detail-view.model';

/** Guest catalog detail at `/courses/:courseId` (published course only). */
@Component({
  selector: 'lms-catalog-detail-page',
  standalone: true,
  imports: [PortalHeaderComponent, LmsButtonComponent, RouterLink],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './catalog-detail-page.component.html',
  styleUrl: './catalog-detail-page.component.css',
})
export class CatalogDetailPageComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);

  protected readonly loading = signal(true);
  protected readonly course = signal<CatalogCourse | null>(null);
  protected readonly error = signal<string | null>(null);
  protected readonly notAvailable = signal(false);
  protected readonly courseIdParam = signal<string | null>(null);

  protected readonly detailPhase = computed(() =>
    catalogDetailPhase(
      this.loading(),
      this.course(),
      this.notAvailable(),
      this.error(),
    ),
  );

  constructor() {
    this.route.paramMap.pipe(takeUntilDestroyed()).subscribe((params) => {
      const id = params.get('courseId');
      this.courseIdParam.set(id);
      void this.load(id);
    });
  }

  protected async load(courseId: string | null = this.courseIdParam()): Promise<void> {
    this.loading.set(true);
    this.course.set(null);
    this.error.set(null);
    this.notAvailable.set(false);

    if (courseId == null || courseId === '') {
      this.loading.set(false);
      this.notAvailable.set(true);
      return;
    }

    const res = await getCatalogCourseById(courseId);
    this.loading.set(false);

    if (res.status === 'success') {
      this.course.set(res.data);
      return;
    }

    if (isCatalogCourseNotAvailable(res.code, res.message)) {
      this.notAvailable.set(true);
    } else {
      this.error.set(res.message);
    }
  }

  protected apply(): void {
    const course = this.course();
    if (!course) return;
    void this.router.navigateByUrl(applyRegisterRoute(course.id));
  }
}