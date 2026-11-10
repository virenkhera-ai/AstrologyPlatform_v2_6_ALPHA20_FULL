# Admin Management APIs — v2.6 Alpha 3

## Scope
Initial authenticated backend management APIs for Customers, Plans and Offers. These APIs are designed for the upcoming responsive Admin Panel.

## Authorization matrix

| Permission | Purpose |
|---|---|
| `customers.read` | Customer list and detail, wallet, subscriptions, ledger and payment metadata |
| `customers.support` | Activate/deactivate customer |
| `plans.read` | View all plans |
| `plans.manage` | Create/update plan pricing, credits, validity and active state |
| `offers.read` | View all offers |
| `offers.manage` | Create/update offer discount, bonus, dates, eligibility and active state |

## Customer privacy
Customer detail intentionally returns no birth profile, kundli inputs, chat messages or AI consultation content. It exposes only account identity, wallet totals, subscription metadata, credit ledger and payment metadata needed for customer support and finance operations.

## Pricing controls
Plan amounts are stored in paise (INR). Offer validation prevents simultaneous percentage and fixed discounts, requires an end time after start time, and requires at least one benefit. An offer may apply to a single plan or all plans when `plan_id` is null.

## Audit
Customer status changes and plan/offer creation or updates create `admin_audit_logs` entries with actor, role, action, resource, outcome, IP address and limited metadata. Do not put customer birth data or chat content in audit details.

## Remaining work
Visual Admin Panel, admin role editor, consultant management migration, complete payment/refund screens and permissions, dashboard bearer-session migration, MFA/password reset, rate limiting, PostgreSQL integration tests, and security review remain open.
