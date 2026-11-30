import { Platform } from 'react-native';
import * as Print from 'expo-print';
import * as Sharing from 'expo-sharing';

import type { Certificate } from '@/features/certificates/domain/entities';
import { publicOrigin } from '@/features/certificates/presentation/share-certificate-card';
import { certificateDocumentHtml } from './certificate-document';

/** Opens the browser's Save as PDF flow or the native share/save sheet. */
export async function saveCertificatePdf(certificate: Certificate): Promise<void> {
  const html = certificateDocumentHtml(
    certificate,
    publicOrigin(),
    Platform.OS === 'web',
  );

  if (Platform.OS === 'web') {
    if (typeof window === 'undefined') {
      throw new Error('No encontramos una ventana para preparar el certificado.');
    }

    const printWindow = window.open('', '_blank');
    if (!printWindow) {
      throw new Error('El navegador bloqueó la vista de impresión. Permite la pestaña y vuelve a intentarlo.');
    }
    printWindow.document.open();
    printWindow.document.write(html);
    printWindow.document.close();
    return;
  }

  const { uri } = await Print.printToFileAsync({ html, width: 842, height: 595 });
  if (!(await Sharing.isAvailableAsync())) {
    throw new Error('No hay una aplicación disponible para guardar o compartir el PDF.');
  }

  await Sharing.shareAsync(uri, {
    dialogTitle: 'Guardar certificado ILIA',
    mimeType: 'application/pdf',
    UTI: '.pdf',
  });
}
