export interface ApplyStepDef {
  title: string;
  description?: string;
}

/** The application steps shown in the sidebar stepper. After enrolment the applicant creates a password, then signs in. */
export const APPLY_STEPS: readonly ApplyStepDef[] = [
  { title: 'Register', description: 'Your details' },
  { title: 'Eligibility', description: 'Automatic check' },
  { title: 'Needs assessment', description: 'Short questionnaire' },
  { title: 'Placement', description: 'Track and cohort' },
  { title: 'Enrol', description: 'Confirm your seat' },
  { title: 'Create password', description: 'Set up your sign-in' },
];
