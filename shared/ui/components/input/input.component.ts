import { ChangeDetectionStrategy, Component, forwardRef, input, signal } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';
import { formatCnic, formatPkMobile } from '@lms/utils';

export type LmsInputMask = 'cnic' | 'mobile' | null;

/** Text input using the `.input` spec. Works with formControlName / ngModel. */
@Component({
  selector: 'lms-input',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './input.component.html',
  styleUrl: './input.component.css',
  providers: [
    { provide: NG_VALUE_ACCESSOR, useExisting: forwardRef(() => LmsInputComponent), multi: true },
  ],
})
export class LmsInputComponent implements ControlValueAccessor {
  readonly label = input<string>('');
  readonly name = input<string>('');
  readonly type = input<'text' | 'email' | 'tel' | 'password'>('text');
  readonly placeholder = input<string>('');
  readonly mask = input<LmsInputMask>(null);
  readonly maxlength = input<number | null>(null);
  readonly autocomplete = input<string>('off');
  readonly inputmode = input<string>('text');
  /** Render the input without a visible label (an aria-label is used instead). */
  readonly hideLabel = input(false);
  /** Message shown under the field; also puts the field in its error state. */
  readonly error = input<string | null>(null);

  protected readonly value = signal('');
  protected readonly isDisabled = signal(false);
  private onChange: (v: string) => void = () => {};
  private onTouched: () => void = () => {};

  writeValue(v: string | null): void { this.value.set(v ?? ''); }
  registerOnChange(fn: (v: string) => void): void { this.onChange = fn; }
  registerOnTouched(fn: () => void): void { this.onTouched = fn; }
  setDisabledState(d: boolean): void { this.isDisabled.set(d); }

  protected handleInput(event: Event): void {
    const el = event.target as HTMLInputElement;
    let next = el.value;
    if (this.mask() === 'cnic') next = formatCnic(next);
    else if (this.mask() === 'mobile') next = formatPkMobile(next);
    if (next !== el.value) el.value = next;
    this.value.set(next);
    this.onChange(next);
  }
  protected handleBlur(): void { this.onTouched(); }
}
