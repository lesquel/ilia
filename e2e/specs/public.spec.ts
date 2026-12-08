import { expect, test } from '@playwright/test';

test.describe('Páginas públicas', () => {
  test('la portada ofrece entrar y crear cuenta', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByRole('link', { name: 'Iniciar sesión' }).first()).toBeVisible();
    await expect(page.getByRole('link', { name: 'Crear cuenta' }).first()).toBeVisible();
    await expect(page.getByRole('link', { name: 'Cursos' }).first()).toBeVisible();
  });

  test('el catálogo es legible sin sesión', async ({ page }) => {
    await page.goto('/catalog');
    await expect(
      page.getByText(/Todavía no hay cursos publicados|Catálogo|Buscar/i).first(),
    ).toBeVisible();
  });

  test('planes es público', async ({ page }) => {
    await page.goto('/plans');
    await expect(page.getByText(/plan|Gratis|Completo/i).first()).toBeVisible();
  });

  test('verificar certificado es público', async ({ page }) => {
    await page.goto('/verify');
    await expect(page.getByRole('heading', { name: /Verificar/i })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Verificar' })).toBeVisible();
  });

  test('términos y privacidad abren', async ({ page }) => {
    await page.goto('/terms');
    await expect(page.getByText(/Términos|condiciones/i).first()).toBeVisible();

    await page.goto('/privacy');
    await expect(page.getByText(/Privacidad|datos/i).first()).toBeVisible();
  });

  test('rutas con RequireAuth redirigen a login', async ({ page }) => {
    await page.goto('/account');
    await expect(page).toHaveURL(/\/login/);
    await expect(page.getByRole('heading', { name: 'Iniciar sesión' })).toBeVisible();
  });

  test('mis cursos sin sesión invita a entrar', async ({ page }) => {
    await page.goto('/my-courses');
    await expect(page.getByText('Inicia sesión para ver tus cursos')).toBeVisible();
  });
});

