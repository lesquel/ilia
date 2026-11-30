import { formatIssueDate, type Certificate } from '@/features/certificates/domain/entities';
import { qrMatrix, verificationUrl } from '@/features/certificates/domain/share';
import { CERTIFICATE_LOGO_DATA_URI } from './certificate-logo-data';

/** Self-contained A4 landscape markup for the browser print dialog and native PDF renderer. */
export function certificateDocumentHtml(
  certificate: Certificate,
  origin?: string,
  autoPrint = false,
): string {
  if (certificate.status !== 'valid') {
    throw new Error('Solo se puede guardar un certificado vigente.');
  }

  const safeName = escapeHtml(certificate.holderName);
  const safeCourse = escapeHtml(certificate.courseTitle);
  const safeCode = escapeHtml(certificate.code);
  const issueDate = escapeHtml(formatIssueDate(certificate.issuedAt) || 'Fecha no disponible');
  const verifiedUrl = origin ? verificationUrl(origin, certificate.code) : undefined;
  const qr = verifiedUrl ? verificationQr(verifiedUrl) : '';
  const verificationLine = verifiedUrl
    ? `<span class="verification-url">${escapeHtml(verifiedUrl)}</span>`
    : '';
  const printScript = autoPrint
    ? '<script>window.addEventListener("load",()=>window.setTimeout(()=>window.print(),250));</script>'
    : '';

  return `<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Certificado ILIA · ${safeName}</title>
  <style>
    @page { size: A4 landscape; margin: 0; }
    * { box-sizing: border-box; }
    html, body { width: 297mm; height: 210mm; margin: 0; background: #fffefa; }
    body { color: #111318; font-family: Georgia, "Times New Roman", serif; }
    .sheet { position: relative; width: 297mm; height: 210mm; padding: 15mm 19mm 13mm; display: flex; flex-direction: column; justify-content: space-between; overflow: hidden; }
    .frame { position: absolute; inset: 4mm; border: 1px solid #b7a778; pointer-events: none; }
    .inner-frame { position: absolute; inset: 6.5mm; border: 1px solid #e5dcc5; pointer-events: none; }
    .top-accent { position: absolute; top: 6.5mm; left: 6.5mm; right: 6.5mm; height: 1mm; background: #1b70fe; }
    .brand { width: 46mm; height: 36mm; object-fit: contain; align-self: center; margin-top: 2mm; }
    .content { position: relative; z-index: 1; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 3mm; padding: 0 17mm; }
    .rule { width: 22mm; height: .7mm; background: #b59a57; margin-bottom: 1mm; }
    .eyebrow { color: #806322; font: 700 10pt Arial, sans-serif; letter-spacing: 2.2pt; }
    .intro { max-width: 180mm; color: #4a4a4a; font-size: 13pt; line-height: 1.45; }
    .holder { max-width: 240mm; font: 700 31pt Arial, sans-serif; line-height: 1.15; overflow-wrap: anywhere; }
    .course { max-width: 210mm; font: 700 21pt Arial, sans-serif; line-height: 1.25; overflow-wrap: anywhere; }
    .closing { margin-top: 1mm; color: #595959; font-size: 12pt; font-style: italic; }
    .footer { position: relative; z-index: 1; display: flex; align-items: flex-end; justify-content: space-between; gap: 12mm; border-top: 1px solid #d8cfb8; padding-top: 5mm; font-family: Arial, sans-serif; }
    .code-block { display: flex; flex-direction: column; gap: 2mm; min-width: 66mm; }
    .label { color: #595959; font: 700 8pt Arial, sans-serif; letter-spacing: 1pt; }
    .code { font: 700 12pt Arial, sans-serif; letter-spacing: .5pt; }
    .issued { margin-left: auto; display: flex; align-items: center; gap: 3mm; }
    .date { margin-top: 1mm; color: #2a2a2a; font-size: 10pt; }
    .seal { width: 8mm; height: 8mm; color: #0e58d6; }
    .qr { width: 25mm; height: 25mm; padding: 1mm; border: 1px solid #dce3eb; background: #fff; }
    .qr rect { fill: #fff; }
    .qr path { fill: #111; }
    .verification-url { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
    @media screen { body { width: 297mm; height: 210mm; margin: 12px auto; box-shadow: 0 2px 20px #0002; } }
    @media print { html, body { print-color-adjust: exact; -webkit-print-color-adjust: exact; } }
  </style>
</head>
<body>
  <main class="sheet">
    <div class="frame"></div><div class="inner-frame"></div><div class="top-accent"></div>
    <img class="brand" src="${CERTIFICATE_LOGO_DATA_URI}" alt="ILIA, Instituto Latinoamericano de Inteligencia Artificial">
    <section class="content">
      <div class="rule"></div>
      <div class="eyebrow">RECONOCIMIENTO DE APRENDIZAJE</div>
      <div class="intro">El Instituto Latinoamericano de Inteligencia Artificial otorga este reconocimiento a</div>
      <div class="holder">${safeName}</div>
      <div class="intro">por completar satisfactoriamente la ruta formativa</div>
      <div class="course">${safeCourse}</div>
      <div class="closing">En reconocimiento a su dedicación y aprendizaje.</div>
    </section>
    <footer class="footer">
      <div class="code-block"><span class="label">CÓDIGO DE VERIFICACIÓN</span><span class="code">${safeCode}</span>${verificationLine}</div>
      <div class="issued">
        <svg class="seal" viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" d="M12 2.5 15 4l3.4-.1.7 3.3 2.4 2.4-1.5 3 0 3.4-3.3.7-2.4 2.4-3-1.5-3.4 0-.7-3.3-2.4-2.4 1.5-3 0-3.4 3.3-.7L10 2.8l2 1.7Z"/><path fill="none" stroke="currentColor" stroke-width="2" d="m8.5 12.2 2.2 2.2 4.8-5"/></svg>
        <div><div class="label">FECHA DE EMISIÓN</div><div class="date">${issueDate}</div></div>
      </div>
      ${qr}
    </footer>
  </main>
  ${printScript}
</body>
</html>`;
}

function verificationQr(url: string): string {
  const matrix = qrMatrix(url);
  const quietZone = 4;
  const extent = matrix.size + quietZone * 2;
  let path = '';
  matrix.rows.forEach((row, y) => {
    row.forEach((dark, x) => {
      if (dark) path += `M${x + quietZone} ${y + quietZone}h1v1h-1z`;
    });
  });

  return `<svg class="qr" viewBox="0 0 ${extent} ${extent}" role="img" aria-label="Código QR para verificar el certificado"><rect width="${extent}" height="${extent}"/><path d="${path}"/></svg>`;
}

function escapeHtml(value: string): string {
  return value.replace(/[&<>"']/g, (character) => {
    const replacements: Record<string, string> = {
      '&': '&amp;',
      '<': '&lt;',
      '>': '&gt;',
      '"': '&quot;',
      "'": '&#39;',
    };
    return replacements[character] ?? character;
  });
}
