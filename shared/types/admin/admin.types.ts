export type HomePeriod = 'this_week' | 'last_month' | 'last_quarter';

export interface ScheduledClass {
  class_code: string;
  title: string;
  /** The course this class teaches — staff can open it to audit. */
  course_id: string;
  /** ISO date */
  starts_on: string;
}

/** Admin home dashboard (M1). */
export interface AdminHome {
  organisation: string;
  period: HomePeriod;
  /** ISO dates, inclusive: the window `period` covers. */
  range: { from: string; to: string };
  new_students_registered: number;
  classes_scheduled: number;
  class_schedule: ScheduledClass[];
}
