import type { Href } from 'expo-router';
import {
  Award,
  Download,
  ExternalLink,
  QrCode,
  ShieldCheck,
} from 'lucide-react-native';
import { useEffect, useState, type ReactNode } from 'react';
import { Platform, ScrollView, StyleSheet, Text, View } from 'react-native';

import { useWindowDimensions } from '@/core/ui/responsive-dimensions';

import { breakpoint, useTheme } from '@/core/theme';
import { EmptyState, ErrorState } from '@/core/ui/state-view';
import {
  Card,
  OutlineButton,
  OutlineLink,
  ScreenHeader,
} from '@/core/ui/surface';
import { useSession } from '@/features/auth';
import { useMyCertificates } from '@/features/certificates/application/use-certificates';
import { CERTIFICATE_PROOF } from '@/features/certificates/domain/copy';
import type { Certificate } from '@/features/certificates/domain/entities';
import { CertificateArtwork } from '@/features/certificates/presentation/certificate-artwork';
import { summarizeProgress } from '@/features/certificates/domain/achievements';
import { AchievementGallery } from '@/features/certificates/presentation/achievement-gallery';
import {
  achievementUnlockBanner,
  useSyncAchievements,
} from '@/features/notifications/application/use-notifications';
import { MyCertificatesScreenSkeleton } from '@/features/certificates/presentation/my-certificates-screen-skeleton';
import { useMyCourses } from '@/features/enrollment/application/use-enrollment';
import {
  ShareCertificateCard,
  publicOrigin,
} from '@/features/certificates/presentation/share-certificate-card';
import { saveCertificatePdf } from '@/features/certificates/presentation/certificate-pdf';

const CONTENT_MAX_WIDTH = 960;
const CONTENT_PADDING = 20.4;
const GRID_GAP = 13.6;

export function MyCertificatesScreen() {
  const { width } = useWindowDimensions();
  const { isAuthenticated, isLoading: isCheckingSession } = useSession();
  const { certificates, isLoading, error, refetch } = useMyCertificates();

  if (isCheckingSession) {
    return (
      <Screen>
        <MyCertificatesScreenSkeleton label="Cargando" withHeader />
      </Screen>
    );
  }

  if (!isAuthenticated) {
    return (
      <Screen>
        {/* Carrying the destination, so signing in returns here rather than
            dropping the person on the catalogue. */}
        <EmptyState
          glyph={Award}
          title="Inicia sesión para ver tus certificados"
          hint="Tus certificados quedan guardados en tu cuenta."
          action={{ label: 'Iniciar sesión', href: '/login?next=/certificates' as Href }}
        />
      </Screen>
    );
  }

  if (error) {
    return (
      <Screen>
        <ErrorState error={error} onRetry={() => void refetch()} />
      </Screen>
    );
  }

  // Two across when there is room; a lone certificate keeps one column's width
  // instead of stretching over the page.
  const columns = width >= breakpoint.compact ? 2 : 1;
  const contentWidth = Math.min(width, CONTENT_MAX_WIDTH) - CONTENT_PADDING * 2;
  const cardWidth = (contentWidth - GRID_GAP * (columns - 1)) / columns;

  return (
    <Screen>
      <ScreenHeader
        title="Certificados"
        subtitle="Reconoce tus avances y muestra lo que ya completaste."
        actions={<OutlineLink href="/verify" label="Verificar un certificado" glyph={ShieldCheck} />}
      />

      {isLoading ? (
        <MyCertificatesScreenSkeleton label="Cargando tus certificados" />
      ) : (
        <>
          <AchievementsSection />
          <View style={styles.gallery}>
            <View style={styles.galleryHead}>
              <Text accessibilityRole="header" style={styles.galleryTitle}>Así se verá tu certificado</Text>
              <Text style={styles.galleryHint}>Un diseño clásico con la identidad oficial de ILIA y un código que cualquiera puede verificar.</Text>
            </View>
            <CertificateArtwork certificate={certificates.find((item) => item.status === 'valid')} />
            <Text style={styles.galleryFootnote}>{certificates.some((item) => item.status === 'valid') ? CERTIFICATE_PROOF : 'Vista previa: tu nombre y el código aparecerán cuando completes un curso. ' + CERTIFICATE_PROOF}</Text>
          </View>
          {certificates.length === 0 ? (
            <EmptyState
              glyph={Award}
              title="Tu próximo logro empieza en un curso"
              hint="Completa las lecciones y aprueba las actividades. Tu certificado verificable aparecerá aquí."
              action={{ label: 'Explorar cursos', href: '/catalog' }}
            />
          ) : (
            <View style={columns > 1 ? styles.grid : styles.stack}>
              {certificates.map((certificate) => (
                <View key={certificate.id} style={columns > 1 ? { width: cardWidth } : undefined}>
                  <CertificateCard certificate={certificate} />
                </View>
              ))}
            </View>
          )}
        </>
      )}
    </Screen>
  );
}

function AchievementsSection() {
  const theme = useTheme();
  const { courses, isLoading, error, refetch } = useMyCourses();
  const { mutate: syncAchievements, data: syncResult } = useSyncAchievements();
  const sources = courses.map(({ progress }) => ({
    completedLessons: progress.completedLessons,
    passedActivityCount: progress.passedActivityIds.length,
    isFinished: progress.isFinished,
  }));

  useEffect(() => {
    if (isLoading || error) return;
    syncAchievements(
      summarizeProgress(
        courses.map(({ progress }) => ({
          completedLessons: progress.completedLessons,
          passedActivityCount: progress.passedActivityIds.length,
          isFinished: progress.isFinished,
        })),
      ),
    );
  }, [isLoading, error, courses, syncAchievements]);

  const banner = achievementUnlockBanner(syncResult);

  if (isLoading) return null;
  if (error) return <ErrorState error={error} onRetry={() => void refetch()} />;

  return (
    <View style={styles.achievementsBlock}>
      {banner ? (
        <View
          accessibilityRole="alert"
          style={[
            styles.unlockBanner,
            {
              backgroundColor: theme.colors.accentRamp[100],
              borderColor: theme.colors.accentRamp[300],
              borderRadius: theme.radius.md,
            },
          ]}
        >
          <Text style={[styles.unlockBannerText, { color: theme.colors.accentRamp[900] }]}>
            {banner}
          </Text>
        </View>
      ) : null}
      <AchievementGallery courses={sources} />
    </View>
  );
}

function Screen({ children }: { children: ReactNode }) {
  const theme = useTheme();

  return (
    <ScrollView style={{ backgroundColor: theme.colors.bg }} contentContainerStyle={styles.content}>
      {children}
    </ScrollView>
  );
}

function CertificateCard({ certificate }: { certificate: Certificate }) {
  const theme = useTheme();
  const valid = certificate.status === 'valid';
  const canShare = valid && publicOrigin() !== undefined;
  const [sharing, setSharing] = useState(false);
  const [savingPdf, setSavingPdf] = useState(false);
  const [pdfNotice, setPdfNotice] = useState<string | null>(null);

  async function savePdf() {
    setSavingPdf(true);
    setPdfNotice(null);
    try {
      await saveCertificatePdf(certificate);
      setPdfNotice(
        Platform.OS === 'web'
          ? 'Vista de impresión abierta. Elige «Guardar como PDF».'
          : 'Elige dónde guardar el PDF en el menú que se abrió.',
      );
    } catch (error) {
      setPdfNotice(error instanceof Error ? error.message : 'No pudimos preparar el PDF. Inténtalo otra vez.');
    } finally {
      setSavingPdf(false);
    }
  }

  return (
    <Card style={styles.card}>
      <View style={styles.head}>
        <Text style={[styles.status, { color: valid ? theme.colors.accentAlt : theme.colors.neutral[600] }]}>{valid ? 'CERTIFICADO VÁLIDO' : 'CERTIFICADO REVOCADO'}</Text>
        <Text style={[styles.course, { color: theme.colors.text }]}>{certificate.courseTitle}</Text>
        <Text style={[styles.holder, { color: theme.colors.neutral[600] }]}>{certificate.holderName}</Text>
      </View>
      <Text selectable style={[styles.code, { color: theme.colors.text }]}>{certificate.code}</Text>

      {/* A real link, so the holder can send it to whoever needs to check. */}
      <View style={styles.actions}>
        {valid ? (
          <OutlineButton
            label={savingPdf ? 'Preparando PDF…' : 'Guardar PDF'}
            glyph={Download}
            disabled={savingPdf}
            onPress={() => void savePdf()}
          />
        ) : null}
        <OutlineLink
          href={`/verify/${certificate.code}`}
          label="Ver la página de verificación"
          glyph={ExternalLink}
        />
        {/* A revoked certificate proves nothing, so there is nothing to share;
            without a public address there is no link to put in the QR. */}
        {canShare ? (
          <OutlineButton
            label={sharing ? 'Ocultar tarjeta' : 'Compartir'}
            glyph={QrCode}
            accessibilityLabel={
              sharing ? 'Ocultar la tarjeta para compartir' : 'Compartir el certificado con un QR'
            }
            onPress={() => setSharing((open) => !open)}
          />
        ) : null}
      </View>
      {pdfNotice ? (
        <Text accessibilityLiveRegion="polite" style={[styles.pdfNotice, { color: theme.colors.neutral[700] }]}>
          {pdfNotice}
        </Text>
      ) : null}
      {canShare && sharing ? <ShareCertificateCard certificate={certificate} /> : null}
    </Card>
  );
}

const styles = StyleSheet.create({
  content: {
    padding: CONTENT_PADDING,
    maxWidth: CONTENT_MAX_WIDTH,
    width: '100%',
    alignSelf: 'center',
    gap: 20.4,
  },
  grid: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'stretch', gap: GRID_GAP },
  stack: { gap: GRID_GAP },
  card: { flexGrow: 1 },
  gallery: { gap: 16, marginBottom: 10 },
  galleryHead: { gap: 4 },
  galleryTitle: { fontSize: 21, fontWeight: '700', color: '#111111' },
  galleryHint: { fontSize: 14, lineHeight: 21, color: '#595959' },
  galleryFootnote: { fontSize: 12, lineHeight: 18, color: '#595959' },
  head: { gap: 6.8 },
  status: { fontSize: 11, fontWeight: '700', letterSpacing: 1 },
  course: { fontSize: 20, fontWeight: '700', lineHeight: 26, letterSpacing: -0.2 },
  holder: { fontSize: 14 },
  code: { fontSize: 17, fontWeight: '700', letterSpacing: 1.2 },
  actions: { flexDirection: 'row', flexWrap: 'wrap', gap: 10.2 },
  pdfNotice: { fontSize: 13, lineHeight: 19 },
  achievementsBlock: { gap: 12 },
  unlockBanner: {
    borderWidth: 1,
    paddingHorizontal: 14,
    paddingVertical: 10,
  },
  unlockBannerText: { fontSize: 14, fontWeight: '600', lineHeight: 20 },
});
