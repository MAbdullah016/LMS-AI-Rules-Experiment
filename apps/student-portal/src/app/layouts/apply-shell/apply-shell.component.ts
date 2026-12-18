import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { LmsSidebarLayoutComponent, LmsStepperComponent } from '@lms/ui';
import { APPLY_STEPS } from '@lms/utils';
import { ApplyFlowService } from '../../features/apply/apply-flow.service';
import { PortalHeaderComponent } from '../portal-header/portal-header.component';

@Component({
  selector: 'lms-apply-shell',
  standalone: true,
  imports: [RouterOutlet, PortalHeaderComponent, LmsSidebarLayoutComponent, LmsStepperComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './apply-shell.component.html',
  styleUrl: './apply-shell.component.css',
})
export class ApplyShellComponent {
  protected readonly flow = inject(ApplyFlowService);
  protected readonly steps = APPLY_STEPS;
}
