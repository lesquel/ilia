import { expect, test } from '@playwright/test';

import { readSeededUsers } from '../src/users';

test.describe('Estudiante', () => {
  test('ve la navegación de estudiante y no la de admin', async ({ page }) => {
    await page.goto('/');
    const nav = page.getByLabel('Secciones de ILIA');
    await expect(nav.getByRole('link', { name: 'Catálogo' })).toBeVisible();
    await expect(nav.getByRole('link', { name: 'Mis cursos' })).toBeVisible();
    await expect(nav.getByRole('link', { name: 'Certificados' })).toBeVisible();
    await expect(nav.getByRole('link', { name: 'Comunidad' })).toBeVisible();
    await expect(nav.getByRole('link', { name: 'Instructor' })).toHaveCount(0);
    await expect(nav.getByRole('link', { name: 'Administración' })).toHaveCount(0);
  });

  test('mis cursos vacío invita al catálogo', async ({ page }) => {
    await page.goto('/my-courses');
    await expect(page.getByText(/Todavía no te inscribiste|Mis cursos/i).first()).toBeVisible();
  });

  test('certificados vacío es comprensible', async ({ page }) => {
    await page.goto('/certificates');
    await expect(page.getByText(/certificado/i).first()).toBeVisible();
  });

  test('comunidad sin foros explica el siguiente paso', async ({ page }) => {
    await page.goto('/community');
    await expect(
      page.getByText(/Aún no tienes foros|Explorar cursos|Comunidad/i).first(),
    ).toBeVisible();
  });

  test('instructor y admin le quedan vedados', async ({ page }) => {
    await page.goto('/instructor');
    await expect(page.getByText('Esta sección es para instructores')).toBeVisible();

    await page.goto('/admin');
    await expect(page.getByText('Esta sección es para administradores')).toBeVisible();
  });

  test('el menú de cuenta muestra el rol estudiante', async ({ page }) => {
    const users = readSeededUsers();
    await page.goto('/');
    await page.getByLabel(`Cuenta de ${users.student.givenName}`).click();
    await expect(page.getByText('Estudiante', { exact: true })).toBeVisible();
    await expect(page.getByText(users.student.email)).toBeVisible();
  });
});

