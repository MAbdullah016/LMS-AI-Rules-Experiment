import { ChangeDetectionStrategy, Component, DestroyRef, computed, inject, input, signal } from '@angular/core';
import { Router } from '@angular/router';
import { LmsAppHeaderComponent, type LmsMenuItem } from '@lms/ui';
import { signOut, tokenStore } from '@lms/services';
import { HELP_LINKS, ROLE_LABELS, STAFF_ROLES } from '@lms/utils';
import { LMS_APP_CONFIG } from '../../app-config';

const LEARNER_MENU: readonly LmsMenuItem[] = [
  { id: 'my-courses', label: 'My Courses' },
  { id: 'progress', label: 'Progress & grades', disabled: true, hint: 'Soon' },
  { id: 'notes', label: 'Notes', disabled: true, hint: 'Soon' },
  { id: 'certificate', label: 'Certificate', disabled: true, hint: 'Soon' },
];

/**
 * The header every screen uses. It knows the session, so the user menu is the same everywhere:
 * - during the application (before the account exists) it shows just "Applicant", never the person's name;
 * - signed in it shows the name and role, then the role's menu: learners get My Courses…, staff get Home, all get Sign out.
 * The "?" menu lists support links.
 */
@Component({
  selector: 'lms-portal-header',
  standalone: true,
  imports: [LmsAppHeaderComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <lms-app-header
      [title]="title()"
      [userName]="userName()"
      [userCaption]="caption()"
      [userItems]="userItems()"
      [helpItems]="helpItems"
      (itemSelected)="select($event)"
    />
  `,
})
export class PortalHeaderComponent {
  private readonly router = inject(Router);
  private readonly config = inject(LMS_APP_CONFIG);

  readonly title = input.required<string>();
  /** The application flow: show "Applicant" even before registering. Auth pages leave this off. */
  readonly asApplicant = input(false);

  private readonly user = signal(tokenStore.getUser());

  protected readonly helpItems: readonly LmsMenuItem[] = HELP_LINKS.map((l) => ({ ...l, external: true }));

  protected readonly userName = computed(() => {
    const u = this.user();
    if (u?.role === 'APPLICANT') return 'Applicant';
    return u?.name ?? (this.asApplicant() ? 'Applicant' : null);
  });
  /** Role line under the name. Not shown for applicants: "Applicant" is already the whole label. */
  protected readonly caption = computed(() => {
    const u = this.user();
    return u && u.role !== 'APPLICANT' ? ROLE_LABELS[u.role] : '';
  });
  protected readonly userItems = computed<readonly LmsMenuItem[]>(() => {
    const u = this.user();
    if (!u) return [{ id: 'sign-in', label: 'Sign in' }];

    const items: LmsMenuItem[] = [];
    // Learner menu: the learner destinations named in the proposal. Pages not built yet are shown but disabled.
    if (u.role === 'LEARNER') items.push(...LEARNER_MENU);
    else if (STAFF_ROLES.includes(u.role) && this.config.homeFor(u)) items.push({ id: 'home', label: 'Home' });
    items.push({ id: 'sign-out', label: 'Sign out', divider: items.length > 0 });
    return items;
  });

  constructor() {
    const off = tokenStore.onSessionChange(() => this.user.set(tokenStore.getUser()));
    inject(DestroyRef).onDestroy(off);
  }

  protected async select(id: string): Promise<void> {
    if (id === 'sign-out') {
      await signOut(); // flows that hold per-session state reset themselves when the session ends
      await this.router.navigateByUrl('/sign-in');
    } else if (id === 'sign-in') {
      await this.router.navigateByUrl('/sign-in');
    } else if (id === 'my-courses') {
      await this.router.navigateByUrl('/courses');
    } else if (id === 'home') {
      const u = this.user();
      const home = u ? this.config.homeFor(u) : null;
      if (home) await this.router.navigateByUrl(home);
    }
  }
}
