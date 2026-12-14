import type { AssessmentAnswer } from '../../types/assessment/assessment.types';

/** POST API_URL.APPLICANTS.SUBMIT_ASSESSMENT — one answer per question. */
export interface SubmitAssessmentRequest {
  answers: AssessmentAnswer[];
}
