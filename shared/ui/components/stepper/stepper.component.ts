import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';

export interface LmsStep { title: string; description?: string; }

/**
 * Vertical stepper rendered as a sidebar rail. Visual language follows the
 * Stepper spec (tile, numbered badge, tick on complete), in white and black.
 */
@Component({
  selector: 'lms-stepper',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './stepper.component.html',
  styleUrl: './stepper.component.css',
})
export class LmsStepperComponent {
  readonly steps = input.required<readonly LmsStep[]>();
  /** 1-based. A value greater than steps.length means everything is complete. */
  readonly current = input(1);
  /** Allow jumping back to completed steps. */
  readonly clickable = input(false);
  readonly label = input('Progress');
  readonly stepSelected = output<number>();

  protected status(n: number): 'complete' | 'active' | 'upcoming' {
    const c = this.current();
    return n < c ? 'complete' : n === c ? 'active' : 'upcoming';
  }
  protected canSelect(n: number): boolean { return this.clickable() && n < this.current(); }
}
