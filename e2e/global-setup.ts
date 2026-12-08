import fs from 'node:fs';
import path from 'node:path';

import { chromium, type FullConfig } from '@playwright/test';

import { changeRole, health, listCourses, login, register } from './src/api';
import { loginViaUi } from './src/auth-ui';
import { ensureBootstrapAdmin } from './src/bootstrap-admin';
import { authDir, e2ePassword, usersFile } from './src/env';
import { firstName, type SeededUser, type SeededUsers } from './src/users';

function stamp(): string {
  return `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

async function ensureAccount(input: {
  email: string;
  fullName: string;
  password: string;
}): Promise<{ id: string; email: string; fullName: string; token: string }> {
  try {
    const session = await register(input);
    return {
      id: session.user.id,
      email: session.user.email,
      fullName: session.user.full_name,
      token: session.access_token!,
    };
  } catch {
    const session = await login(input.email, input.password);
    return {
      id: session.user.id,
      email: session.user.email,
      fullName: session.user.full_name,
      token: session.access_token!,
    };
  }
}

async function saveStorageState(
  baseURL: string,
  user: Omit<SeededUser, 'storageState'>,
  storagePath: string,
): Promise<void> {
  const browser = await chromium.launch();
  const context = await browser.newContext({ baseURL, locale: 'es-EC' });
  const page = await context.newPage();
  await loginViaUi(page, {
    email: user.email,
    password: user.password,
    givenName: user.givenName,
  });
  await context.storageState({ path: storagePath });
  await browser.close();
}

async function globalSetup(config: FullConfig): Promise<void> {
  await health();

  fs.mkdirSync(authDir, { recursive: true });

  const admin = await ensureBootstrapAdmin();
  const adminSession = {
    access_token: admin.token,
    user: {
      id: admin.id,
      email: admin.email,
      full_name: admin.fullName,
      role: 'admin' as const,
    },
  };

  const runId = stamp();
  const studentInput = {
    email: `e2e.student.${runId}@colegio.edu`,
    fullName: 'Ana Estudiante',
    password: e2ePassword,
  };
  const instructorInput = {
    email: `e2e.instructor.${runId}@colegio.edu`,
    fullName: 'Eduardo Instructor',
    password: e2ePassword,
  };
  const promoteInput = {
    email: `e2e.promote.${runId}@colegio.edu`,
    fullName: 'Luis Promovido',
    password: e2ePassword,
  };

  const studentAccount = await ensureAccount(studentInput);
  const instructorAccount = await ensureAccount(instructorInput);
  const promoteAccount = await ensureAccount(promoteInput);

  await changeRole(adminSession.access_token!, instructorAccount.id, 'instructor');

  const courses = await listCourses(adminSession.access_token);

  const adminUser: SeededUser = {
    id: admin.id,
    email: admin.email,
    fullName: admin.fullName,
    givenName: firstName(admin.fullName),
    password: admin.password,
    role: 'admin',
    storageState: path.join(authDir, 'admin.json'),
  };
  const student: SeededUser = {
    id: studentAccount.id,
    email: studentAccount.email,
    fullName: studentAccount.fullName,
    givenName: firstName(studentAccount.fullName),
    password: studentInput.password,
    role: 'student',
    storageState: path.join(authDir, 'student.json'),
  };
  const instructor: SeededUser = {
    id: instructorAccount.id,
    email: instructorAccount.email,
    fullName: instructorAccount.fullName,
    givenName: firstName(instructorAccount.fullName),
    password: instructorInput.password,
    role: 'instructor',
    storageState: path.join(authDir, 'instructor.json'),
  };
  const promoteTarget: SeededUser = {
    id: promoteAccount.id,
    email: promoteAccount.email,
    fullName: promoteAccount.fullName,
    givenName: firstName(promoteAccount.fullName),
    password: promoteInput.password,
    role: 'student',
    storageState: path.join(authDir, 'promote-target.json'),
  };

  const baseURL = config.projects[0]?.use?.baseURL;
  if (!baseURL) {
    throw new Error('playwright.config.ts must set use.baseURL');
  }

  await saveStorageState(baseURL, adminUser, adminUser.storageState);
  await saveStorageState(baseURL, student, student.storageState);
  await saveStorageState(baseURL, instructor, instructor.storageState);
  await saveStorageState(baseURL, promoteTarget, promoteTarget.storageState);

  const seeded: SeededUsers = {
    admin: adminUser,
    student,
    instructor,
    promoteTarget,
    courses,
  };
  fs.writeFileSync(usersFile, JSON.stringify(seeded, null, 2));
}

export default globalSetup;
