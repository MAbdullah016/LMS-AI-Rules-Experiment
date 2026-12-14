import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { LmsBackButtonComponent, LmsButtonComponent } from '@lms/ui';
import { OrientationFlowService } from '../orientation-flow.service';

interface LearnTip { title: string; text: string; }

/** Orientation 2/4 — How to learn: the parts of a course and how they fit together. */
@Component({
  selector: 'lms-orientation-how-to-learn',
  standalone: true,
  imports: [LmsButtonComponent, LmsBackButtonComponent],
  changeDetection: ChangeDetectionStrategy.OnPush,
  templateUrl: './how-to-learn.component.html',
  styleUrl: './how-to-learn.component.css',
})
export class OrientationHowToLearnComponent {
  private readonly router = inject(Router);

  protected readonly tips: readonly LearnTip[] = [
    { title: 'Course outline', text: 'Pick up where you left off, or open the outline to jump to any lesson.' },
    { title: 'Lessons and videos', text: 'Watch lectures with captions and speed controls. Bookmark pages and mark each one complete as you go.' },
    { title: 'Smart Tutor', text: 'Ask questions at any hour while you study. Answers come from this course only.' },
    { title: 'Quizzes and labs', text: 'Quizzes mark themselves and give feedback straight away. Quizzes have a limited number of attempts.' },
    { title: 'Progress and grades', text: 'Follow your completion and weighted grade. You need 80% to pass.' },
    { title: 'Certificate', text: 'When you meet the criteria, "Get Certified!" unlocks your certificate.' },
  ];

  constructor() { inject(OrientationFlowService).step.set(2); }

  protected back(): void { void this.router.navigateByUrl('/orientation/overview'); }
  protected next(): void { void this.router.navigateByUrl('/orientation/support'); }
}
