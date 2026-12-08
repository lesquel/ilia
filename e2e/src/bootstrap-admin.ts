import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

import { tryLogin } from './api';
import { adminCredentials } from './env';

function loadEnvFile(filePath: string): Record<string, string> {
  if (!fs.existsSync(filePath)) {
    return {};
  }
  const out: Record<string, string> = {};
  for (const line of fs.readFileSync(filePath, 'utf8').split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('#')) continue;
    const eq = trimmed.indexOf('=');
    if (eq <= 0) continue;
    const key = trimmed.slice(0, eq).trim();
    let value = trimmed.slice(eq + 1).trim();
    if (
      (value.startsWith('"') && value.endsWith('"')) ||
      (value.startsWith("'") && value.endsWith("'"))
    ) {
      value = value.slice(1, -1);
    }
    if (!(key in process.env) || process.env[key] === '') {
      out[key] = value;
    }
  }
  return out;
}

/**
 * Ensure the first administrator exists for the E2E suite.
 *
 * There is no HTTP provisioning endpoint. The canonical path is the API CLI
 * `create-admin`, which reads ILIA_BOOTSTRAP_ADMIN_* and refuses production.
 */
export async function ensureBootstrapAdmin(): Promise<{
  email: string;
  password: string;
  fullName: string;
  id: string;
  token: string;
}> {
  const admin = adminCredentials();
  const existing = await tryLogin(admin.email, admin.password);
  if (existing?.user.role === 'admin' && existing.access_token) {
    return {
      email: existing.user.email,
      password: admin.password,
      fullName: existing.user.full_name,
      id: existing.user.id,
      token: existing.access_token,
    };
  }

  const repoRoot = path.resolve(__dirname, '..', '..');
  const apiDir = path.join(repoRoot, 'apps', 'api');
  const fileEnv = {
    ...loadEnvFile(path.join(repoRoot, '.env')),
    ...loadEnvFile(path.join(apiDir, '.env')),
  };

  const result = spawnSync('uv', ['run', 'python', '-m', 'app.cli', 'create-admin'], {
    cwd: apiDir,
    env: {
      ...process.env,
      ...fileEnv,
      ILIA_BOOTSTRAP_ADMIN_EMAIL: admin.email,
      ILIA_BOOTSTRAP_ADMIN_NAME: admin.fullName,
      ILIA_BOOTSTRAP_ADMIN_PASSWORD: admin.password,
    },
    encoding: 'utf8',
    shell: process.platform === 'win32',
  });

  const session = await tryLogin(admin.email, admin.password);
  if (session?.access_token && session.user.role === 'admin') {
    return {
      email: session.user.email,
      password: admin.password,
      fullName: session.user.full_name,
      id: session.user.id,
      token: session.access_token,
    };
  }

  throw new Error(
    `Could not bootstrap admin ${admin.email}. ` +
      `create-admin exit=${result.status}. stdout=${result.stdout || ''} stderr=${result.stderr || ''}`,
  );
}
