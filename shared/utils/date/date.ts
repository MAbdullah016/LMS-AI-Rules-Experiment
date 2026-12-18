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
