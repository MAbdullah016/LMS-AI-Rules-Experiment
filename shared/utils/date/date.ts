const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'] as const;

/** "2026-12-01" -> "01 Dec 2026". Pure string handling, no locale or timezone surprises. */
export function formatDisplayDate(iso: string): string {
  const [y, m, d] = iso.slice(0, 10).split('-');
  const month = MONTHS[Number(m) - 1];
  return y && m && d && month ? `${d} ${month} ${y}` : iso;
}

/** Today as an ISO date (YYYY-MM-DD, UTC). */
export function todayIso(): string {
  return new Date().toISOString().slice(0, 10);
}

/** Adds whole days to an ISO date (UTC). */
export function addDays(iso: string, days: number): string {
  const dt = new Date(`${iso.slice(0, 10)}T00:00:00Z`);
  dt.setUTCDate(dt.getUTCDate() + days);
  return dt.toISOString().slice(0, 10);
}

/** "2026-08-05" -> "5 Aug" */
export function formatDayMonth(iso: string): string {
  const [, m, d] = iso.slice(0, 10).split('-');
  const month = MONTHS[Number(m) - 1];
  return m && d && month ? `${Number(d)} ${month}` : iso;
}

const FULL_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'] as const;

/** (2026, 7) -> "August 2026". `month` is 0-11. */
export function formatMonthYear(year: number, month: number): string {
  return `${FULL_MONTHS[((month % 12) + 12) % 12]} ${year}`;
}

export interface CalendarDay {
  /** ISO date */
  iso: string;
  day: number;
  /** false for the leading / trailing days that belong to the neighbouring months */
  inMonth: boolean;
}

/** The 6 weeks (Sunday first) that cover a month, as a flat list of 42 days. `month` is 0-11. */
export function monthGrid(year: number, month: number): CalendarDay[] {
  const first = new Date(Date.UTC(year, month, 1));
  const start = new Date(Date.UTC(year, month, 1 - first.getUTCDay()));
  return Array.from({ length: 42 }, (_, i) => {
    const d = new Date(Date.UTC(start.getUTCFullYear(), start.getUTCMonth(), start.getUTCDate() + i));
    return { iso: d.toISOString().slice(0, 10), day: d.getUTCDate(), inMonth: d.getUTCMonth() === ((month % 12) + 12) % 12 };
  });
}
