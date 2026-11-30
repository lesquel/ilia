import { describe, expect, it } from 'vitest';

import {
  CERTIFICATE_PLAN_FEATURE,
  CERTIFICATE_PROOF,
  PLAN_BLOCKS_CERTIFICATE,
  PLAN_PRO_DESCRIPTION,
  certificateCopyIsHonest,
} from './copy';

describe('certificate copy', () => {
  it.each([
    CERTIFICATE_PROOF,
    PLAN_BLOCKS_CERTIFICATE,
    CERTIFICATE_PLAN_FEATURE,
    PLAN_PRO_DESCRIPTION,
  ])('does not promise ministry or professional accreditation: %s', (line) => {
    expect(certificateCopyIsHonest(line)).toBe(true);
  });

  it('rejects a claim that the certificate is official', () => {
    expect(
      certificateCopyIsHonest('Certificado oficial del Ministerio de Educación.'),
    ).toBe(false);
  });

  it('says the proof is a code anyone can check', () => {
    expect(CERTIFICATE_PROOF.toLowerCase()).toContain('código');
    expect(CERTIFICATE_PROOF.toLowerCase()).toMatch(/verific/);
    expect(CERTIFICATE_PROOF).toMatch(/pdf/i);
  });

  it('explains that an issued certificate can be saved or printed as a PDF', () => {
    expect(CERTIFICATE_PROOF.toLowerCase()).toContain('pdf');
    expect(CERTIFICATE_PROOF.toLowerCase()).toMatch(/guardar|imprimir/);
  });
});
