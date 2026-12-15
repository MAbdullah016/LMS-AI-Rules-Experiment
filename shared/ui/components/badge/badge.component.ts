import { ChangeDetectionStrategy, Component, input } from '@angular/core';

/** Small status pill. `solid` = black fill, `outline` = white with a black border. */
@Component({
  selector: 'lms-badge',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: '<span class="badge" [class.badge--outline]="variant() === \'outline\'"><ng-content /></span>',
  styleUrl: './badge.component.css',
})
export class LmsBadgeComponent {
  readonly variant = input<'solid' | 'outline'>('solid');
}
