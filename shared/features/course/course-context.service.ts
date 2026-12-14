import { Injectable, signal } from '@angular/core';

/** Small bit of state the course pages share with the course header. */
@Injectable({ providedIn: 'root' })
export class CourseContextService {
  /** Shown in the header on course pages. */
  readonly courseTitle = signal('Course');
}
