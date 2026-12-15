import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';

export interface LmsNavItem {
  id: string;
  label: string;
  /** The page does not exist yet: shown but not usable. */
  disabled?: boolean;
  /** Small text on the right, e.g. "Soon". */
  hint?: string;
  /** When set the item is an external link (opens in a new tab). */
  href?: string;
}

export interface LmsNavSection {
  title?: string;
  items: readonly LmsNavItem[];
}

/** Sidebar navigation list (admin / instructor portals). The host decides what selecting an item does. */
@Component({
  selector: 'lms-side-nav',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './side-nav.component.html',
  styleUrl: './side-nav.component.css',
})
export class LmsSideNavComponent {
  readonly sections = input.required<readonly LmsNavSection[]>();
  readonly active = input('');
  readonly label = input('Main navigation');
  readonly selected = output<string>();
}
