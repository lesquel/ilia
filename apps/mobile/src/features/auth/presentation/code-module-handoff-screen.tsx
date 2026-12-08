import { useEffect, useState } from 'react';
import { Platform, Pressable, StyleSheet, Text, View } from 'react-native';
import { Link } from 'expo-router';

import { useTheme } from '@/core/theme';
import {
  codeModuleUrl,
  officialCodeModule,
  openOfficialCodeModule,
} from '@/features/auth/data/code-module-access';

/** Abre el laboratorio de Victor (SSO) desde el temario Python. */
export function CodeModuleHandoffScreen() {
  const theme = useTheme();
  const [pending, setPending] = useState(true);
  const [error, setError] = useState('');

  const open = async () => {
    setPending(true);
    setError('');
    try {
      if (Platform.OS !== 'web' || !officialCodeModule || !codeModuleUrl) {
        throw new Error('El laboratorio de código solo está disponible en la web con sesión ILIA.');
      }
      await openOfficialCodeModule();
    } catch (cause) {
      setError(
        cause instanceof Error && !(cause instanceof TypeError)
          ? cause.message
          : 'No pudimos abrir el laboratorio de código. Inténtalo de nuevo.',
      );
      setPending(false);
    }
  };

  useEffect(() => {
    void open();
  }, []);

  return (
    <View style={[styles.screen, { backgroundColor: theme.colors.bg }]}>
      <Text
        style={[styles.title, { color: theme.colors.ink, fontFamily: theme.typography.displayBold.family }]}
        accessibilityRole="header"
      >
        Laboratorio de código
      </Text>
      <Text style={[styles.body, { color: theme.colors.neutral[700] }]}>
        {pending
          ? 'Abriendo el módulo ILIA · Código…'
          : 'No se pudo abrir el laboratorio. Puedes reintentar o volver al curso.'}
      </Text>
      {error ? (
        <Text accessibilityRole="alert" style={[styles.error, { color: theme.colors.accentRamp[700] }]}>
          {error}
        </Text>
      ) : null}
      {!pending ? (
        <View style={styles.actions}>
          <Pressable
            onPress={() => void open()}
            accessibilityRole="button"
            style={{
              paddingHorizontal: 16,
              paddingVertical: 12,
              borderRadius: theme.radius.md,
              backgroundColor: theme.colors.accentButton,
            }}
          >
            <Text style={styles.cta}>Reintentar</Text>
          </Pressable>
          <Link href="/catalog/python-para-docentes-demo" asChild>
            <Pressable accessibilityRole="link">
              <Text style={[styles.back, { color: theme.colors.neutral[700] }]}>Volver al curso</Text>
            </Pressable>
          </Link>
        </View>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    justifyContent: 'center',
    padding: 24,
    gap: 12,
    maxWidth: 480,
    alignSelf: 'center',
    width: '100%',
  },
  title: { fontSize: 28 },
  body: { fontSize: 16, lineHeight: 24 },
  error: { fontSize: 14, lineHeight: 20 },
  actions: { marginTop: 8, gap: 16 },
  cta: { color: '#ffffff', fontWeight: '600', fontSize: 15 },
  back: { fontSize: 14, textDecorationLine: 'underline' },
});
