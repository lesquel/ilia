import { describe, expect, it } from 'vitest';

import type { Certificate } from '@/features/certificates/domain/entities';
import { certificateDocumentHtml } from './certificate-document';

const validCertificate: Certificate = {
  id: 'certificate-1',
  code: 'ILIA-7K2Q-ABCD',
  courseTitle: 'IA para preparar tu próxima clase',
  holderName: 'Ana Docente',
  issuedAt: '2026-11-26T12:00:00Z',
  status: 'valid',
};

describe('certificateDocumentHtml', () => {
  it('creates a branded landscape certificate with a verifier QR', () => {
    const html = certificateDocumentHtml(validCertificate, 'https://ilia.example');

    expect(html).toContain('@page { size: A4 landscape;');
    expect(html).toContain('data:image/jpeg;base64,');
    expect(html).toContain('Ana Docente');
    expect(html).toContain('IA para preparar tu próxima clase');
    expect(html).toContain('ILIA-7K2Q-ABCD');
    expect(html).toContain('class="qr"');
    expect(html).toContain('https://ilia.example/verify/ILIA-7K2Q-ABCD');
  });

  it('escapes certificate text and omits QR when no origin is set', () => {
    const html = certificateDocumentHtml({
      ...validCertificate,
      holderName: '<script>alert(1)</script>',
      courseTitle: 'Curso & evaluación',
    });

    expect(html).toContain('&lt;script&gt;alert(1)&lt;/script&gt;');
    expect(html).toContain('Curso &amp; evaluación');
    expect(html).not.toContain('<svg class="qr"');
    expect(html).not.toContain('window.print()');
  });

  it('does not create a printable proof for a revoked certificate', () => {
    expect(() => certificateDocumentHtml({ ...validCertificate, status: 'revoked' })).toThrow(
      'Solo se puede guardar un certificado vigente.',
    );
  });
});
