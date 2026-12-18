import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { LmsSidebarLayoutComponent, LmsStepperComponent } from '@lms/ui';
import { ORIENTATION_STEPS } from '@lms/utils';
import { OrientationFlowService } from '../../features/orientation/orientation-flow.service';
import { PortalHeaderComponent } from '../portal-header/portal-header.component';

@Component({
  selector: 'lms-orientation-shell',
  standalone: true,
  imports: [RouterOutlet, PortalHeaderComponent, LmsSidebarLayoutComponent, LmsStepperComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './orientation-shell.component.html',
  styleUrl: './orientation-shell.component.css',
})
export class OrientationShellComponent {
  protected readonly flow = inject(OrientationFlowService);
  protected readonly steps = ORIENTATION_STEPS;
}
