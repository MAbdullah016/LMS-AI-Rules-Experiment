import { ChangeDetectionStrategy, Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { PortalHeaderComponent } from '@lms/features';

/** Frame for My Courses: header + a centred content column. */
@Component({
  selector: 'lms-learner-shell',
  standalone: true,
  imports: [RouterOutlet, PortalHeaderComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <lms-portal-header title="Courses" />
    <main class="lms-wide"><router-outlet /></main>
  `,
  styles: [':host { display: block; min-height: 100vh; background: #fff; }'],
})
export class LearnerShellComponent {}
