import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { Router, RouterOutlet } from '@angular/router';
import { PortalHeaderComponent } from '@lms/features';
import { LmsSideNavComponent, LmsSidebarLayoutComponent, type LmsNavSection } from '@lms/ui';
import { HELP_LINKS } from '@lms/utils';

/** Admin frame: header, the sidebar navigation from the proposal, and the page. */
@Component({
  selector: 'lms-admin-shell',
  standalone: true,
  imports: [RouterOutlet, PortalHeaderComponent, LmsSidebarLayoutComponent, LmsSideNavComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './admin-shell.component.html',
  styleUrl: './admin-shell.component.css',
})
export class AdminShellComponent {
  private readonly router = inject(Router);

  /** Home is built; the rest are shown (as in the proposal) but disabled until those screens exist. */
  protected readonly sections: readonly LmsNavSection[] = [
    {
      items: [
        { id: 'home', label: 'Home' },
        { id: 'license-inventory', label: 'License inventory', disabled: true, hint: 'Soon' },
        { id: 'instructors', label: 'Instructors', disabled: true, hint: 'Soon' },
        { id: 'students', label: 'Students', disabled: true, hint: 'Soon' },
        { id: 'courses', label: 'Courses', disabled: true, hint: 'Soon' },
        { id: 'classes', label: 'Classes', disabled: true, hint: 'Soon' },
        { id: 'applications', label: 'Applications', disabled: true, hint: 'Soon' },
        { id: 'cohorts', label: 'Cohorts & capacity', disabled: true, hint: 'Soon' },
        { id: 'instructor-portal', label: 'Instructor Portal', disabled: true, hint: 'Soon' },
      ],
    },
    { title: 'Help & Support', items: HELP_LINKS.map((l) => ({ id: l.id, label: l.label, href: l.href })) },
  ];

  protected select(id: string): void {
    if (id === 'home') void this.router.navigateByUrl('/home');
  }
}
