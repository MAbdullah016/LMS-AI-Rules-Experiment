import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { LmsBackButtonComponent, LmsButtonComponent } from '@lms/ui';
import { HELP_LINKS, SUPPORT_URL } from '@lms/utils';
import { OrientationFlowService } from '../orientation-flow.service';

/** Orientation 3/4 — Support: where to get help. */
@Component({
  selector: 'lms-orientation-support',
  standalone: true,
  imports: [LmsButtonComponent, LmsBackButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './support.component.html',
  styleUrl: './support.component.css',
})
export class OrientationSupportComponent {
  private readonly router = inject(Router);

  protected readonly links = HELP_LINKS;
  protected readonly feedbackUrl = SUPPORT_URL;

  constructor() { inject(OrientationFlowService).step.set(3); }

  protected back(): void { void this.router.navigateByUrl('/orientation/how-to-learn'); }
  protected next(): void { void this.router.navigateByUrl('/orientation/start'); }
}
