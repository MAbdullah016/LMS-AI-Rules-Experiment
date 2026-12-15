import type { SubmitAssessmentRequest } from '../../api/request-models/submit-assessment.request';
import type { TnaQuestion } from '../../types/assessment/assessment.types';
import { unansweredQuestionIds } from '../rules/assessment.rules';

/** Returns question_id -> message for every unanswered / invalid answer. Empty object = valid. */
export function validateSubmitAssessment(
  body: Partial<SubmitAssessmentRequest> | null | undefined,
  questions: readonly TnaQuestion[],
): Record<string, string> {
  const answers = body && Array.isArray(body.answers) ? body.answers : [];
  const errors: Record<string, string> = {};
  for (const id of unansweredQuestionIds(questions, answers)) errors[id] = 'Please answer this question';
  return errors;
}
