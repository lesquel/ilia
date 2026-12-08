import { expect, test } from '@playwright/test';

import { logoutViaUi } from '../src/auth-ui';
import { readSeededUsers } from '../src/users';

test.describe('Cuenta', () => {
  test('abre tu cuenta con nombre y correo', async ({ page }) => {
    const users = readSeededUsers();
    await page.goto('/account');
    await expect(page.getByLabel('Nombre y apellido')).toHaveValue(users.student.fullName);
    await expect(page.getByText(users.student.email).first()).toBeVisible();
  });

  test('cerrar sesión vuelve al modo invitado', async ({ page }) => {
    const users = readSeededUsers();
    await page.goto('/');
    await logoutViaUi(page, users.student.givenName);
    await expect(page.getByRole('link', { name: 'Iniciar sesión' }).first()).toBeVisible();
    await page.goto('/account');
    await expect(page).toHaveURL(/\/login/);
  });
});
