import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';

/** Back button from the Stepper spec (light tile, black ink, arrow-left). */
@Component({
  selector: 'lms-back-button',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './back-button.component.html',
  styleUrl: './back-button.component.css',
})
export class LmsBackButtonComponent {
  readonly label = input('Back');
  /** Hidden on the first step, exactly like the Stepper spec (keeps layout space). */
  readonly isHidden = input(false);
  readonly pressed = output<void>();
}
