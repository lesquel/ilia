import { Check, X } from 'lucide-react-native';
import { useState } from 'react';
import { ScrollView, StyleSheet, Text, View } from 'react-native';

import { ApiError } from '@/core/errors/api-error';
import { useTheme } from '@/core/theme';
import { Icon } from '@/core/ui/icon';
import { ProgressBar } from '@/core/ui/progress-bar';
import { Card, FieldLabel, PrimaryButton, ScreenHeader, Tag, useIsWide } from '@/core/ui/surface';
import { useSession } from '@/features/auth';
import {
  useEntitlements,
  useInvoices,
  usePlans,
  useSimulatedCheckout,
} from '@/features/billing/application/use-billing';
import type { Invoice } from '@/features/billing/data/billing-repository';
import {
  formatPrice,
  formatQuota,
  levelsLabel,
  priceLine,
  type Entitlements,
  type Plan,
} from '@/features/billing/domain/entities';
import { PlansScreenSkeleton } from '@/features/billing/presentation/plans-screen-skeleton';
import { CERTIFICATE_PLAN_FEATURE } from '@/features/certificates/domain/copy';

const PRO_PLAN_CODE = 'pro';

export function PlansScreen() {
  const theme = useTheme();
  const isWide = useIsWide();
  const { isAuthenticated } = useSession();
  const { plans, isLoading } = usePlans();
  const { entitlements, isLoading: entitlementsLoading } = useEntitlements({
    enabled: isAuthenticated,
  });
  const { invoices } = useInvoices({ enabled: isAuthenticated });
  const checkout = useSimulatedCheckout();
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  if (isLoading || (isAuthenticated && entitlementsLoading)) {
    return <PlansScreenSkeleton />;
  }

  const proPlan = plans.find((plan) => plan.code === PRO_PLAN_CODE);
  const onPro = entitlements?.plan.code === PRO_PLAN_CODE;
  const canUpgrade =
    isAuthenticated && proPlan !== undefined && !onPro && (proPlan.priceCents ?? 0) > 0;

  async function handleSimulatedUpgrade() {
    if (!proPlan) return;
    setSuccessMessage(null);
    setErrorMessage(null);
    try {
      const session = await checkout.startCheckout(proPlan.code);
      const result = await checkout.confirmCheckout(session.id);
      setSuccessMessage(
        `Plan Completo activado. Recibo ${result.invoice.receiptNumber} (pago simulado: no se cobró nada real).`,
      );
    } catch (error) {
      setErrorMessage(
        error instanceof ApiError
          ? error.message
          : 'No pudimos completar el checkout simulado. Inténtalo otra vez.',
      );
    }
  }

  return (
    <ScrollView
      style={{ backgroundColor: theme.colors.bg }}
      contentContainerStyle={styles.content}
    >
      <ScreenHeader title="Planes" />

      {entitlements ? <CurrentPlan entitlements={entitlements} /> : null}

      {successMessage ? (
        <Text
          accessibilityLiveRegion="polite"
          style={[styles.success, { color: theme.colors.accentRamp[800] }]}
        >
          {successMessage}
        </Text>
      ) : null}

      {errorMessage ? (
        <Text accessibilityRole="alert" style={[styles.error, { color: theme.colors.accentRamp[700] }]}>
          {errorMessage}
        </Text>
      ) : null}

      <View style={isWide ? styles.plansWide : styles.plans}>
        {plans.map((plan) => (
          <PlanCard
            key={plan.id}
            plan={plan}
            isCurrent={entitlements?.plan.code === plan.code}
          />
        ))}
      </View>

      {canUpgrade ? (
        <PrimaryButton
          label="Pasar a Completo (simulado)"
          accessibilityLabel="Pasar a Completo con pago simulado"
          busy={checkout.isBusy}
          onPress={() => {
            void handleSimulatedUpgrade();
          }}
        />
      ) : null}

      {isAuthenticated && invoices.length > 0 ? <InvoicesCard invoices={invoices} /> : null}

      <Text style={[styles.note, { color: theme.colors.neutral[600] }]}>
        El checkout es simulado: sirve para probar la subida de plan sin Stripe. Cuando conectemos
        pagos reales, este flujo se reemplaza sin cambiar tu cuenta.
      </Text>
    </ScrollView>
  );
}

function InvoicesCard({ invoices }: { invoices: Invoice[] }) {
  const theme = useTheme();

  return (
    <Card>
      <Text style={[styles.currentTitle, { color: theme.colors.text }]}>Recibos</Text>
      <View style={styles.invoiceList}>
        {invoices.map((invoice) => (
          <View key={invoice.id} style={styles.invoiceRow}>
            <View style={styles.invoiceCopy}>
              <Text style={[styles.invoiceTitle, { color: theme.colors.text }]}>
                {invoice.receiptNumber}
              </Text>
              <Text style={[styles.meta, { color: theme.colors.neutral[700] }]}>
                Plan {invoice.planCode} · {invoice.status}
                {invoice.simulated ? ' · simulado' : ''}
              </Text>
            </View>
            <Text style={[styles.invoiceAmount, { color: theme.colors.accentRamp[800] }]}>
              {formatPrice(invoice.amountCents)}
            </Text>
          </View>
        ))}
      </View>
    </Card>
  );
}

function CurrentPlan({ entitlements }: { entitlements: Entitlements }) {
  const theme = useTheme();
  const { plan } = entitlements;

  return (
    <Card>
      <View style={styles.currentHead}>
        <Text style={[styles.currentTitle, { color: theme.colors.text }]}>
          Tu plan: {plan.name}
        </Text>
        <Tag label="Plan actual" tone="accent" filled />
      </View>

      {entitlements.evaluationsRemaining === null ? (
        <Text style={[styles.meta, { color: theme.colors.neutral[800] }]}>
          Evaluaciones sin límite.
        </Text>
      ) : (
        <View style={styles.quota}>
          <FieldLabel>Cupo usado este mes</FieldLabel>
          <ProgressBar
            percentage={
              plan.monthlyEvaluations
                ? (entitlements.evaluationsUsed * 100) / plan.monthlyEvaluations
                : 0
            }
            label={`${entitlements.evaluationsRemaining} de ${plan.monthlyEvaluations} evaluaciones disponibles este mes`}
          />
          <Text style={[styles.meta, { color: theme.colors.neutral[800] }]}>
            El cupo se renueva el día 1 de cada mes.
          </Text>
        </View>
      )}
    </Card>
  );
}

function PlanCard({ plan, isCurrent }: { plan: Plan; isCurrent: boolean }) {
  const theme = useTheme();
  const price = priceLine(plan);

  return (
    <Card style={[styles.card, isCurrent ? { borderColor: theme.colors.accent } : undefined]}>
      <View style={styles.planHead}>
        <View style={styles.planName}>
          <Text style={[styles.name, { color: theme.colors.text }]}>{plan.name}</Text>
          {isCurrent ? <Tag label="Tu plan" tone="accent" filled /> : null}
        </View>
        {price ? (
          <Text style={[styles.price, { color: theme.colors.accentRamp[700] }]}>{price}</Text>
        ) : null}
        <Text style={[styles.description, { color: theme.colors.neutral[800] }]}>
          {plan.description}
        </Text>
      </View>

      <View style={[styles.features, { borderTopColor: theme.colors.divider }]}>
        <Feature text={formatQuota(plan.monthlyEvaluations)} included />
        <Feature text={`Rutas: ${levelsLabel(plan.allowedLevels)}`} included />
        <Feature text={CERTIFICATE_PLAN_FEATURE} included={plan.canIssueCertificates} />
        <Feature text="Participar en el foro" included={plan.canPostInForum} />
        <Feature text="Leer el foro" included />
      </View>
    </Card>
  );
}

function Feature({ text, included }: { text: string; included: boolean }) {
  const theme = useTheme();
  const state = included ? 'Incluido' : 'No incluido';

  return (
    <View style={styles.feature} accessibilityLabel={`${text}: ${state}`}>
      <View style={styles.featureIcon}>
        <Icon
          glyph={included ? Check : X}
          size={16}
          color={included ? theme.colors.accent : theme.colors.neutral[500]}
        />
      </View>
      <Text
        style={[
          styles.featureText,
          { color: included ? theme.colors.text : theme.colors.neutral[600] },
        ]}
      >
        {text}
      </Text>
      <Text
        style={[
          styles.featureState,
          { color: included ? theme.colors.accentRamp[800] : theme.colors.neutral[800] },
        ]}
      >
        {state}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  content: {
    padding: 20.4,
    maxWidth: 1080,
    width: '100%',
    alignSelf: 'center',
    gap: 20.4,
  },
  currentHead: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', gap: 10.2 },
  currentTitle: { fontSize: 18, fontWeight: '700', letterSpacing: -0.2 },
  quota: { gap: 3.4 },
  meta: { fontSize: 13, lineHeight: 19 },
  success: { fontSize: 14, lineHeight: 21, fontWeight: '600' },
  error: { fontSize: 14, lineHeight: 21, fontWeight: '600' },
  plans: { gap: 13.6 },
  plansWide: { flexDirection: 'row', alignItems: 'stretch', gap: 13.6 },
  card: { flex: 1, minWidth: 0 },
  planHead: { gap: 6.8 },
  planName: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', gap: 10.2 },
  name: { fontSize: 22, fontWeight: '700', letterSpacing: -0.4 },
  price: { fontSize: 16, fontWeight: '600' },
  description: { fontSize: 14, lineHeight: 21 },
  features: { gap: 10.2, paddingTop: 13.6, borderTopWidth: 1 },
  feature: { flexDirection: 'row', alignItems: 'flex-start', gap: 10.2 },
  featureIcon: { paddingTop: 2 },
  featureText: { flex: 1, minWidth: 0, fontSize: 14, lineHeight: 20 },
  featureState: { fontSize: 12, fontWeight: '700', lineHeight: 20 },
  note: { fontSize: 12, lineHeight: 18 },
  invoiceList: { gap: 12, marginTop: 8 },
  invoiceRow: { flexDirection: 'row', alignItems: 'flex-start', justifyContent: 'space-between', gap: 12 },
  invoiceCopy: { flex: 1, minWidth: 0, gap: 2 },
  invoiceTitle: { fontSize: 14, fontWeight: '700' },
  invoiceAmount: { fontSize: 14, fontWeight: '600' },
});