import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  billingRepository,
  type BillingRepository,
  type CheckoutSession,
} from '@/features/billing/data/billing-repository';

export const billingKeys = {
  plans: ['billing', 'plans'] as const,
  me: ['billing', 'me'] as const,
  invoices: ['billing', 'invoices'] as const,
};

/** Public: shown to someone deciding whether to sign up. */
export function usePlans(repository: BillingRepository = billingRepository) {
  const query = useQuery({
    queryKey: billingKeys.plans,
    queryFn: () => repository.plans(),
    retry: false,
  });

  return {
    plans: query.data ?? [],
    isLoading: query.isLoading,
    error: query.error,
    refetch: query.refetch,
  };
}

/**
 * My plan and what is left of my quota.
 *
 * Resolves to null rather than erroring when billing is not configured or the
 * teacher is not signed in — the gates treat "unknown" as "allowed", so a
 * misconfiguration is generous rather than blocking.
 */
export function useEntitlements(
  { enabled = true }: { enabled?: boolean } = {},
  repository: BillingRepository = billingRepository,
) {
  const query = useQuery({
    queryKey: billingKeys.me,
    queryFn: async () => {
      try {
        return await repository.me();
      } catch {
        return null;
      }
    },
    enabled,
    retry: false,
  });

  return { entitlements: query.data ?? null, isLoading: query.isLoading };
}

/** Receipts from simulated (or future real) checkout. */
export function useInvoices(
  { enabled = true }: { enabled?: boolean } = {},
  repository: BillingRepository = billingRepository,
) {
  const query = useQuery({
    queryKey: billingKeys.invoices,
    queryFn: () => repository.listInvoices(),
    enabled,
    retry: false,
  });

  return {
    invoices: query.data ?? [],
    isLoading: query.isLoading,
    refetch: query.refetch,
  };
}

/** Simulated upgrade flow (Stripe stand-in). */
export function useSimulatedCheckout(repository: BillingRepository = billingRepository) {
  const queryClient = useQueryClient();

  const start = useMutation({
    mutationFn: (planCode: string) => repository.startCheckout(planCode),
  });

  const confirm = useMutation({
    mutationFn: (sessionId: string) => repository.confirmCheckout(sessionId),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: billingKeys.me });
      await queryClient.invalidateQueries({ queryKey: billingKeys.invoices });
    },
  });

  return {
    startCheckout: start.mutateAsync,
    confirmCheckout: confirm.mutateAsync,
    isBusy: start.isPending || confirm.isPending,
    checkoutError: start.error ?? confirm.error,
    lastSession: start.data as CheckoutSession | undefined,
    lastConfirm: confirm.data,
  };
}
