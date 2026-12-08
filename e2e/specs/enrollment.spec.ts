import { expect, test } from '@playwright/test';

import { readSeededUsers } from '../src/users';

test.describe('Inscripción', () => {
  test('un estudiante puede inscribirse en un curso publicado', async ({ page }) => {
    const users = readSeededUsers();
    test.skip(users.courses.length === 0, 'Sin catálogo sembrado (seed_catalog)');

    const course = users.courses[0]!;
    await page.goto(`/catalog/${course.slug}`);

    const enroll = page.getByRole('button', { name: 'Inscribirme' });
    await expect(enroll).toBeVisible();
    await enroll.click();

    await expect(
      page.getByText(/Continuar|Lección|temario|Ya estás|progreso/i).first(),
    ).toBeVisible({ timeout: 20_000 });

    await page.goto('/my-courses');
    await expect(page.getByText(course.title).first()).toBeVisible({ timeout: 15_000 });
  });

  test('sin cursos, mis cursos sigue siendo usable', async ({ page }) => {
    const users = readSeededUsers();
    test.skip(users.courses.length > 0, 'Hay cursos: el vacío no aplica');
    await page.goto('/my-courses');
    await expect(page.getByText(/Todavía no te inscribiste/i)).toBeVisible();
  });
});

