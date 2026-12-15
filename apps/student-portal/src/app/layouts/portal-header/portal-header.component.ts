import { ChangeDetectionStrategy, Component, DestroyRef, computed, inject, input, signal } from '@angular/core';
import { Router } from '@angular/router';
import { LmsAppHeaderComponent, type LmsMenuItem } from '@lms/ui';
import { signOut, tokenStore } from '@lms/services';
import { HELP_LINKS, ROLE_LABELS } from '@lms/utils';
import { ApplyFlowService } from '../../features/apply/apply-flow.service';
import { OrientationFlowService } from '../../features/orientation/orientation-flow.service';

const LEARNER_MENU: readonly LmsMenuItem[] = [
  { id: 'my-courses', label: 'My Courses' },
  { id: 'progress', label: 'Progress & grades', disabled: true, hint: 'Soon' },
  { id: 'notes', label: 'Notes', disabled: true, hint: 'Soon' },
  { id: 'certificate', label: 'Certificate', disabled: true, hint: 'Soon' },
];

/**
 * The header every screen uses. It knows the session, so the user menu is the same everywhere:
 * - during the application (before the account exists) it shows just "Applicant", never the person's name;
 * - once signed in as a learner it shows their name and role, with Sign out.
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
  private readonly applyFlow = inject(ApplyFlowService);
  private readonly orientationFlow = inject(OrientationFlowService);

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
    const signOutItem: LmsMenuItem = { id: 'sign-out', label: 'Sign out', divider: true };
    // Learner menu: the learner destinations named in the proposal. Pages not built yet are shown but disabled.
    if (u.role === 'LEARNER') return [...LEARNER_MENU, signOutItem];
    return [signOutItem];
  });

  constructor() {
    const off = tokenStore.onSessionChange(() => this.user.set(tokenStore.getUser()));
    inject(DestroyRef).onDestroy(off);
  }

  protected async select(id: string): Promise<void> {
    if (id === 'sign-out') {
      await signOut();
      this.applyFlow.reset();
      this.orientationFlow.step.set(1);
    }
    if (id === 'sign-out' || id === 'sign-in') await this.router.navigateByUrl('/sign-in');
    if (id === 'my-courses') await this.router.navigateByUrl('/courses');
  }
}
