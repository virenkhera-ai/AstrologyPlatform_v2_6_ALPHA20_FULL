# Subscription Validity and Credit Access Policy v2.3.1

Subscription validity and credit balance are independent entitlements.

| State | View saved chat history | Send new chat messages |
|---|---|---|
| Active plan + credits > 0 | Allowed | Allowed (subject to per-message tariff) |
| Active plan + credits = 0 | Allowed | Blocked; return `CREDITS_EXHAUSTED` and show plan purchase UI |
| Expired/missing plan, any credit balance | Blocked | Blocked; return `PLAN_EXPIRED_OR_MISSING` |

When credits reach zero, preserve all conversations and messages. Do not mark the subscription expired. When plan validity expires, history access is locked even if credits remain; expiry processing clears unused credits and records the ledger entry.

The Android chat screen checks entitlement before sending. If no credits remain, it opens a purchase prompt and routes to the Plans screen. The plan catalogue currently supplies the available plans; a dedicated timed/targeted promotional-offer management module and native Razorpay checkout remain separate pending integrations.

Plan replacement remains immediate only after server-side payment verification. Failed/unverified payments do not alter the current plan or wallet.
