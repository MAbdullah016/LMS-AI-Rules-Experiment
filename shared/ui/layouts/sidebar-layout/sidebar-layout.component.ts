import { ChangeDetectionStrategy, Component, input } from '@angular/core';

/**
 * Two-column page frame: a sticky sidebar rail (put the stepper in it with slot="side") and the page content.
 * Used by every stepped flow so the alignment is identical everywhere.
 */
@Component({
  selector: 'lms-sidebar-layout',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './sidebar-layout.component.html',
  styleUrl: './sidebar-layout.component.css',
})
export class LmsSidebarLayoutComponent {
  readonly sideTitle = input.required<string>();
  /** Keep the title for screen readers only (navigation lists don't need a visible heading). */
  readonly hideTitle = input(false);
}
