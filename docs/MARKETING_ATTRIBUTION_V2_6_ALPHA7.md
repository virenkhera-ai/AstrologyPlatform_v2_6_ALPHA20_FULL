# Marketing Attribution — v2.6 Alpha 7

## Event contract
Each event carries an opaque event ID and pseudonymous anonymous ID, event name, timestamp, app/web platform, optional UTM/campaign/ad/click identifiers, and an optional user account ID. Free-form user profile or consultation payloads are intentionally excluded.

Supported client events: `APP_INSTALL`, `FIRST_OPEN`, `COMPLETE_REGISTRATION`, `LOGIN`, `VIEW_CONSULTANT`, `START_CONSULTATION`, `FIRST_MESSAGE`, `VIEW_PLANS`, `INITIATE_CHECKOUT`.

Revenue events (`PURCHASE`, `SUBSCRIBE`, `RENEWAL`, `REFUND`) are server-only and rejected by the client endpoint. The future payment integration must emit them only after backend verification of gateway payment status and must reuse a stable event ID derived from the verified transaction to guarantee idempotency.

## Attribution
Attribution touchpoints are recorded when at least one source, medium, campaign, campaign ID, ad ID or click ID is present. The journey endpoint returns chronological first touch, last touch and intervening assisted touches. This is a touchpoint-history foundation, not yet a full conversion-credit allocation model.

## Privacy
Never send birth date/time/place, chart/Kundli calculations, numerology profile, chat messages, image/voice content, or other sensitive consultation information to advertising systems. Only allow-listed campaign identifiers and low-risk technical diagnostics may be accepted.

## Platform support status
Meta, Google, TikTok and ChatGPT are represented as configurable destinations for future adapters. No outbound provider API calls are implemented in Alpha 7. ChatGPT attribution is limited to campaign/UTM measurement until an officially supported conversion integration is available and verified.
