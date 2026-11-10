# Astrology + Numerology Platform v2.3.1

This corrective release implements the clarified rule that plan validity and credit balance are independent. Chat history remains viewable while the plan is active, even when credits are zero. New messages are blocked at zero credits and the Android app prompts the user to view plans. Expired plans lock history regardless of remaining credits.

Backend tests: `PYTHONPATH=. pytest -q` (79 passed in the packaged validation run). Android Gradle/device build remains unverified. Active promotional offer administration and native Razorpay checkout remain pending.
