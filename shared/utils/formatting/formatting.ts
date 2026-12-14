/** CNIC: 5-7-1 digits -> 00000-0000000-0 */
export function formatCnic(raw: string): string {
  const d = raw.replace(/\D/g, '').slice(0, 13);
  if (d.length <= 5) return d;
  if (d.length <= 12) return `${d.slice(0, 5)}-${d.slice(5)}`;
  return `${d.slice(0, 5)}-${d.slice(5, 12)}-${d.slice(12)}`;
}

/** Pakistani mobile: 03XX-XXXXXXX */
export function formatPkMobile(raw: string): string {
  const d = raw.replace(/\D/g, '').slice(0, 11);
  return d.length <= 4 ? d : `${d.slice(0, 4)}-${d.slice(4)}`;
}

export function formatPercent(value: number): string {
  return `${Math.round(value)}%`;
}
