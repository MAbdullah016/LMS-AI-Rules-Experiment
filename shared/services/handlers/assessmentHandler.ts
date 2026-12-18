import type { Envelope } from '../../api/contracts/envelope.contract';
import type { SubmitAssessmentRequest } from '../../api/request-models/submit-assessment.request';
import type {
  AssessmentQuestionsResponse,
  SubmitAssessmentResponse,
} from '../../api/response-models/assessment.response';
import { API_URL } from '../api_url';
import { httpClient } from '../request/httpClient';
import { toEnvelope } from '../request/errorHandler';

/** getQuestions — GET /api/v1/assessment/questions/. */
export async function getQuestions(): Promise<Envelope<AssessmentQuestionsResponse>> {
  const res = await httpClient.get(API_URL.ASSESSMENT.QUESTIONS);
  return toEnvelope<AssessmentQuestionsResponse>(res);
}

/** submitAssessment — POST /api/v1/applicants/me/assessment/. `answers` is questionId -> chosen option value. */
export async function submitAssessment(answers: Record<string, string>): Promise<Envelope<SubmitAssessmentResponse>> {
  const body: SubmitAssessmentRequest = {
    answers: Object.entries(answers).map(([question_id, answer]) => ({ question_id, answer })),
  };
  const res = await httpClient.post(API_URL.APPLICANTS.SUBMIT_ASSESSMENT, body);
  return toEnvelope<SubmitAssessmentResponse>(res);
}
