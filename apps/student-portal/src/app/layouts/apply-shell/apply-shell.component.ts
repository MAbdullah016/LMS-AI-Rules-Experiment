import { ChangeDetectionStrategy, Component, computed, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { LmsBadgeComponent, LmsSidebarLayoutComponent, LmsStepperComponent } from '@lms/ui';
import { APPLICATION_STATUS_LABELS, APPLICATION_STATUS_OUTLINED, APPLY_STEPS } from '@lms/utils';
import { ApplyFlowService } from '../../features/apply/apply-flow.service';
import { PortalHeaderComponent } from '@lms/features';

@Component({
  selector: 'lms-apply-shell',
  standalone: true,
  imports: [RouterOutlet, PortalHeaderComponent, LmsSidebarLayoutComponent, LmsStepperComponent, LmsBadgeComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './apply-shell.component.html',
  styleUrl: './apply-shell.component.css',
})
export class ApplyShellComponent {
  protected readonly flow = inject(ApplyFlowService);
  protected readonly steps = APPLY_STEPS;

  /** The application's status, shown on every application page. Before the form is submitted there is no application yet. */
  protected readonly statusLabel = computed(() => {
    const status = this.flow.applicationStatus();
    return status ? APPLICATION_STATUS_LABELS[status] : 'Not submitted';
  });
  protected readonly statusVariant = computed<'solid' | 'outline'>(() => {
    const status = this.flow.applicationStatus();
    return status && !APPLICATION_STATUS_OUTLINED.includes(status) ? 'solid' : 'outline';
  });
}
