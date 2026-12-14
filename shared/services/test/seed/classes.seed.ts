import type { ScheduledClass } from '../../../types/admin/admin.types';
import { addDays } from '../../../utils/date/date';

/** Monday of the week containing `today` (ISO date). */
export function mondayOf(today: string): string {
  const day = new Date(`${today}T00:00:00Z`).getUTCDay(); // 0 = Sunday
  return addDays(today, -((day + 6) % 7));
}

/**
 * PLACEHOLDER class schedule, generated relative to today so the dashboard always has something to show:
 * two classes this week (as in the mockup: AI-900 and CEH), one last month, one last quarter.
 * Override with backend/classes.json -> { "classes": ScheduledClass[] }.
 */
export function classesSeed(today: string): ScheduledClass[] {
  const monday = mondayOf(today);
  const firstOfMonth = `${today.slice(0, 8)}01`;
  return [
    { class_code: 'AI-900', title: 'Microsoft Azure AI Fundamentals', course_id: 'ai-900', starts_on: addDays(monday, 1) },
    { class_code: 'CEH', title: 'Certified Ethical Hacker', course_id: 'ceh', starts_on: addDays(monday, 3) },
    { class_code: 'CCS-100', title: 'Generative AI Fundamentals', course_id: 'ccs-100', starts_on: addDays(firstOfMonth, -20) },
    { class_code: 'CCNA', title: 'Cisco Certified Network Associate', course_id: 'ccna', starts_on: addDays(firstOfMonth, -75) },
  ];
}
