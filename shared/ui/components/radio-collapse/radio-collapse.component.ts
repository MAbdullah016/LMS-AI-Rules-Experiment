import { ChangeDetectionStrategy, Component, ElementRef, HostListener, forwardRef, inject, input, signal, computed } from '@angular/core';
import { ControlValueAccessor, NG_VALUE_ACCESSOR } from '@angular/forms';
import type { SelectOption } from '../../../types/common/option.types';

export type LmsOption = SelectOption;

/**
 * Radio group inside a dropdown menu that floats over the page. The closed state looks like an input
 * and shows the chosen value; opening it shows the radios without moving the page. Each option has a
 * black outer layer and a white inner layer on hover / when selected.
 */
@Component({
  selector: 'lms-radio-collapse',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './radio-collapse.component.html',
  styleUrl: './radio-collapse.component.css',
  providers: [
    { provide: NG_VALUE_ACCESSOR, useExisting: forwardRef(() => LmsRadioCollapseComponent), multi: true },
  ],
})
export class LmsRadioCollapseComponent implements ControlValueAccessor {
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);

  readonly label = input.required<string>();
  /** Unique within the page — used as the radio group name and for ids. */
  readonly name = input.required<string>();
  readonly options = input.required<readonly LmsOption[]>();
  readonly placeholder = input('Select');
  readonly error = input<string | null>(null);

  protected readonly value = signal<string>('');
  protected readonly open = signal(false);
  protected readonly isDisabled = signal(false);
  protected readonly selectedLabel = computed(
    () => this.options().find((o) => o.value === this.value())?.label ?? '',
  );

  private onChange: (v: string) => void = () => {};
  private onTouched: () => void = () => {};

  writeValue(v: string | null): void { this.value.set(v ?? ''); }
  registerOnChange(fn: (v: string) => void): void { this.onChange = fn; }
  registerOnTouched(fn: () => void): void { this.onTouched = fn; }
  setDisabledState(d: boolean): void { this.isDisabled.set(d); }

  protected toggle(): void {
    if (this.isDisabled()) return;
    if (this.open()) this.onTouched();
    this.open.update((o) => !o);
  }

  protected select(v: string): void {
    this.value.set(v);
    this.onChange(v);
    this.onTouched();
    this.open.set(false);
  }

  @HostListener('keydown.escape')
  protected close(): void {
    if (this.open()) { this.open.set(false); this.onTouched(); }
  }

  /** Click outside collapses the panel. */
  @HostListener('document:click', ['$event'])
  protected outside(e: Event): void {
    if (this.open() && !this.host.nativeElement.contains(e.target as Node)) {
      this.open.set(false);
      this.onTouched();
    }
  }
}
