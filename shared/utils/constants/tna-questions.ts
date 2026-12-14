import type { TnaQuestion } from '../../types/assessment/assessment.types';

const FREQ = [
  { value: 'never', label: 'Never' },
  { value: 'occasionally', label: 'Occasionally' },
  { value: 'weekly', label: 'Weekly' },
  { value: 'daily', label: 'Daily' },
] as const;
const LEVEL = [
  { value: 'basic', label: 'Basic' },
  { value: 'intermediate', label: 'Intermediate' },
  { value: 'advanced', label: 'Advanced' },
  { value: 'expert', label: 'Expert' },
] as const;
const COMFORT = [
  { value: 'not', label: 'Not at all' },
  { value: 'somewhat', label: 'Somewhat' },
  { value: 'comfortable', label: 'Comfortable' },
  { value: 'very', label: 'Very comfortable' },
] as const;

/**
 * Training Needs Analysis — 12 questions.
 * Only question 3 comes from the mockup; every other question is a PLACEHOLDER.
 * The test API serves these when backend/assessment-questions.json does not exist.
 */
export const TNA_QUESTIONS: readonly TnaQuestion[] = [
  { id: 'q1', text: 'What best describes your current situation?', options: [
    { value: 'student', label: 'Student' }, { value: 'graduate', label: 'Fresh graduate' },
    { value: 'professional', label: 'Working professional' }, { value: 'freelancer', label: 'Freelancer' } ] },
  { id: 'q2', text: 'How would you rate your general computer skills?', options: LEVEL },
  { id: 'q3', text: 'How often do you currently use AI tools in your work or studies?', options: FREQ },
  { id: 'q4', text: 'Which kinds of AI tools have you tried?', options: [
    { value: 'none', label: 'None yet' }, { value: 'chat', label: 'Chat assistants' },
    { value: 'creative', label: 'Image or code tools' }, { value: 'several', label: 'Several types' } ] },
  { id: 'q5', text: 'Have you done any earlier training in AI or data?', options: [
    { value: 'none', label: 'None' }, { value: 'self', label: 'Self-learning' },
    { value: 'course', label: 'A short course' }, { value: 'degree', label: 'Formal degree' } ] },
  { id: 'q6', text: 'How comfortable are you writing prompts for AI tools?', options: COMFORT },
  { id: 'q7', text: 'How well do you understand how AI models work?', options: LEVEL },
  { id: 'q8', text: 'How often do you work with data, such as spreadsheets or databases?', options: FREQ },
  { id: 'q9', text: 'Do you have any programming experience?', options: [
    { value: 'none', label: 'None' }, { value: 'beginner', label: 'Beginner' },
    { value: 'intermediate', label: 'Intermediate' }, { value: 'advanced', label: 'Advanced' } ] },
  { id: 'q10', text: 'How many hours a week can you give to learning?', options: [
    { value: 'lt3', label: 'Under 3' }, { value: '3-5', label: '3 to 5' },
    { value: '6-8', label: '6 to 8' }, { value: 'gt8', label: 'More than 8' } ] },
  { id: 'q11', text: 'What is your main goal for this programme?', options: [
    { value: 'job', label: 'Get a job' }, { value: 'work', label: 'Do better at my current work' },
    { value: 'freelance', label: 'Start freelancing' }, { value: 'study', label: 'Study or research' } ] },
  { id: 'q12', text: 'Do you have a computer and reliable internet?', options: [
    { value: 'both', label: 'Both' }, { value: 'internet', label: 'Internet only' },
    { value: 'computer', label: 'Computer only' }, { value: 'neither', label: 'Neither' } ] },
];
