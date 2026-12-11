# Payments: Tamara and "Raed"

All providers sit behind one interface so a sub-platform can switch provider without UI changes.

```ts
// Shared contract for every payment provider (FastAPI mirrors this as a Pydantic model).
export interface PaymentProvider {
  id: 'tamara' | 'raed' | string;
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

## "رائد" (Raed) — UNCONFIRMED

The owner listed "رائد" as a payment option, but which provider or product this is has not been
confirmed. Until it is:

- Implement only a stub `RaedProvider` that returns `isEligible() === false` and throws
  `NotImplemented` from the other methods.
- Mention the stub in every PR or reply that touches checkout so the owner can confirm the
  provider.
- Do not guess API endpoints or copy another provider's API into this adapter.

## Subscriptions

Monthly plans are the default commercial model. Store plan, price, currency and provider per
subscription; never hard-code prices in UI components.
