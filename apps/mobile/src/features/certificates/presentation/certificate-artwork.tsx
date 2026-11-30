import { BadgeCheck } from 'lucide-react-native';
import { Platform, StyleSheet, Text, View } from 'react-native';

import { env } from '@/core/config/env';
import { useTheme } from '@/core/theme';
import { BrandMark } from '@/core/ui/brand-mark';
import { Icon } from '@/core/ui/icon';
import { formatIssueDate, type Certificate } from '@/features/certificates/domain/entities';
import { verificationUrl } from '@/features/certificates/domain/share';
import { CertificateQr } from './certificate-qr';

/** A digital certificate preview. A code is shown only for an issued certificate. */
export function CertificateArtwork({ certificate }: { certificate?: Certificate }) {
  const theme = useTheme();
  const preview = !certificate;
  const origin = env.webBaseUrl || (Platform.OS === 'web' && typeof window !== 'undefined' ? window.location.origin : undefined);

  return (
    <View
      accessibilityLabel={`${preview ? 'Vista previa del certificado' : 'Certificado'}: ${certificate?.courseTitle ?? 'Nombre del curso'}`}
      style={styles.sheet}
    >
      <View style={styles.innerFrame} />
      <View style={styles.topAccent} />
      <View style={styles.brand}><BrandMark variant="lockup" height={116} /></View>

      <View style={styles.content}>
        <View style={styles.rule} />
        <Text style={styles.eyebrow}>RECONOCIMIENTO DE APRENDIZAJE</Text>
        <Text style={styles.intro}>El Instituto Latinoamericano de Inteligencia Artificial otorga este reconocimiento a</Text>
        <Text style={[styles.holder, { fontFamily: theme.typography.display.family }]}>
          {certificate?.holderName ?? 'Tu nombre aquí'}
        </Text>
        <Text style={styles.intro}>por completar satisfactoriamente la ruta formativa</Text>
        <Text style={styles.course}>{certificate?.courseTitle ?? 'Nombre del curso'}</Text>
        <Text style={styles.closing}>En reconocimiento a su dedicación y aprendizaje.</Text>
      </View>

      <View style={styles.footer}>
        <View style={styles.footerBlock}>
          <Text style={styles.footerLabel}>CÓDIGO DE VERIFICACIÓN</Text>
          <Text selectable={!!certificate} style={styles.code}>
            {certificate?.code ?? 'Se asigna al completar el curso'}
          </Text>
        </View>
        <View style={styles.footerRight}>
          <View style={styles.footerBlockRight}>
            <Icon glyph={BadgeCheck} size={20} color="#0e58d6" />
            <View>
              <Text style={styles.footerLabel}>FECHA DE EMISIÓN</Text>
              <Text style={styles.date}>
                {certificate?.issuedAt ? formatIssueDate(certificate.issuedAt) : 'Al completar el curso'}
              </Text>
            </View>
          </View>
          {certificate && origin ? <View style={styles.qr}><CertificateQr value={verificationUrl(origin, certificate.code)} /></View> : null}
        </View>
      </View>
      {preview ? <View style={styles.previewStamp}><Text style={styles.previewText}>VISTA PREVIA</Text></View> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  sheet: { minHeight: 500, backgroundColor: '#fffefa', borderWidth: 1, borderColor: '#b7a778', padding: 34, overflow: 'hidden', justifyContent: 'space-between', position: 'relative' },
  innerFrame: { position: 'absolute', top: 9, bottom: 9, left: 9, right: 9, borderWidth: 1, borderColor: '#e5dcc5' },
  topAccent: { position: 'absolute', height: 4, top: 10, left: 10, right: 10, backgroundColor: '#1b70fe' },
  brand: { alignItems: 'center', marginTop: 12 },
  content: { alignItems: 'center', gap: 12, paddingHorizontal: 18, paddingVertical: 12 },
  rule: { width: 62, height: 2, backgroundColor: '#b59a57', marginBottom: 8 },
  eyebrow: { color: '#806322', fontSize: 11, fontWeight: '700', letterSpacing: 2.2, textAlign: 'center' },
  intro: { color: '#4a4a4a', fontSize: 14, lineHeight: 22, textAlign: 'center', maxWidth: 490 },
  holder: { color: '#111318', fontSize: 36, fontWeight: '800', lineHeight: 44, textAlign: 'center' },
  nameRule: { display: 'none', width: 230, maxWidth: '80%', height: 1, backgroundColor: '#c7d2df' },
  course: { color: '#111318', fontSize: 23, fontWeight: '700', lineHeight: 30, textAlign: 'center', maxWidth: 490 },
  closing: { color: '#595959', fontSize: 13, fontStyle: 'italic', textAlign: 'center', marginTop: 4 },
  footer: { borderTopWidth: 1, borderTopColor: '#d8cfb8', paddingTop: 18, flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'flex-end', gap: 16 },
  footerBlock: { gap: 5, flex: 1, minWidth: 180 },
  footerBlockRight: { flexDirection: 'row', alignItems: 'center', gap: 8 },
  footerRight: { flexDirection: 'row', alignItems: 'center', flexWrap: 'wrap', gap: 18 },
  qr: { padding: 4, borderWidth: 1, borderColor: '#dce3eb', backgroundColor: '#ffffff' },
  footerLabel: { color: '#595959', fontSize: 10, fontWeight: '700', letterSpacing: 1.1 },
  code: { color: '#111318', fontSize: 14, fontWeight: '700', letterSpacing: 0.6 },
  date: { color: '#2a2a2a', fontSize: 12, marginTop: 4 },
  previewStamp: { position: 'absolute', top: 29, right: 27, borderWidth: 1, borderColor: '#b7c6d8', backgroundColor: '#f4f7fb', paddingHorizontal: 8, paddingVertical: 5 },
  previewText: { color: '#0a43a8', fontSize: 10, fontWeight: '700', letterSpacing: 1 },
});
