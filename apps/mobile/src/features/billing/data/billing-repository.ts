import { HttpClient, httpClient } from '@/core/api/http-client';
import type { Level } from '@/features/catalog/domain/entities';
import type { Entitlements, Plan } from '@/features/billing/domain/entities';

interface PlanDto {
  id: string;
  code: string;
  name: string;
  description: string;
  monthly_evaluations: number | null;
  allowed_levels: string[];
  can_issue_certificates: boolean;
  can_post_in_forum: boolean;
  price_cents: number | null;
  is_default: boolean;
}

function toPlan(dto: PlanDto): Plan {
  return {
    id: dto.id,
    code: dto.code,
    name: dto.name,
    description: dto.description,
    monthlyEvaluations: dto.monthly_evaluations,
    allowedLevels: dto.allowed_levels as Level[],
    canIssueCertificates: dto.can_issue_certificates,
    canPostInForum: dto.can_post_in_forum,
    priceCents: dto.price_cents,
    isDefault: dto.is_default,
  };
}

interface InvoiceDto {
  id: string;
  plan_code: string;
  amount_cents: number;
  currency: string;
  status: string;
  provider: string;
  receipt_number: string;
  checkout_session_id: string | null;
  created_at: string | null;
  paid_at: string | null;
  simulated: boolean;
}

export interface Invoice {
  id: string;
  planCode: string;
  amountCents: number;
  currency: string;
  status: string;
  provider: string;
  receiptNumber: string;
  checkoutSessionId: string | null;
  createdAt: string | null;
  paidAt: string | null;
  simulated: boolean;
}

function toInvoice(dto: InvoiceDto): Invoice {
  return {
    id: dto.id,
    planCode: dto.plan_code,
    amountCents: dto.amount_cents,
    currency: dto.currency,
    status: dto.status,
    provider: dto.provider,
    receiptNumber: dto.receipt_number,
    checkoutSessionId: dto.checkout_session_id,
    createdAt: dto.created_at,
    paidAt: dto.paid_at,
    simulated: dto.simulated,
  };
}

export interface CheckoutSession {
  id: string;
  planCode: string;
  amountCents: number;
  currency: string;
  status: string;
  provider: string;
  clientSecret: string;
  simulated: boolean;
}

interface CheckoutSessionDto {
  id: string;
  plan_code: string;
  amount_cents: number;
  currency: string;
  status: string;
  provider: string;
  client_secret: string;
  simulated: boolean;
}

function toCheckoutSession(dto: CheckoutSessionDto): CheckoutSession {
  return {
    id: dto.id,
    planCode: dto.plan_code,
    amountCents: dto.amount_cents,
    currency: dto.currency,
    status: dto.status,
    provider: dto.provider,
    clientSecret: dto.client_secret,
    simulated: dto.simulated,
  };
}

export interface BillingRepository {
  plans(): Promise<Plan[]>;
  me(): Promise<Entitlements>;
  startCheckout(planCode: string): Promise<CheckoutSession>;
  confirmCheckout(sessionId: string): Promise<{ entitlements: Entitlements; invoice: Invoice }>;
  listInvoices(): Promise<Invoice[]>;
}

export class HttpBillingRepository implements BillingRepository {
  constructor(private readonly http: HttpClient = httpClient) {}

  async plans(): Promise<Plan[]> {
    const rows = await this.http.get<PlanDto[]>('/billing/plans');
    return rows.map(toPlan);
  }

  async me(): Promise<Entitlements> {
    const dto = await this.http.get<{
      plan: PlanDto;
      evaluations_used: number;
      evaluations_remaining: number | null;
      can_issue_certificates: boolean;
      can_post_in_forum: boolean;
      allowed_levels: string[];
    }>('/billing/me');

    return {
      plan: toPlan(dto.plan),
      evaluationsUsed: dto.evaluations_used,
      evaluationsRemaining: dto.evaluations_remaining,
      canIssueCertificates: dto.can_issue_certificates,
      canPostInForum: dto.can_post_in_forum,
      allowedLevels: dto.allowed_levels as Level[],
    };
  }

  async startCheckout(planCode: string): Promise<CheckoutSession> {
    const dto = await this.http.post<CheckoutSessionDto>('/billing/checkout', { plan_code: planCode });
    return toCheckoutSession(dto);
  }

  async confirmCheckout(
    sessionId: string,
  ): Promise<{ entitlements: Entitlements; invoice: Invoice }> {
    const dto = await this.http.post<{
      entitlements: {
        plan: PlanDto;
        evaluations_used: number;
        evaluations_remaining: number | null;
        can_issue_certificates: boolean;
        can_post_in_forum: boolean;
        allowed_levels: string[];
      };
      invoice: InvoiceDto;
      simulated: boolean;
    }>(`/billing/checkout/${sessionId}/confirm`, {});

    return {
      entitlements: {
        plan: toPlan(dto.entitlements.plan),
        evaluationsUsed: dto.entitlements.evaluations_used,
        evaluationsRemaining: dto.entitlements.evaluations_remaining,
        canIssueCertificates: dto.entitlements.can_issue_certificates,
        canPostInForum: dto.entitlements.can_post_in_forum,
        allowedLevels: dto.entitlements.allowed_levels as Level[],
      },
      invoice: toInvoice(dto.invoice),
    };
  }

  async listInvoices(): Promise<Invoice[]> {
    const rows = await this.http.get<InvoiceDto[]>('/billing/invoices');
    return rows.map(toInvoice);
  }
}

export const billingRepository = new HttpBillingRepository();