import {
  ChangeDetectionStrategy, Component, ElementRef, HostListener, computed, inject, input, output, signal,
} from '@angular/core';

export interface LmsMenuItem {
  id: string;
  label: string;
  /** When set the item is a link; otherwise it emits `itemSelected` with its id. */
  href?: string;
  /** Link opens in a new tab and shows an arrow. */
  external?: boolean;
  /** Draws a separator above the item. */
  divider?: boolean;
  /** Shown but not usable (the page is not built yet). */
  disabled?: boolean;
  /** Small text on the right, e.g. "Soon". */
  hint?: string;
}

type MenuKey = 'help' | 'user';

/**
 * Top bar used by every app: logo, title, a Help (?) menu and the user menu.
 * Both menus are real dropdowns: click or press Enter / Space / Arrow Down to open, arrow keys to move,
 * Esc or a click elsewhere to close. The header only displays and reports; the host decides what items do.
 */
@Component({
  selector: 'lms-app-header',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './app-header.component.html',
  styleUrl: './app-header.component.css',
})
export class LmsAppHeaderComponent {
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);

  readonly title = input.required<string>();
  /** null / empty hides the user menu. */
  readonly userName = input<string | null>(null);
  /** Small line under the name in the menu, e.g. the role. */
  readonly userCaption = input('');
  readonly userItems = input<readonly LmsMenuItem[]>([]);
  readonly helpItems = input<readonly LmsMenuItem[]>([]);
  readonly itemSelected = output<string>();

  protected readonly openMenu = signal<MenuKey | null>(null);

  protected readonly menus = computed(() => {
    const list: { key: MenuKey; items: readonly LmsMenuItem[] }[] = [];
    if (this.helpItems().length > 0) list.push({ key: 'help', items: this.helpItems() });
    if (this.userName()) list.push({ key: 'user', items: this.userItems() });
    return list;
  });

  protected toggle(key: MenuKey, focusFirst = false): void {
    const opening = this.openMenu() !== key;
    this.openMenu.set(opening ? key : null);
    if (opening && focusFirst) setTimeout(() => this.items()[0]?.focus());
  }

  protected choose(id: string): void {
    const key = this.openMenu();
    this.openMenu.set(null);
    this.itemSelected.emit(id);
    if (key) this.focusTrigger(key);
  }

  protected close(): void {
    this.openMenu.set(null);
  }

  protected onMenuKey(event: KeyboardEvent): void {
    const items = this.items();
    if (items.length === 0) return;
    const current = items.indexOf(document.activeElement as HTMLElement);
    let next: number | null = null;

    if (event.key === 'ArrowDown') next = (current + 1) % items.length;
    else if (event.key === 'ArrowUp') next = (current - 1 + items.length) % items.length;
    else if (event.key === 'Home') next = 0;
    else if (event.key === 'End') next = items.length - 1;
    else if (event.key === 'Tab') this.close();

    if (next !== null) {
      event.preventDefault();
      items[next]?.focus();
    }
  }

  @HostListener('document:keydown.escape')
  protected onEscape(): void {
    const key = this.openMenu();
    if (!key) return;
    this.close();
    this.focusTrigger(key);
  }

  /** A click anywhere outside the header closes an open menu. */
  @HostListener('document:click', ['$event'])
  protected onDocumentClick(event: Event): void {
    if (this.openMenu() && !this.host.nativeElement.contains(event.target as Node)) this.close();
  }

  private items(): HTMLElement[] {
    return Array.from(this.host.nativeElement.querySelectorAll<HTMLElement>('.menu__panel [role="menuitem"]:not([disabled])'));
  }

  private focusTrigger(key: MenuKey): void {
    this.host.nativeElement.querySelector<HTMLElement>(key === 'help' ? '.top__help' : '.top__user')?.focus();
  }
}
