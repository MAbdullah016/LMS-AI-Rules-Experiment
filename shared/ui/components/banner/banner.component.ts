import { ChangeDetectionStrategy, Component, input } from '@angular/core';

/** Status banner. `solid` = black fill / white text, `outline` = white with black border. */
@Component({
  selector: 'lms-banner',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: '<div class="banner" [class.banner--outline]="variant() === \'outline\'" role="status"><ng-content /></div>',
  styleUrl: './banner.component.css',
})
export class LmsBannerComponent {
  readonly variant = input<'solid' | 'outline'>('solid');
}
