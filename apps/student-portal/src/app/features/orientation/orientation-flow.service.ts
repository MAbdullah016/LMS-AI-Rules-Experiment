import { Injectable, signal } from '@angular/core';
import { tokenStore } from '@lms/services';

/** Which orientation step is showing (1-4). 5 = every step complete. */
@Injectable({ providedIn: 'root' })
export class OrientationFlowService {
  readonly step = signal(1);

  constructor() {
    tokenStore.onSessionChange(() => { if (!tokenStore.hasSession()) this.step.set(1); });
  }
}
