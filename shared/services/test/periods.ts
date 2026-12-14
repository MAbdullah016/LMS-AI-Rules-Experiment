import type { HomePeriod } from '../../types/admin/admin.types';
import { addDays } from '../../utils/date/date';
import { mondayOf } from './seed/classes.seed';

const iso = (y: number, m: number, d: number): string => new Date(Date.UTC(y, m, d)).toISOString().slice(0, 10);

/** The inclusive ISO-date window a dashboard period covers, relative to `today`. */
export function periodRange(period: HomePeriod, today: string): { from: string; to: string } {
  const [y, m] = [Number(today.slice(0, 4)), Number(today.slice(5, 7)) - 1];
  if (period === 'this_week') {
    const monday = mondayOf(today);
    return { from: monday, to: addDays(monday, 6) };
  }
  if (period === 'last_month') return { from: iso(y, m - 1, 1), to: iso(y, m, 0) };
  const quarterStart = Math.floor(m / 3) * 3; // first month of the current quarter
  return { from: iso(y, quarterStart - 3, 1), to: iso(y, quarterStart, 0) };
}

export const isHomePeriod = (v: unknown): v is HomePeriod => v === 'this_week' || v === 'last_month' || v === 'last_quarter';
