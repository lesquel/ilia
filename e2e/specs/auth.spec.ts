import { expect, test } from '@playwright/test';

import { loginViaUi, logoutViaUi, registerViaUi } from '../src/auth-ui';
import { e2ePassword } from '../src/env';

test.describe('Autenticación', () => {
  test('rechaza credenciales incorrectas', async ({ page }) => {
    await page.goto('/login');
    await page.getByLabel('Correo electrónico').fill('nadie@colegio.edu');
    await page.getByLabel('Contraseña', { exact: true }).fill('Clave-incorrecta1!');
    await page.getByRole('button', { name: 'Entrar', exact: true }).click();
    await expect(page.getByRole('alert')).toContainText(/correo o la contraseña/i);
  });

  test('pide correo y contraseña si faltan', async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: 'Entrar', exact: true }).click();
    await expect(page.getByRole('alert')).toContainText(/correo y tu contraseña/i);
  });

  test('registro, sesión y cierre de sesión', async ({ page }) => {
    const stamp = `${Date.now()}`;
    const fullName = 'Carla Nueva';
    const email = `e2e.registro.${stamp}@colegio.edu`;

    await registerViaUi(page, {
      fullName,
      email,
      password: e2ePassword,
      givenName: 'Carla',
    });

    await expect(page.getByLabel('Cuenta de Carla')).toBeVisible();
    await logoutViaUi(page, 'Carla');

    await loginViaUi(page, {
      email,
      password: e2ePassword,
      givenName: 'Carla',
    });
    await expect(page.getByLabel('Cuenta de Carla')).toBeVisible();
  });

  test('un invitado ve el enlace a crear cuenta desde login', async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('link', { name: 'Crear cuenta' }).click();
    await expect(page).toHaveURL(/\/register/);
    await expect(page.getByRole('heading', { name: 'Crear cuenta' })).toBeVisible();
  });

  test('olvidé mi contraseña es alcanzable', async ({ page }) => {
    await page.goto('/forgot-password');
    await expect(page.getByLabel('Correo electrónico')).toBeVisible();
  });
});
