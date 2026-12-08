import fs from 'node:fs';

import { usersFile } from './env';

export type SeededUser = {
  id: string;
  email: string;
  fullName: string;
  givenName: string;
  password: string;
  role: 'student' | 'instructor' | 'admin';
  storageState: string;
};

export type SeededUsers = {
  student: SeededUser;
  instructor: SeededUser;
  admin: SeededUser;
  /** Extra student used when the admin changes someone's role in the UI. */
  promoteTarget: SeededUser;
  courses: Array<{ id: string; slug: string; title: string; level: string }>;
};

export function readSeededUsers(): SeededUsers {
  if (!fs.existsSync(usersFile)) {
    throw new Error(
      `Missing ${usersFile}. Run the Playwright global setup first (npx playwright test).`,
    );
  }
  return JSON.parse(fs.readFileSync(usersFile, 'utf8')) as SeededUsers;
}

export function firstName(fullName: string): string {
  return fullName.trim().split(/\s+/)[0] ?? 'Cuenta';
}
