import { Link, useLocalSearchParams, useRouter } from 'expo-router';
import {
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View
} from 'react-native';

import { useWindowDimensions } from '@/core/ui/responsive-dimensions';

import { INSTITUTE_SHORT_NAME } from '@/core/brand';
import { ApiError } from '@/core/errors/api-error';
import { breakpoint, useTheme } from '@/core/theme';
import { MascotGuide } from '@/core/ui/mascot-guide';
import { ErrorState } from '@/core/ui/state-view';
import { Card, OutlineLink, PrimaryButton, SubCard } from '@/core/ui/surface';
import { useEntitlements } from '@/features/billing';
import { isPythonCodeCourse } from '@/features/catalog/domain/course-category';
import { CodeModuleHandoffScreen } from '@/features/auth/presentation/code-module-handoff-screen';
import { useDraft } from '@/features/lab/application/use-draft';
import { useActivity, useSubmitPrompt } from '@/features/lab/application/use-lab';
import { MAX_PROMPT_CHARS, canSubmit } from '@/features/lab/domain/entities';
import { liaMarginNotes } from '@/features/lab/domain/margin-notes';
import { AttemptHistory } from '@/features/lab/presentation/attempt-history';
import { LabScreenSkeleton } from '@/features/lab/presentation/lab-screen-skeleton';
import { PromptSignalsPanel } from '@/features/lab/presentation/prompt-signals-panel';

function messageFor(error: unknown): string {
  if (!(error instanceof ApiError)) return 'No pudimos enviar tu prompt.';

  switch (error.code) {
    case 'submission_in_flight':
      return 'Ese intento ya se está evaluando. Espera unos segundos.';
    case 'no_attempts_left':
      return 'Ya usaste todos los intentos de esta actividad.';
    case 'evaluation_quota_exceeded':
      return 'Se te acabaron las lecturas de este mes. El cupo se renueva el día 1.';
    case 'prompt_too_long':
      return `El prompt no puede superar los ${MAX_PROMPT_CHARS} caracteres.`;
    case 'empty_prompt':
      return 'Escribe un prompt antes de enviar.';
    case 'network_error':
      return 'No pudimos conectarnos. Revisa tu conexión.';
    default:
      return 'No pudimos enviar tu prompt.';
  }
}

function draftHint(status: 'idle' | 'saving' | 'saved', restored: boolean): string {
  if (status === 'saving') return 'Guardando…';
  if (restored && status === 'saved') return 'Recuperamos el borrador';
  if (status === 'saved') return 'Borrador guardado';
  return '';
}

export function LabScreen() {
  const theme = useTheme();
  const router = useRouter();
  const { width } = useWindowDimensions();
  const isWide = width >= breakpoint.compact;
  const { activityId } = useLocalSearchParams<{ activityId: string }>();
  const id = activityId ?? '';

  const { activity, isLoading, error, refetch } = useActivity(id);
  const submit = useSubmitPrompt(id);
  const { entitlements } = useEntitlements();
  const { text: prompt, setText: setPrompt, status, restored, clear } = useDraft(id);

  if (isLoading) {
    return <LabScreenSkeleton />;
  }

  if (error || !activity) {
    return (
      <View style={[styles.screen, { backgroundColor: theme.colors.bg }]}>
        <ErrorState error={error} onRetry={() => void refetch()} />
      </View>
    );
  }

  // La práctica de Python no es el lab de prompts: abre el módulo de Victor.
  if (isPythonCodeCourse({ slug: activity.courseSlug })) {
    return <CodeModuleHandoffScreen />;
  }

  const quotaLeft = entitlements?.evaluationsRemaining ?? null;
  const outOfQuota = quotaLeft === 0;
  const outOfAttempts = activity.attemptsLeft === 0;
  const ready = canSubmit(activity, prompt) && !outOfQuota && !submit.isPending;
  const remaining = MAX_PROMPT_CHARS - prompt.length;
  const hasStartedWriting = prompt.trim().length > 0;
  const marginNotes = liaMarginNotes(activity.requirements, prompt, activity.checks);
  const missingNote = marginNotes.find((note) => !note.isPresent);

  const send = () => {
    if (!ready) return;
    submit.mutate(prompt.trim(), {
      onSuccess: (submission) => {
        void clear();
        router.push(`/lab/submissions/${submission.id}`);
      },
    });
  };

  return (
    <KeyboardAvoidingView
      style={{ flex: 1, backgroundColor: theme.colors.bg }}
      behavior={Platform.OS === 'ios' ? 'padding' : undefined}
    >
      <ScrollView contentContainerStyle={styles.content} keyboardShouldPersistTaps="handled">
        {/* The lab URL carries no course, so the way back has to be explicit. */}
        {activity.courseSlug ? (
          <Link
            href={`/catalog/${activity.courseSlug}`}
            style={[styles.back, { color: theme.colors.accentAlt }]}
          >
            ← Curso
          </Link>
        ) : null}
        <View style={styles.kickerRow}>
          <View style={[styles.signalSquare, { backgroundColor: theme.colors.accent }]} />
          <Text style={[styles.kicker, { color: theme.colors.accentAlt }]}>
            Taller · Instituto {INSTITUTE_SHORT_NAME}
          </Text>
        </View>

        <View style={styles.headingRow}>
          <View style={styles.headingCopy}>
            <Text style={[styles.title, { color: theme.colors.text }]} accessibilityRole="header">{activity.title}</Text>
            <Text style={[styles.lede, { color: theme.colors.neutral[700] }]}>
              Escribes el pedido. Sale una hoja. El lunes fotocopias lo que sirve.
            </Text>
          </View>
          <MascotGuide
            line="Escribes el pedido. Yo lo leo."
            lineKey={`lab-folio-${activity.id}`}
            holdMood="write"
            size={88}
          />
        </View>

        <Text style={[styles.statement, { color: theme.colors.neutral[600] }]}>
          {activity.statement.replace(/\s+/g, ' ').trim()}
        </Text>

        <View style={[styles.folio, isWide ? styles.folioWide : undefined]}>
          <Card style={[styles.paper, isWide ? styles.paperWide : undefined]}>
            <View style={styles.paperHint}>
              <Text style={[styles.hintText, { color: theme.colors.neutral[600] }]}>
                {draftHint(status, restored) || 'Tu pedido'}
              </Text>
              <Text style={[styles.hintText, { color: theme.colors.neutral[600] }]}>
                {activity.attemptsLeft} de {activity.maxAttempts}{' '}
                {activity.maxAttempts === 1 ? 'intento' : 'intentos'}
                {remaining < 200 ? ` · ${remaining} caracteres` : ''}
              </Text>
            </View>
            <TextInput
              value={prompt}
              onChangeText={setPrompt}
              multiline
              textAlignVertical="top"
              maxLength={MAX_PROMPT_CHARS}
              placeholder="Escribe aquí el pedido que le vas a dar a la herramienta…"
              placeholderTextColor={theme.colors.neutral[500]}
              accessibilityLabel="Tu prompt"
              style={[
                styles.editor,
                { color: theme.colors.text },
              ]}
            />
          </Card>

          {marginNotes.length > 0 ? (
            <Card style={[styles.marginSlip, isWide ? styles.marginSlipWide : undefined]}>
              <Text style={[styles.marginTitle, { color: theme.colors.accentRamp[700] }]}>
                Lía mira esto
              </Text>
              <View
                style={styles.marginList}
                accessibilityRole="list"
                accessibilityLabel="Lía mira esto"
              >
                {marginNotes.map((note) => {
                  const isMissing = hasStartedWriting && !note.isPresent;
                  return (
                    <View
                      key={note.requirement}
                      style={styles.marginRow}
                      accessibilityRole="text"
                      accessibilityLabel={`${note.label}. ${note.requirement}${
                        note.isPresent ? '. Ya está.' : isMissing ? '. Todavía no.' : ''
                      }`}
                    >
                      <View
                        style={[
                          styles.marginMark,
                          {
                            backgroundColor: note.isPresent
                              ? theme.colors.accent
                              : isMissing
                                ? theme.colors.accentRamp[100]
                                : theme.colors.surface,
                            borderColor: note.isPresent || isMissing
                              ? theme.colors.accent
                              : theme.colors.neutral[400],
                          },
                        ]}
                      />
                      <Text
                        style={[
                          styles.marginLabel,
                          {
                            color: isMissing ? theme.colors.accentRamp[700] : theme.colors.text,
                            fontWeight: note.isPresent || isMissing ? '600' : '400',
                          },
                        ]}
                      >
                        {note.label}
                      </Text>
                    </View>
                  );
                })}
              </View>
            </Card>
          ) : null}
        </View>

        <PromptSignalsPanel prompt={prompt} />

        {submit.isError ? (
          <Text
            style={[styles.error, { color: theme.colors.accentRamp[700] }]}
            accessibilityRole="alert"
          >
            {messageFor(submit.error)}
          </Text>
        ) : null}

        {outOfAttempts ? (
          <Text style={[styles.error, { color: theme.colors.neutral[600] }]}>
            Ya usaste todos los intentos de esta actividad.
          </Text>
        ) : null}

        {outOfQuota && !outOfAttempts ? (
          <SubCard
            title="Se te acabaron las lecturas de este mes."
            style={[styles.quotaGate, { backgroundColor: theme.colors.surface }]}
          >
            <Text style={[styles.gateText, { color: theme.colors.neutral[600] }]}>
              El cupo se renueva el día 1. Lo que escribas ahora se guarda como borrador y te
              espera.
            </Text>
            <OutlineLink href="/plans" label="Ver planes" />
          </SubCard>
        ) : null}

        <View style={styles.foot}>
          <Text style={[styles.metaText, { color: theme.colors.neutral[600] }]}>
            {quotaLeft !== null
              ? `${quotaLeft} ${quotaLeft === 1 ? 'lectura' : 'lecturas'} este mes. `
              : ''}
            {hasStartedWriting && missingNote
              ? `Falta: ${missingNote.label.toLocaleLowerCase()}. `
              : ''}
            La lectura tarda unos segundos. Puedes salir.
          </Text>
          <PrimaryButton
            label="Entregar la hoja"
            onPress={send}
            disabled={!ready}
            busy={submit.isPending}
          />
        </View>

        <AttemptHistory activityId={id} />
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
  },
  content: {
    padding: 20.4,
    // The same frame as the result screen this one leads to.
    maxWidth: 1080,
    width: '100%',
    alignSelf: 'center',
    paddingBottom: 48,
  },
  back: {
    fontSize: 14,
    fontWeight: '600',
    alignSelf: 'flex-start',
  },
  kickerRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 8,
  },
  signalSquare: {
    width: 8,
    height: 8,
  },
  kicker: {
    fontSize: 13,
    fontWeight: '600',
  },
  headingRow: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    justifyContent: 'space-between',
    gap: 16,
    marginBottom: 12,
  },
  headingCopy: {
    flex: 1,
    minWidth: 0,
  },
  title: {
    fontSize: 32,
    fontWeight: '700',
    lineHeight: 36,
    letterSpacing: -0.8,
    marginBottom: 6,
  },
  lede: {
    fontSize: 17,
    lineHeight: 24,
  },
  statement: {
    fontSize: 14,
    lineHeight: 21,
    marginBottom: 18,
    maxWidth: 560,
  },
  folio: {
    gap: 14,
    marginBottom: 16,
  },
  // Two real columns: the checklist used to be pulled back over the sheet
  // with a negative margin and covered its right edge.
  folioWide: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 16,
  },
  paper: {
    gap: 0,
    paddingHorizontal: 22,
    paddingTop: 16,
    paddingBottom: 18,
    minHeight: 280,
  },
  paperWide: {
    flex: 1,
    minWidth: 0,
  },
  paperHint: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    gap: 12,
    marginBottom: 10,
  },
  hintText: {
    fontSize: 12,
  },
  editor: {
    fontSize: 16,
    lineHeight: 24,
    minHeight: 200,
    padding: 0,
    borderWidth: 0,
  },
  marginSlip: {
    paddingHorizontal: 16,
    paddingVertical: 14,
    gap: 8,
  },
  marginSlipWide: {
    width: 260,
  },
  marginList: {
    gap: 8,
  },
  marginTitle: {
    fontSize: 12,
    fontWeight: '700',
    marginBottom: 2,
  },
  marginRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 10,
  },
  marginMark: {
    width: 12,
    height: 12,
    borderWidth: 2,
  },
  marginLabel: {
    flexShrink: 1,
    fontSize: 14,
  },
  foot: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 16,
    marginTop: 4,
    flexWrap: 'wrap',
  },
  metaText: {
    fontSize: 13,
    lineHeight: 19,
    flex: 1,
    minWidth: 200,
  },
  error: {
    fontSize: 14,
    marginBottom: 8,
  },
  quotaGate: {
    marginBottom: 12,
  },
  gateText: {
    fontSize: 13,
    lineHeight: 19,
  },
});
