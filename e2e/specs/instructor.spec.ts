import { expect, test } from '@playwright/test';

import { readSeededUsers } from '../src/users';

test.describe('Instructor', () => {
  test('entra al aula y ve el saludo', async ({ page }) => {
    await page.goto('/instructor');
    await expect(page.getByRole('heading').first()).toBeVisible();
    await expect(page.getByText(/aula|curso|borrador/i).first()).toBeVisible();
  });

  test('tiene Instructor en la navegación y no Administración', async ({ page }) => {
    await page.goto('/');
    const nav = page.getByLabel('Secciones de ILIA');
    await expect(nav.getByRole('link', { name: 'Instructor' })).toBeVisible();
    await expect(nav.getByRole('link', { name: 'Administración' })).toHaveCount(0);
  });

  test('puede crear un borrador de curso', async ({ page }) => {
    const title = `Curso E2E ${Date.now()}`;
    await page.goto('/instructor');
    await page.getByRole('button', { name: 'Nuevo curso' }).click();
    await page.getByLabel('Título del curso').fill(title);
    await page.getByLabel('Resumen del curso').fill(
      'Resumen para la suite E2E: un borrador que no se publica solo.',
    );
    await page.getByRole('button', { name: 'Crear borrador' }).click();
    await expect(page).toHaveURL(/\/instructor\/courses\/[^/]+/, { timeout: 20_000 });
    await expect(page.getByText(title).first()).toBeVisible();
  });

  test('admin le queda vedado', async ({ page }) => {
    await page.goto('/admin');
    await expect(page.getByText('Esta sección es para administradores')).toBeVisible();
  });

  test('el menú muestra el rol instructor', async ({ page }) => {
    const users = readSeededUsers();
    await page.goto('/');
    await page.getByLabel(`Cuenta de ${users.instructor.givenName}`).click();
    await expect(page.getByText('Instructor', { exact: true })).toBeVisible();
  });


  test('la bandeja de entregas abre', async ({ page }) => {
    await page.goto('/instructor/submissions');
    await expect(
      page.getByText(/Todavía no hay entregas|entregas|corrección/i).first(),
    ).toBeVisible();
  });
});
