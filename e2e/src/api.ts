import { apiPrefix, apiURL } from './env';

export type Role = 'student' | 'instructor' | 'admin';

export type ApiUser = {
  id: string;
  email: string;
  full_name: string;
  role: Role;
};

type SessionBody = {
  access_token?: string | null;
  user: ApiUser;
};

async function request<T>(
  path: string,
  init: RequestInit & { token?: string | null } = {},
): Promise<{ status: number; body: T; headers: Headers }> {
  const headers = new Headers(init.headers);
  headers.set('Content-Type', 'application/json');
  headers.set('X-Client-Platform', 'native');
  if (init.token) {
    headers.set('Authorization', `Bearer ${init.token}`);
  }

  const response = await fetch(`${apiURL}${apiPrefix}${path}`, {
    ...init,
    headers,
  });

  const text = await response.text();
  const body = (text ? JSON.parse(text) : null) as T;
  return { status: response.status, body, headers: response.headers };
}

export async function tryLogin(
  email: string,
  password: string,
): Promise<SessionBody | null> {
  const { status, body } = await request<SessionBody>('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  });
  if (status !== 200 || !body.access_token) {
    return null;
  }
  return body;
}

export async function login(email: string, password: string): Promise<SessionBody> {
  const session = await tryLogin(email, password);
  if (!session) {
    throw new Error(
      `Login failed for ${email}. ` +
        `The suite tried to bootstrap the admin; check E2E_ADMIN_* and ILIA_DATABASE_URL.`,
    );
  }
  return session;
}

export async function register(input: {
  email: string;
  fullName: string;
  password: string;
}): Promise<SessionBody> {
  const { status, body } = await request<SessionBody & { error?: { code?: string } }>(
    '/auth/register',
    {
      method: 'POST',
      body: JSON.stringify({
        email: input.email,
        full_name: input.fullName,
        password: input.password,
      }),
    },
  );
  if (status !== 201 || !body.access_token) {
    throw new Error(
      `Register failed for ${input.email} (HTTP ${status}): ${JSON.stringify(body)}`,
    );
  }
  return body;
}

export async function changeRole(
  adminToken: string,
  userId: string,
  role: Role,
): Promise<ApiUser> {
  const { status, body } = await request<ApiUser>(`/admin/users/${userId}/role`, {
    method: 'POST',
    token: adminToken,
    body: JSON.stringify({ role }),
  });
  if (status !== 200) {
    throw new Error(`Role change failed for ${userId} → ${role} (HTTP ${status})`);
  }
  return body;
}

export async function listCourses(token?: string | null): Promise<
  Array<{ id: string; slug: string; title: string; level: string }>
> {
  const { status, body } = await request<{
    items: Array<{ id: string; slug: string; title: string; level: string }>;
  }>('/catalog/courses?limit=20', { method: 'GET', token });
  if (status !== 200) {
    throw new Error(`Catalog list failed (HTTP ${status})`);
  }
  return body.items ?? [];
}

export async function health(): Promise<void> {
  const response = await fetch(`${apiURL}/health`);
  if (!response.ok) {
    throw new Error(`API health check failed at ${apiURL}/health (HTTP ${response.status})`);
  }
}
