import type { UserRole } from '../../types/user/user.types';
import { readJSON, writeJSON } from './db';

/** users.json record. Plain-text password: test API only, the real backend hashes. */
export interface UserRecord {
  user_id: number;
  name: string;
  role: UserRole;
  /** May be empty: an applicant can register with a mobile number only. CNIC always works for sign-in. */
  email: string;
  cnic?: string;
  password: string;
  status?: 'ACTIVE' | 'INACTIVE';
  /** Defaults to true: the learner has not seen the orientation yet. */
  first_login?: boolean;
}

/**
 * DEV-ONLY accounts, used ONLY while backend/users.json does not exist, so the sign-in screens can be tried.
 * The backend team replaces this by creating backend/users.json.
 */
const DEV_USERS: UserRecord[] = [
  { user_id: 1, name: 'Sara Learner', role: 'LEARNER', email: 'learner@example.com', cnic: '42101-1111111-1', password: 'Learner@123', first_login: true },
  { user_id: 2, name: 'Ali Admin', role: 'ADMIN', email: 'admin@example.com', password: 'Admin@123' },
  { user_id: 3, name: 'Nisa Instructor', role: 'INSTRUCTOR', email: 'instructor@example.com', password: 'Instructor@123' },
  { user_id: 4, name: 'Bilal Khan', role: 'LEARNER', email: 'bilal@example.com', cnic: '42101-2222222-2', password: 'Learner@123', first_login: false },
  { user_id: 5, name: 'Hira Malik', role: 'LEARNER', email: 'hira@example.com', cnic: '42101-3333333-3', password: 'Learner@123', first_login: false },
];

export const loadUsers = (): UserRecord[] => readJSON<{ users: UserRecord[] }>('users.json', { users: DEV_USERS }).users;
export const saveUsers = (users: UserRecord[]): void => writeJSON('users.json', { users });
