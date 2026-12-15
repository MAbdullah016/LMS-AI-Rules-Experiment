import { Injectable, signal } from '@angular/core';

/** Small bit of state the course pages share with the course header. */
@Injectable({ providedIn: 'root' })
export class LearnerContextService {
  /** Shown in the header on course pages (L2 onwards). */
  readonly courseTitle = signal('Course');
}
