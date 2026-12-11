# Payments: Tamara, local payments, and the Raed channel

All providers sit behind one interface so a sub-platform can switch provider without UI changes.

```ts
// Shared contract for every payment provider (FastAPI mirrors this as a Pydantic model).
export interface PaymentProvider {
  id: 'tamara' | 'local' | string; // 'local' = approved Saudi digital payments
  isEligible(amount: number, currency: 'SAR' | string): Promise<boolean>;
  createCheckout(order: CheckoutOrder): Promise<{ checkoutUrl: string; providerOrderId: string }>;
  handleWebhook(payload: unknown, signature: string): Promise<PaymentEvent>;
}
```

## Tamara (Saudi BNPL)

- Use for one-off service purchases and, where Tamara's product terms allow, subscription
  payments. Check eligibility (amount limits, currency) before showing the option or the
  on-site widget.
- Typical server flow (verify every endpoint and field against Tamara's current merchant docs
  before coding; they change):
  1. Backend creates a checkout session with the order, consumer and item details.
  2. Redirect the buyer to the returned checkout URL.
  3. Receive Tamara's notification/webhook, verify it, then authorise the order.
  4. Capture on fulfilment (or immediately for digital services); handle refunds/cancellations.
- Sandbox and production use different base URLs and tokens. Read them from env vars, e.g.
  `TAMARA_API_URL`, `TAMARA_API_TOKEN`, `TAMARA_NOTIFICATION_TOKEN`. Never commit them.
- UI: show the Tamara badge and split-payment text in the active locale (ar/en). Spanish
  surfaces generally fall outside Tamara's markets: hide the option there unless confirmed.

## "رائد" (Raed) — sales channel, not a gateway

Confirmed by the owner on 2026-12-11: Raed is the Saudi freelance and digital-services platform.
Nebras uses it as a **registration and service-ordering channel**.

- Model it as an order source (`order.channel = 'raed'`), not as a `PaymentProvider`.
- Orders from Raed (or any channel) are paid with the same payment buttons, which route to the
  approved gateways: Tamara and local digital payments.
- Keep channel attribution so revenue per channel (website, Instagram, WhatsApp, Raed) can be
  reported.
- If Raed's own terms require payment to stay inside Raed for orders placed there, follow those
  terms and record the order as externally paid. Check this with the owner before launch.

## Subscriptions

Monthly plans are the default commercial model. Store plan, price, currency and provider per
subscription; never hard-code prices in UI components.
