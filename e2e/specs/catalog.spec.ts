import { expect, test } from '@playwright/test';

import { readSeededUsers } from '../src/users';

test.describe('Catálogo', () => {
  test('muestra cursos publicados o el vacío claro', async ({ page }) => {
    const users = readSeededUsers();
    await page.goto('/catalog');

    if (users.courses.length === 0) {
      await expect(page.getByText('Todavía no hay cursos publicados')).toBeVisible();
      return;
    }

    await expect(page.getByText(users.courses[0]!.title).first()).toBeVisible();
  });

  test('abre el detalle de un curso publicado', async ({ page }) => {
    const users = readSeededUsers();
    test.skip(users.courses.length === 0, 'Sin catálogo sembrado (seed_catalog)');

    const course = users.courses[0]!;
    await page.goto(`/catalog/${course.slug}`);
    await expect(page.getByText(course.title).first()).toBeVisible();
    await expect(page.getByText(/Inscribirme|Iniciar sesión|Continuar|Repasar/i).first()).toBeVisible();
  });

  test('la búsqueda no rompe el catálogo vacío filtrado', async ({ page }) => {
    await page.goto('/catalog');
    const search = page.getByLabel('Buscar un curso');
    await search.fill('zzz-curso-inexistente-e2e');
    await search.press('Enter');
    await expect(
      page.getByText(/No encontramos cursos|Todavía no hay cursos|Prueba con otra/i).first(),
    ).toBeVisible();
  });
});
