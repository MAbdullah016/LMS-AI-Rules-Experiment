import type { CourseHandout, LearnerCourse, OutlineResume, OutlineSection } from '../../../types/course/course.types';

/**
 * PLACEHOLDER course data taken from the mockup (L1 / L1b / L2), served until the real backend has courses.
 * Override the list with backend/learner-courses.json. Lesson 1 matches the mockup; the other sections follow its pattern.
 */
export const COURSE_SEED: LearnerCourse = {
  course_id: 'ccs-100',
  title: 'Generative AI Fundamentals CCS-100',
  code: 'CCS-100',
  publisher: 'Pearson',
  ends_on: '2026-06-30',
  enrolled_at: '2026-05-07T00:00:00.000Z',
  status: 'IN_PROGRESS',
  certificate_eligible: false,
};

const lessonItems = (n: number, count: number, done: boolean[]): OutlineSection['items'] => [
  ...[1, 2, 3].map((k, i) => ({ id: `skill-${n}-${k}`, title: `Skill ${n}.${k}`, kind: 'skill' as const, completed: done[i] ?? false })),
  { id: `summary-${n}`, title: `Lesson ${n}: Summary`, kind: 'summary' as const, completed: done[3] ?? false },
  { id: `quiz-${n}`, title: `Lesson ${n}: Quiz (${count} Questions)`, kind: 'quiz' as const, completed: done[4] ?? false },
  { id: `labs-${n}`, title: `Lesson ${n}: Labs`, kind: 'lab' as const, completed: done[5] ?? false },
];

export const OUTLINE_SECTIONS_SEED: OutlineSection[] = [
  { id: 'overview', title: 'Course overview', kind: 'overview', items: [
    { id: 'overview-intro', title: 'Welcome and objectives', kind: 'summary', completed: true } ] },
  {
    id: 'lesson-1', title: 'Lesson 1: Generative AI Methods and Methodologies', kind: 'lesson',
    // Mockup: Skills 1.1, 1.2, 1.4, Summary, Quiz (8 Questions), Labs — all done except Skill 1.2.
    items: [
      { id: 'skill-1-1', title: 'Skill 1.1', kind: 'skill', completed: true },
      { id: 'skill-1-2', title: 'Skill 1.2', kind: 'skill', completed: false },
      { id: 'skill-1-4', title: 'Skill 1.4', kind: 'skill', completed: true },
      { id: 'summary-1', title: 'Lesson 1: Summary', kind: 'summary', completed: true },
      { id: 'quiz-1', title: 'Lesson 1: Quiz (8 Questions)', kind: 'quiz', completed: true },
      { id: 'labs-1', title: 'Lesson 1: Labs', kind: 'lab', completed: true },
    ],
  },
  { id: 'lesson-2', title: 'Lesson 2: Basic Prompt Engineering', kind: 'lesson', items: lessonItems(2, 8, []) },
  { id: 'lesson-3', title: 'Lesson 3: Prompt Refinement', kind: 'lesson', items: lessonItems(3, 8, []) },
  { id: 'practice-exam', title: 'Practice Exam', kind: 'practice_exam', items: [
    { id: 'practice-exam-1', title: 'Practice Exam', kind: 'quiz', completed: false } ] },
  { id: 'get-certified', title: 'Get Certified!', kind: 'certificate', items: [
    { id: 'certificate-requirements', title: 'Certificate requirements', kind: 'summary', completed: false } ] },
];

export const OUTLINE_RESUME_SEED: OutlineResume = { section_id: 'lesson-1', item_id: 'skill-1-4', label: 'Lesson 1 · Skill 1.4' };
export const HANDOUTS_SEED: CourseHandout[] = []; // mockup: "No handouts yet"

/** Courses staff can open (the learner's own list is separate: backend/learner-courses.json). */
export const COURSE_CATALOG: LearnerCourse[] = [
  COURSE_SEED,
  { ...COURSE_SEED, course_id: 'ai-900', title: 'Microsoft Azure AI Fundamentals AI-900', code: 'AI-900', publisher: 'Microsoft' },
  { ...COURSE_SEED, course_id: 'ceh', title: 'EC-Council Certified Ethical Hacker CEH', code: 'CEH', publisher: 'EC-Council' },
  { ...COURSE_SEED, course_id: 'ccna', title: 'Cisco Certified Network Associate CCNA', code: 'CCNA', publisher: 'Cisco' },
];

/** Same structure for every course (placeholder); only the first lesson's title is course specific. */
export function sectionsFor(courseId: string): OutlineSection[] {
  return OUTLINE_SECTIONS_SEED.map((s) =>
    s.id === 'lesson-1' && courseId !== 'ccs-100' ? { ...s, title: 'Lesson 1: Introduction' } : s,
  );
}

/**
 * A view with no progress: what a staff member sees as themselves, and what an "honor" user (a plain learner with
 * nothing completed) sees.
 */
export function withoutProgress(sections: OutlineSection[]): OutlineSection[] {
  return sections.map((s) => ({ ...s, items: s.items.map((i) => ({ ...i, completed: false })) }));
}

/** PLACEHOLDER per-student progress: deterministic, so the same student always looks the same. */
export function withStudentProgress(sections: OutlineSection[], studentId: number): { sections: OutlineSection[]; resume: OutlineResume | null } {
  let remaining = (studentId * 5) % 14;
  let resume: OutlineResume | null = null;
  const done = sections.map((s) => ({
    ...s,
    items: s.items.map((i) => {
      if (remaining > 0) {
        remaining -= 1;
        return { ...i, completed: true };
      }
      if (!resume) resume = { section_id: s.id, item_id: i.id, label: `${s.title.split(':')[0]} · ${i.title}` };
      return { ...i, completed: false };
    }),
  }));
  return { sections: done, resume };
}
