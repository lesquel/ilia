import { expect, test } from '@playwright/test';

import { readSeededUsers } from '../src/users';

test.describe('Administrador', () => {
  test('abre el panel con resumen', async ({ page }) => {
    await page.goto('/admin');
    await expect(page.getByRole('heading', { name: 'Administración' })).toBeVisible();
    await expect(page.getByRole('tab', { name: 'Resumen' })).toBeVisible();
    await expect(page.getByText(/Usuarios|Inscripciones|Entregas|Cursos/i).first()).toBeVisible();
  });

  test('tiene Administración en la navegación', async ({ page }) => {
    await page.goto('/');
    const nav = page.getByLabel('Secciones de ILIA');
    await expect(nav.getByRole('link', { name: 'Administración' })).toBeVisible();
    await expect(nav.getByRole('link', { name: 'Instructor' })).toBeVisible();
  });

  test('lista usuarios y puede promover a instructor', async ({ page }) => {
    const users = readSeededUsers();
    await page.goto('/admin');
    await page.getByRole('tab', { name: 'Usuarios y roles' }).click();
    await expect(page.getByText('Usuarios y roles').first()).toBeVisible();

    const search = page.getByLabel('Buscar usuario');
    await search.fill(users.promoteTarget.email);
    await search.press('Enter');

    await expect(page.getByText(users.promoteTarget.email)).toBeVisible({ timeout: 15_000 });

    const row = page.locator('div', { hasText: users.promoteTarget.email }).first();
    await row.getByRole('button', { name: 'Instructor', exact: true }).click();
    await expect(page.getByRole('alert')).toContainText(/Cambiar/i);
    await page.getByRole('button', { name: 'Confirmar cambio de rol' }).click();
    await expect(row.getByText('Instructor', { exact: true }).first()).toBeVisible({
      timeout: 15_000,
    });
  });

  test('las pestañas de cohortes, uso y auditoría abren', async ({ page }) => {
    await page.goto('/admin');

    await page.getByRole('tab', { name: 'Cohortes' }).click();
    await expect(page.getByText(/Cohorte|código|charla/i).first()).toBeVisible();

    await page.getByRole('tab', { name: 'LLM y uso' }).click();
    await expect(page.getByText(/LLM|token|uso|consumo/i).first()).toBeVisible();

    await page.getByRole('tab', { name: 'Auditoría' }).click();
    await expect(page.getByText(/Auditoría|acciones|Cambio de rol/i).first()).toBeVisible();
  });

  test('el menú muestra el rol administrador', async ({ page }) => {
    const users = readSeededUsers();
    await page.goto('/');
    await page.getByLabel(`Cuenta de ${users.admin.givenName}`).click();
    await expect(page.getByText('Administrador', { exact: true })).toBeVisible();
  });
});
