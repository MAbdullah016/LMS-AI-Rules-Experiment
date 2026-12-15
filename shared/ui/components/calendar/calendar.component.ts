import { ChangeDetectionStrategy, Component, computed, effect, input, signal, untracked } from '@angular/core';
import { formatMonthYear, monthGrid, type CalendarDay } from '../../../utils/date/date';

const WEEKDAYS = [
  { short: 'S', full: 'Sunday' }, { short: 'M', full: 'Monday' }, { short: 'T', full: 'Tuesday' }, { short: 'W', full: 'Wednesday' },
  { short: 'T', full: 'Thursday' }, { short: 'F', full: 'Friday' }, { short: 'S', full: 'Saturday' },
] as const;

/** Month calendar (Sunday first) with ◀ ▶ navigation, a highlighted date range, marked days and a "today" ring. */
@Component({
  selector: 'lms-calendar',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './calendar.component.html',
  styleUrl: './calendar.component.css',
})
export class LmsCalendarComponent {
  /** ISO date: the month to show first. Changing it jumps the calendar back to that month. */
  readonly focus = input.required<string>();
  readonly today = input('');
  /** Soft highlight, e.g. the dashboard period. */
  readonly range = input<{ from: string; to: string } | null>(null);
  /** Strong highlight, e.g. days with a class. */
  readonly marks = input<readonly string[]>([]);

  protected readonly weekdays = WEEKDAYS;
  private readonly offset = signal(0);

  constructor() {
    effect(() => {
      this.focus();
      untracked(() => this.offset.set(0));
    });
  }

  private readonly shown = computed(() => {
    const total = Number(this.focus().slice(0, 4)) * 12 + (Number(this.focus().slice(5, 7)) - 1) + this.offset();
    return { year: Math.floor(total / 12), month: ((total % 12) + 12) % 12 };
  });

  protected readonly title = computed(() => formatMonthYear(this.shown().year, this.shown().month));
  protected readonly weeks = computed<CalendarDay[][]>(() => {
    const days = monthGrid(this.shown().year, this.shown().month);
    return Array.from({ length: 6 }, (_, w) => days.slice(w * 7, w * 7 + 7));
  });
  private readonly markSet = computed(() => new Set(this.marks()));

  protected previous(): void { this.offset.update((o) => o - 1); }
  protected next(): void { this.offset.update((o) => o + 1); }

  protected isMarked(iso: string): boolean { return this.markSet().has(iso); }
  protected inRange(iso: string): boolean {
    const r = this.range();
    return !!r && iso >= r.from && iso <= r.to;
  }
  protected label(day: CalendarDay): string {
    return `${day.day} ${formatMonthYear(Number(day.iso.slice(0, 4)), Number(day.iso.slice(5, 7)) - 1)}${this.isMarked(day.iso) ? ', class scheduled' : ''}`;
  }
}
