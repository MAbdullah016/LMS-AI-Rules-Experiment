/**
 * The "test service that pretends to be the backend". Runs server-side only —
 * imported by scripts/mock-server.ts, never by the browser bundle.
 */
import './handlers/auth.handlers';
import './handlers/applicants.handlers';
import './handlers/assessment.handlers';
import './handlers/placement.handlers';
import './handlers/enrolment.handlers';
import './handlers/account.handlers';
import './handlers/learnerCourses.handlers';
import './handlers/catalogCourses.handlers';
