# Myna Bolo Digital Platform — Product & Programme Insight Note

**Scope:** Cleaned synthetic dataset covering **120 unique users** (Aug–Oct 2026 signups), **1,379 platform events**, and **450 chatbot interactions** (Aug 2026 – Jan 2027).

---

## Key Findings

1. **Acquisition Slowdown and a Sharp Month+3 Retention Cliff**
   Monthly user signups declined **31.9%** from August (47) to October 2026 (32), with nearly half of users concentrated in Maharashtra (**46.7%**, 56/120). While Month+1 and Month+2 cohort retention is strong (**89.4%–96.9%**), engagement drops steeply in **Month+3** across every cohort (**36.2%** for Aug, **51.2%** for Sep, and **40.6%** for Oct). Combined with no post-October signups, Monthly Active Users (MAU) fell **49.0%** from an October peak of **102** to **52** in December (and **13** in January). Early activation is also delayed: **32.5%** of users (39/120) recorded zero events in their signup calendar month (mean **9.1 days** to first event).

2. **High Chatbot Adoption Masked by a 25.6% Unresolved Rate—Worst in Menstrual Health & WhatsApp**
   Chatbot adoption is near-universal (**99.2%**, 119/120 in `chatbot_interactions`), led by **Menstrual health** (85 chats, 18.9%), **General health** (82, 18.2%), and **Nearby services** (77, 17.1%). Yet **25.6%** of all interactions (115/450) were not resolved directly by the bot (**13.3% Escalated**, **12.2% Unanswered**). **Menstrual health**—the highest-demand topic—has the lowest Answered rate (**68.2%**, with **17.6% Escalated** and **14.1% Unanswered**), **Reproductive health** has the highest Unanswered rate (**14.7%**) and longest threads (**4.96** avg messages), and **WhatsApp** underperforms Web and Android (**69.9%** Answered vs. **75.6%** Web and **77.1%** Android).

3. **Web Drives Deepest Engagement, While Event Telemetry Misses 24% of Chatbot Starters**
   **Web** leads both reach (**35.8%** of users, 43/120) and depth (**12.74 events/user** vs. 10.90 on Android and 10.66 on WhatsApp), while **Haryana** records the highest per-user activity (**12.64 events/user**) despite having only 11 users. Critically, **29 users** logged conversations in `chatbot_interactions` without triggering a `chatbot_start` event in `events` (**75.0%** event-based vs. **99.2%** table-based adoption), indicating inconsistent instrumentation across entry points.

---

## Practical Recommendations

1. **Upgrade Menstrual & Reproductive Health Intents and WhatsApp Guided Flows (Product + Programme)**
   Review the **115 Escalated/Unanswered interactions**—prioritizing Menstrual Health (27 unresolved) and WhatsApp (40 unresolved)—to expand vernacular FAQ coverage, add structured WhatsApp button menus for high-friction subtopics, and track escalation SLAs so critical queries reach health counsellors faster.

2. **Accelerate Day-0 Activation and Launch Month-2 Re-engagement Nudges (Growth + Engineering)**
   Trigger an automated welcome prompt within 24 hours of registration to close the **9.1-day** first-event lag, and introduce targeted Month-2 check-ins (e.g., preventive health reminders or local service updates) ahead of the Month-3 drop-off. Simultaneously, standardize `chatbot_start` event logging across all platforms before using funnel metrics for product decisions.

---

## Key Dataset Limitation & Data Requested

**Limitation:** The dataset provides topic and status labels (`Answered`, `Escalated`, `Unanswered`) without **query text, NLU confidence, escalation resolution outcomes, or offline service-referral completions**, and `session_id` values are pooled across multiple users (365/426 shared), preventing true session-duration or drop-off-screen analysis.

**Additional data requested before major product/programme decisions:** (1) anonymized user utterances/intent-fallback logs for Unanswered and Escalated chats, (2) globally unique per-user session IDs with screen-level timestamps, (3) downstream service/clinic referral confirmation data after `service_info_view`, and (4) outreach/notification campaign logs to separate organic retention decay from paused engagement campaigns.
