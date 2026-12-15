import { readJSON, writeJSON } from './db';

interface ActivityEntry {
  id: number;
  timestamp: string;
  message: string;
  tone: 'neutral' | 'success' | 'warning';
}

/** logActivity — every mutating handler calls this so the activity feed reflects real actions. */
export function logActivity(message: string, tone: ActivityEntry['tone'] = 'neutral'): void {
  const db = readJSON<{ activity: ActivityEntry[] }>('activity.json', { activity: [] });
  const nextId = db.activity.length ? Math.max(...db.activity.map((a) => a.id)) + 1 : 1;
  db.activity.unshift({ id: nextId, timestamp: new Date().toISOString(), message, tone });
  writeJSON('activity.json', db);
}
