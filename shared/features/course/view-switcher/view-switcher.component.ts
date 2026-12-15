import { ChangeDetectionStrategy, Component, ElementRef, HostListener, inject, input, signal } from '@angular/core';
import { getCourseStudents } from '@lms/services';
import type { CourseStudent } from '@lms/types';
import { ViewAsService } from '../view-as.service';

type Choice = 'staff' | 'honor' | 'student';

/**
 * Multi-Role Course View Switcher: lets staff see the course as Staff, as a Specific student, or as an Honor user,
 * so they can audit exactly what a learner sees. Shown to staff only.
 */
@Component({
  selector: 'lms-view-switcher',
  standalone: true,
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './view-switcher.component.html',
  styleUrl: './view-switcher.component.css',
})
export class ViewSwitcherComponent {
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);
  protected readonly viewAs = inject(ViewAsService);

  readonly courseId = input.required<string>();

  protected readonly open = signal(false);
  /** The student list is showing (after choosing "Specific student"). */
  protected readonly choosingStudent = signal(false);
  protected readonly students = signal<readonly CourseStudent[] | null>(null);
  protected readonly loadingStudents = signal(false);
  protected readonly studentsError = signal<string | null>(null);

  protected toggle(): void {
    const opening = !this.open();
    this.open.set(opening);
    this.choosingStudent.set(opening && this.viewAs.mode() === 'student');
    if (opening && this.viewAs.mode() === 'student') void this.loadStudents();
  }

  protected isChecked(choice: Choice): boolean {
    return choice === 'student' ? this.choosingStudent() || this.viewAs.mode() === 'student' : !this.choosingStudent() && this.viewAs.mode() === choice;
  }

  protected pick(choice: Choice): void {
    if (choice === 'staff') this.viewAs.setStaff();
    else if (choice === 'honor') this.viewAs.setHonor();
    if (choice === 'student') {
      this.choosingStudent.set(true);
      void this.loadStudents();
      return;
    }
    this.close();
  }

  protected pickStudent(student: CourseStudent): void {
    this.viewAs.setStudent(student);
    this.close();
  }

  protected async loadStudents(): Promise<void> {
    if (this.students() || this.loadingStudents()) return;
    this.loadingStudents.set(true);
    this.studentsError.set(null);
    const res = await getCourseStudents(this.courseId());
    this.loadingStudents.set(false);
    if (res.status === 'success') this.students.set(res.data.students);
    else this.studentsError.set(res.message);
  }

  protected retry(): void {
    this.students.set(null);
    void this.loadStudents();
  }

  protected close(): void {
    this.open.set(false);
    this.choosingStudent.set(false);
  }

  @HostListener('document:keydown.escape')
  protected onEscape(): void { this.close(); }

  @HostListener('document:click', ['$event'])
  protected onDocumentClick(event: Event): void {
    if (this.open() && !this.host.nativeElement.contains(event.target as Node)) this.close();
  }
}
