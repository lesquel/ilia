import { useState } from 'react';
import { ActivityIndicator, StyleSheet, Text, TextInput, View } from 'react-native';

import { ApiError } from '@/core/errors/api-error';
import { useTheme } from '@/core/theme';
import { ErrorState } from '@/core/ui/state-view';
import { useUpdatePlan } from '@/features/admin/application/use-admin';
import { Card, OutlineButton, PrimaryButton } from '@/features/admin/presentation/ui';
import { usePlans } from '@/features/billing/application/use-billing';

function centsToInput(value: number | null): string {
  return value === null ? '' : String(value / 100);
}

function inputToCents(raw: string): number | null {
  const trimmed = raw.trim();
  if (!trimmed) return null;
  const parsed = Number(trimmed.replace(',', '.'));
  if (!Number.isFinite(parsed) || parsed < 0) return null;
  return Math.round(parsed * 100);
}

export function PlansPanel() {
  const theme = useTheme();
  const { plans, isLoading, error, refetch } = usePlans();
  const update = useUpdatePlan();
  const [notice, setNotice] = useState<string | null>(null);

  const managed = plans.filter((plan) => plan.code === 'free' || plan.code === 'pro');

  return (
    <Card
      title="Planes"
      hint="Ajusta precio y cupo mensual de evaluaciones con IA sin volver a desplegar."
    >
      {isLoading ? <ActivityIndicator color={theme.colors.accent} /> : null}
      {error ? <ErrorState error={error} onRetry={() => void refetch()} /> : null}

      {managed.map((plan) => (
        <PlanEditor
          key={plan.code}
          code={plan.code}
          name={plan.name}
          priceCents={plan.priceCents}
          monthlyEvaluations={plan.monthlyEvaluations}
          busy={update.isPending}
          onSave={(patch) => {
            setNotice(null);
            update.mutate(
              { code: plan.code, ...patch },
              {
                onSuccess: () => {
                  setNotice(`Guardamos los cambios del plan ${plan.name}.`);
                  void refetch();
                },
                onError: (err) => {
                  setNotice(
                    err instanceof ApiError
                      ? err.message
                      : 'No pudimos guardar el plan. Inténtalo otra vez.',
                  );
                },
              },
            );
          }}
        />
      ))}

      {notice ? (
        <Text accessibilityLiveRegion="polite" style={[styles.notice, { color: theme.colors.neutral[700] }]}>
          {notice}
        </Text>
      ) : null}
    </Card>
  );
}

function PlanEditor({
  code,
  name,
  priceCents,
  monthlyEvaluations,
  busy,
  onSave,
}: {
  code: string;
  name: string;
  priceCents: number | null;
  monthlyEvaluations: number | null;
  busy: boolean;
  onSave: (patch: { priceCents?: number | null; monthlyEvaluations?: number | null }) => void;
}) {
  const theme = useTheme();
  const [price, setPrice] = useState(centsToInput(priceCents));
  const [quota, setQuota] = useState(
    monthlyEvaluations === null ? '' : String(monthlyEvaluations),
  );

  return (
    <View style={[styles.editor, { borderColor: theme.colors.divider }]}>
      <Text style={[styles.planName, { color: theme.colors.text }]}>
        {name} · <Text style={{ color: theme.colors.neutral[600] }}>{code}</Text>
      </Text>

      <Text style={[styles.label, { color: theme.colors.neutral[700] }]}>Precio mensual (USD)</Text>
      <TextInput
        value={price}
        onChangeText={setPrice}
        keyboardType="decimal-pad"
        placeholder="Sin precio"
        accessibilityLabel={`Precio del plan ${name}`}
        style={[
          styles.input,
          {
            borderColor: theme.colors.divider,
            color: theme.colors.text,
            backgroundColor: theme.colors.surface,
          },
        ]}
      />

      <Text style={[styles.label, { color: theme.colors.neutral[700] }]}>
        Evaluaciones con IA al mes (vacío = ilimitado)
      </Text>
      <TextInput
        value={quota}
        onChangeText={setQuota}
        keyboardType="number-pad"
        placeholder="Ilimitado"
        accessibilityLabel={`Cupo mensual del plan ${name}`}
        style={[
          styles.input,
          {
            borderColor: theme.colors.divider,
            color: theme.colors.text,
            backgroundColor: theme.colors.surface,
          },
        ]}
      />

      <View style={styles.actions}>
        <OutlineButton
          label="Restaurar"
          disabled={busy}
          onPress={() => {
            setPrice(centsToInput(priceCents));
            setQuota(monthlyEvaluations === null ? '' : String(monthlyEvaluations));
          }}
        />
        <PrimaryButton
          label={busy ? 'Guardando…' : 'Guardar'}
          disabled={busy}
          onPress={() => {
            const parsedQuota = quota.trim() === '' ? null : Number(quota);
            if (parsedQuota !== null && (!Number.isInteger(parsedQuota) || parsedQuota < 0)) {
              return;
            }
            onSave({
              priceCents: inputToCents(price),
              monthlyEvaluations: parsedQuota,
            });
          }}
        />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  editor: {
    borderWidth: 1,
    borderRadius: 10,
    padding: 14,
    gap: 8,
    marginTop: 12,
  },
  planName: { fontSize: 16, fontWeight: '700' },
  label: { fontSize: 13, fontWeight: '600' },
  input: {
    borderWidth: 1,
    borderRadius: 8,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 15,
  },
  actions: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginTop: 4 },
  notice: { fontSize: 13, lineHeight: 19, marginTop: 10 },
});