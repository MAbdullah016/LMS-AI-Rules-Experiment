import { ChangeDetectionStrategy, Component, computed, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { LmsBannerComponent, LmsButtonComponent, LmsCalendarComponent, LmsSegmentedComponent } from '@lms/ui';
import { getAdminHome } from '@lms/services';
import { formatDayMonth, todayIso } from '@lms/utils';
import type { AdminHome, HomePeriod } from '@lms/types';

const PERIODS = [
  { value: 'this_week', label: 'This week' },
  { value: 'last_month', label: 'Last month' },
  { value: 'last_quarter', label: 'Last quarter' },
] as const;

/** M1 — Admin home dashboard: counts and the class schedule for a period, with a calendar. */
@Component({
  selector: 'lms-home',
  standalone: true,
  imports: [RouterLink, LmsSegmentedComponent, LmsCalendarComponent, LmsBannerComponent, LmsButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './home.component.html',
  styleUrl: './home.component.css',
})
export class HomeComponent {
  protected readonly periods = PERIODS;
  protected readonly dayMonth = formatDayMonth;
  protected readonly today = todayIso();

  protected readonly period = signal<HomePeriod>('this_week');
  protected readonly data = signal<AdminHome | null>(null);
  protected readonly loading = signal(true);
  protected readonly error = signal<string | null>(null);

  /** Days with a class: strong highlight in the calendar. */
  protected readonly marks = computed(() => this.data()?.class_schedule.map((c) => c.starts_on) ?? []);
  /** The calendar opens on the current month for "this week", otherwise on the period's first month. */
  protected readonly focus = computed(() => (this.period() === 'this_week' ? this.today : (this.data()?.range.from ?? this.today)));

  private requestId = 0;

  constructor() {
    void this.load();
  }

  protected async load(): Promise<void> {
    const ticket = ++this.requestId;
    this.loading.set(true);
    this.error.set(null);
    const res = await getAdminHome(this.period());
    if (ticket !== this.requestId) return; // a newer choice replaced this request
    this.loading.set(false);
    if (res.status === 'success') this.data.set(res.data);
    else this.error.set(res.message);
  }

  protected setPeriod(value: string): void {
    this.period.set(value as HomePeriod);
    void this.load();
  }
}
