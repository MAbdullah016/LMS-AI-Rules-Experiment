import { ChangeDetectionStrategy, Component, input, output } from '@angular/core';
import type { SelectOption } from '../../../types/common/option.types';

/** "This week / Last month / Last quarter" style single-choice pills. */
@Component({
  selector: 'lms-segmented',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './segmented.component.html',
  styleUrl: './segmented.component.css',
})
export class LmsSegmentedComponent {
  readonly options = input.required<readonly SelectOption[]>();
  readonly value = input.required<string>();
  readonly label = input('Choose one');
  readonly changed = output<string>();
}
