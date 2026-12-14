import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';

export interface LmsTab {
  id: string;
  label: string;
  /** Page not built yet: shown but not clickable. */
  disabled?: boolean;
}

/** Underlined tab strip used for page-level navigation (the host decides what selecting a tab does). */
@Component({
  selector: 'lms-tabs',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './tabs.component.html',
  styleUrl: './tabs.component.css',
})
export class LmsTabsComponent {
  readonly tabs = input.required<readonly LmsTab[]>();
  readonly active = input.required<string>();
  readonly label = input('Sections');
  readonly selected = output<string>();
}
