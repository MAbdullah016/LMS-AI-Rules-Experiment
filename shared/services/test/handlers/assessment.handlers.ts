import type { SubmitAssessmentRequest } from '../../../api/request-models/submit-assessment.request';
import type { AssessmentQuestionsResponse, SubmitAssessmentResponse } from '../../../api/response-models/assessment.response';
import type { TnaQuestion } from '../../../types/assessment/assessment.types';
import { PLACEMENT_SEED } from '../../../utils/constants/placement';
import { TNA_QUESTIONS } from '../../../utils/constants/tna-questions';
import { validateSubmitAssessment } from '../../../validation/schemas/submit-assessment.schema';
import { registerRoute } from '../testRouter';
import { readJSON } from '../db';
import { logActivity } from '../activity';
import { loadApplicants, lookupApplicant, saveApplicants } from '../applicantStore';

/** backend/assessment-questions.json overrides the built-in placeholder questions when present. */
function loadQuestions(): readonly TnaQuestion[] {
  return readJSON<{ questions: readonly TnaQuestion[] }>('assessment-questions.json', { questions: TNA_QUESTIONS }).questions;
}

// GET /api/v1/assessment/questions/ (token required)
registerRoute('GET', '/api/v1/assessment/questions/', () => {
  const response: AssessmentQuestionsResponse = { questions: [...loadQuestions()] };
  return { status: 200, body: response };
});

// POST /api/v1/applicants/assessment/ (token required)
registerRoute('POST', '/api/v1/applicants/assessment/', ({ auth, body }) => {
  const db = loadApplicants();
  const lookup = lookupApplicant(db, auth);
  if (!lookup.found) return lookup.result;

  const { index, record } = lookup;
  if (record.eligible === false) {
    return { status: 403, body: { code: 'NOT_ELIGIBLE', message: 'This application is not eligible for the assessment.' } };
  }

  const fieldErrors = validateSubmitAssessment(body as Partial<SubmitAssessmentRequest>, loadQuestions());
  if (Object.keys(fieldErrors).length > 0) {
    return {
      status: 422,
      body: { code: 'VALIDATION_FAILED', message: 'Please answer every question.', field_errors: fieldErrors },
    };
  }

  // PLACEHOLDER placement engine: everyone gets the seed placement.
  db.applicants[index] = {
    ...record,
    answers: (body as Partial<SubmitAssessmentRequest>).answers ?? [],
    placement: { ...PLACEMENT_SEED },
    application_status: 'PLACED',
  };
  saveApplicants(db); // <-- real disk write
  logActivity(`Needs assessment completed: ${record.full_name}`, 'success');

  const response: SubmitAssessmentResponse = { applicant_id: record.applicant_id, application_status: 'PLACED' };
  return { status: 200, body: response };
});
