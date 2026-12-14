import type { TnaQuestion } from '../../types/assessment/assessment.types';
import type { AssessmentAnswer } from '../../types/assessment/assessment.types';

/** An answer is valid when it is one of the question's own option values. */
export function isValidAnswer(question: TnaQuestion, answer: string): boolean {
  return question.options.some((o) => o.value === answer);
}

/** Ids of questions that have no (valid) answer yet. */
export function unansweredQuestionIds(
  questions: readonly TnaQuestion[],
  answers: readonly AssessmentAnswer[],
): string[] {
  const byId = new Map(answers.map((a) => [a.question_id, a.answer] as const));
  return questions.filter((q) => !isValidAnswer(q, byId.get(q.id) ?? '')).map((q) => q.id);
}
