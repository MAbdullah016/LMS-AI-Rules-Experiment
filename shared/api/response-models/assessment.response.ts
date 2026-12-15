import type { ApplicationStatus } from '../../types/applicant/applicant.types';
import type { TnaQuestion } from '../../types/assessment/assessment.types';

/** GET API_URL.ASSESSMENT.QUESTIONS */
export interface AssessmentQuestionsResponse {
  questions: TnaQuestion[];
}

/** POST API_URL.APPLICANTS.SUBMIT_ASSESSMENT */
export interface SubmitAssessmentResponse {
  applicant_id: number;
  application_status: ApplicationStatus;
}
