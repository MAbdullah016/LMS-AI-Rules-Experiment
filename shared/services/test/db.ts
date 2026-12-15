/**
 * db.ts — real file I/O against the backend/*.json store.
 *
 * Uses Node's `fs`, so it can ONLY run server-side (scripts/mock-server.ts).
 * Never import this — or anything under shared/services/test/ — from the
 * browser-safe parts of shared/services/ or from any Angular code.
 *
 * Store location: $LMS_BACKEND_DIR, else <repo root>/backend (run from the repo root).
 * A missing file reads as the supplied fallback; writes create the folder/file.
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';

const BACKEND_DIR = process.env['LMS_BACKEND_DIR'] ?? join(process.cwd(), 'backend');

export function readJSON<T>(filename: string, fallback: T): T {
  const file = join(BACKEND_DIR, filename);
  if (!existsSync(file)) return fallback;
  return JSON.parse(readFileSync(file, 'utf-8')) as T;
}

export function writeJSON(filename: string, data: unknown): void {
  const file = join(BACKEND_DIR, filename);
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, `${JSON.stringify(data, null, 2)}\n`, 'utf-8');
}
