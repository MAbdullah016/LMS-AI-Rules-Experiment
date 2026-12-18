import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { LmsButtonComponent } from '@lms/ui';
import { getCatalogCoursesPage } from '@lms/services';
import type { CatalogCourse } from '@lms/types';
import { PortalHeaderComponent } from '../../layouts/portal-header/portal-header.component';
import { applyRegisterRoute, catalogDetailRoute } from './catalog-navigation';
import { catalogListPhase, orderCatalogCourses } from './catalog-list-view.model';

/** Guest catalog list at `/courses` (published courses only). */
@Component({
  selector: 'lms-catalog-list-page',
  standalone: true,
  imports: [PortalHeaderComponent, LmsButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './catalog-list-page.component.html',
  styleUrl: './catalog-list-page.component.css',
})
export class CatalogListPageComponent {
  private readonly router = inject(Router);

  protected readonly loading = signal(true);
  protected readonly courses = signal<readonly CatalogCourse[]>([]);
  protected readonly error = signal<string | null>(null);

  protected readonly listPhase = computed(() =>
    catalogListPhase(this.loading(), this.error(), this.courses().length),
  );

  protected readonly visibleCourses = computed(() =>
    orderCatalogCourses(this.courses()),
  );

  constructor() {
    void this.load();
  }

  protected async load(): Promise<void> {
    this.loading.set(true);
    this.error.set(null);
    const res = await getCatalogCoursesPage();
    this.loading.set(false);

    if (res.status === 'success') {
      this.courses.set(res.data.results);
    } else {
      this.courses.set([]);
      this.error.set(res.message);
    }
  }

  protected view(course: CatalogCourse): void {
    void this.router.navigateByUrl(catalogDetailRoute(course.id));
  }

  protected apply(course: CatalogCourse): void {
    void this.router.navigateByUrl(applyRegisterRoute(course.id));
  }
}