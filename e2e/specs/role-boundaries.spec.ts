import { expect, test } from '@playwright/test';

import { readSeededUsers } from '../src/users';

test.describe('Límites de rol', () => {
  test('estudiante no ve Instructor ni Administración', async ({ browser }) => {
    const users = readSeededUsers();
    const context = await browser.newContext({ storageState: users.student.storageState });
    const page = await context.newPage();
    await page.goto('/');
    const nav = page.getByLabel('Secciones de ILIA');
    await expect(nav.getByRole('link', { name: 'Instructor' })).toHaveCount(0);
    await expect(nav.getByRole('link', { name: 'Administración' })).toHaveCount(0);
    await context.close();
  });

  test('instructor ve Instructor y no Administración', async ({ browser }) => {
    const users = readSeededUsers();
    const context = await browser.newContext({ storageState: users.instructor.storageState });
    const page = await context.newPage();
    await page.goto('/');
    const nav = page.getByLabel('Secciones de ILIA');
    await expect(nav.getByRole('link', { name: 'Instructor' })).toBeVisible();
    await expect(nav.getByRole('link', { name: 'Administración' })).toHaveCount(0);
    await context.close();
  });

  test('admin ve Instructor y Administración', async ({ browser }) => {
    const users = readSeededUsers();
    const context = await browser.newContext({ storageState: users.admin.storageState });
    const page = await context.newPage();
    await page.goto('/');
    const nav = page.getByLabel('Secciones de ILIA');
    await expect(nav.getByRole('link', { name: 'Instructor' })).toBeVisible();
    await expect(nav.getByRole('link', { name: 'Administración' })).toBeVisible();
    await context.close();
  });

  test('estudiante recibe el vacío de instructor; admin entra al panel', async ({ browser }) => {
    const users = readSeededUsers();
    const student = await browser.newContext({ storageState: users.student.storageState });
    const studentPage = await student.newPage();
    await studentPage.goto('/instructor');
    await expect(studentPage.getByText('Esta sección es para instructores')).toBeVisible();
    await student.close();

    const admin = await browser.newContext({ storageState: users.admin.storageState });
    const adminPage = await admin.newPage();
    await adminPage.goto('/admin');
    await expect(adminPage.getByRole('heading', { name: 'Administración' })).toBeVisible();
    await admin.close();
  });
});
