import path from 'node:path';

import dotenv from 'dotenv';

dotenv.config({ path: path.join(__dirname, '..', '.env') });

function read(name: string, fallback?: string): string {
  return (process.env[name]?.trim() || fallback?.trim() || '').trim();
}

function required(name: string, fallback?: string): string {
  const value = read(name, fallback);
  if (!value) {
    throw new Error(
      `Missing ${name}. Copy e2e/env.example to e2e/.env and fill the values.`,
    );
  }
  return value;
}

/** Public web origin. Cookies only work when this matches the API origin. */
export const baseURL = read('E2E_BASE_URL', 'http://localhost:8080').replace(/\/$/, '');

/** API origin (same host as the web app in the edge topology). */
export const apiURL = read('E2E_API_URL', baseURL).replace(/\/$/, '');

export const apiPrefix = '/api/v1';

export function adminCredentials(): {
  email: string;
  password: string;
  fullName: string;
} {
  return {
    email: required('E2E_ADMIN_EMAIL', 'admin@ilia.local').toLowerCase(),
    password: required('E2E_ADMIN_PASSWORD'),
    fullName: required('E2E_ADMIN_NAME', 'Admin E2E'),
  };
}

/** Shared password for accounts created by the suite. */
export const e2ePassword = 'Una-clave-e2e1!';

export const authDir = path.join(__dirname, '..', '.auth');
export const usersFile = path.join(authDir, 'users.json');
