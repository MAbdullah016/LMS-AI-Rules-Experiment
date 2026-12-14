import { Injectable, computed, signal } from '@angular/core';
import { tokenStore, type CourseViewAs } from '@lms/services';
import type { CourseStudent, CourseViewMode } from '@lms/types';

/**
 * The perspective a staff member is looking at a course from (Multi-Role Course View Switcher):
 * Staff (themselves), a Specific student, or an Honor user. Learners never use it.
 */
@Injectable({ providedIn: 'root' })
export class ViewAsService {
  readonly mode = signal<CourseViewMode>('staff');
  readonly student = signal<CourseStudent | null>(null);

  /** Changes whenever the perspective changes — used to reload the page's data. */
  readonly key = computed(() => (this.mode() === 'student' ? `student:${this.student()?.student_id ?? ''}` : this.mode()));

  readonly label = computed(() => {
    if (this.mode() === 'honor') return 'Honor user';
    if (this.mode() === 'student') return this.student()?.name ?? 'Specific student';
    return 'Staff';
  });

  /** What the API call needs. */
  readonly view = computed<CourseViewAs>(() =>
    this.mode() === 'student' && this.student()
      ? { mode: 'student', studentId: this.student()!.student_id }
      : { mode: this.mode() === 'student' ? 'staff' : this.mode() },
  );

  constructor() {
    // A new sign-in starts from the staff view again.
    tokenStore.onSessionChange(() => { if (!tokenStore.hasSession()) this.reset(); });
  }

  setStaff(): void { this.mode.set('staff'); this.student.set(null); }
  setHonor(): void { this.mode.set('honor'); this.student.set(null); }
  setStudent(student: CourseStudent): void { this.student.set(student); this.mode.set('student'); }
  reset(): void { this.setStaff(); }
}
