import { expect, type Page } from '@playwright/test';

/** Fill the login form and wait until the session chrome appears. */
export async function loginViaUi(
  page: Page,
  credentials: { email: string; password: string; givenName: string },
): Promise<void> {
  await page.goto('/login');
  await expect(page.getByRole('heading', { name: 'Iniciar sesión' })).toBeVisible();

  await page.getByLabel('Correo electrónico').fill(credentials.email);
  await page.getByLabel('Contraseña', { exact: true }).fill(credentials.password);
  await page.getByRole('button', { name: 'Entrar', exact: true }).click();

  await expect(page.getByLabel(`Cuenta de ${credentials.givenName}`)).toBeVisible({
    timeout: 20_000,
  });
}

export async function registerViaUi(
  page: Page,
  input: { fullName: string; email: string; password: string; givenName: string },
): Promise<void> {
  await page.goto('/register');
  await expect(page.getByRole('heading', { name: 'Crear cuenta' })).toBeVisible();

  await page.getByLabel('Nombre y apellido').fill(input.fullName);
  await page.getByLabel('Correo electrónico').fill(input.email);
  await page.getByLabel('Contraseña', { exact: true }).fill(input.password);
  await page
    .getByRole('checkbox', {
      name: 'Acepto los Términos de uso y la Política de privacidad',
    })
    .click();
  await page.getByRole('button', { name: 'Crear cuenta' }).click();

  await expect(page.getByLabel(`Cuenta de ${input.givenName}`)).toBeVisible({
    timeout: 20_000,
  });
}

export async function logoutViaUi(page: Page, givenName: string): Promise<void> {
  await page.getByLabel(`Cuenta de ${givenName}`).click();
  await page.getByRole('button', { name: 'Cerrar sesión' }).click();
  await expect(page.getByRole('link', { name: 'Iniciar sesión' }).first()).toBeVisible({
    timeout: 15_000,
  });
}

export async function openAccountMenu(page: Page, givenName: string): Promise<void> {
  await page.getByLabel(`Cuenta de ${givenName}`).click();
}
