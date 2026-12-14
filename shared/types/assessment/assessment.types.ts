import type { SelectOption } from '../common/option.types';

/** One Training Needs Analysis (TNA) question. */
export interface TnaQuestion {
  id: string;
  text: string;
  options: readonly SelectOption[];
}

export interface AssessmentAnswer {
  question_id: string;
  answer: string;
}
