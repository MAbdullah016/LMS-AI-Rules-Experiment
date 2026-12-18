import { Injectable, signal } from '@angular/core';

/** Which orientation step is showing (1-4). 5 = every step complete. */
@Injectable({ providedIn: 'root' })
export class OrientationFlowService {
  readonly step = signal(1);
}
