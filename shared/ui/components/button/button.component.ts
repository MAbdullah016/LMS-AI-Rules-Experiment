import { ChangeDetectionStrategy, Component, input } from '@angular/core';

/** Primary action button. Styling is the `.boton-elegante` spec, unchanged. */
@Component({
  selector: 'lms-button',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './button.component.html',
  styleUrl: './button.component.css',
})
export class LmsButtonComponent {
  readonly type = input<'button' | 'submit'>('button');
  readonly disabled = input(false);
  /** 'sm' shrinks padding and text; 'md' is the original spec size. */
  readonly size = input<'sm' | 'md'>('md');
}
