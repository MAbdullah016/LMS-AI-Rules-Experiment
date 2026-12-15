import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';
import type { LmsOption } from '../radio-collapse/radio-collapse.component';

/** Always-visible radio group using the same option style as the dropdown radios. */
@Component({
  selector: 'lms-radio-group',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './radio-group.component.html',
  styleUrl: './radio-group.component.css',
})
export class LmsRadioGroupComponent {
  /** Unique per question — used as the native radio group name. */
  readonly name = input.required<string>();
  readonly label = input.required<string>();
  readonly options = input.required<readonly LmsOption[]>();
  readonly value = input('');
  readonly selected = output<string>();
}
