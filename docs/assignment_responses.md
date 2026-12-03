# Myna Mahila Foundation — Data Analyst Intern Technical Assignment
**Case Study:** Myna Bolo Digital Platform

---

## Task A — Data Understanding and Database Concepts

### 1. What Each Table Represents
1. **`users` (121 raw rows → 120 unique users):** User dimension table representing registered women/users on the Myna Bolo / mHealth digital platforms. Each row captures registration metadata (`signup_date` spanning `2026-08-01` to `2026-10-28`), demographics (`state`, `age_group`), `acquisition_channel`, and primary `platform` (`Web`, `Android`, `WhatsApp`).
2. **`events` (1,381 raw rows → 1,379 cleaned valid-user events):** Behavioural event log capturing granular user actions (`app_open`, `content_view`, `chatbot_start`, `chatbot_message_sent`, `service_info_view`, `return_visit`, plus 1 anomalous `unknown_event`) with `event_timestamp`, `platform`, and `session_id` spanning `2026-08-01` to `2027-01-17`.
3. **`chatbot_interactions` (451 raw rows → 450 cleaned interactions):** Conversation-level summary table of Myna Bolo chatbot sessions (`interaction_timestamp` spanning `2026-08-10` to `2027-01-20`), capturing the health `topic`, `response_status` (`Answered`, `Escalated`, `Unanswered`), and `message_count`.
4. **`data_dictionary` (metadata sheet):** Schema reference documenting primary keys (`users.user_id`, `events.event_id`, `chatbot_interactions.interaction_id`) and foreign-key relationships (`events.user_id` and `chatbot_interactions.user_id` referencing `users.user_id`).

### 2. Primary Keys and Table Relationships
- **Primary Keys:**
  - `users`: `user_id` (e.g., `U0001`)
  - `events`: `event_id` (e.g., `E00001`)
  - `chatbot_interactions`: `interaction_id` (e.g., `C00001`)
- **Relationships (Star-like 1:N Schema):**
  - `users (1) ──< events (N)` via `events.user_id = users.user_id`
  - `users (1) ──< chatbot_interactions (N)` via `chatbot_interactions.user_id = users.user_id`
  - *Note:* `events` and `chatbot_interactions` do **not** share a direct foreign key (`session_id` or `interaction_id` is absent from `chatbot_interactions` / `events` respectively); they relate indirectly through `user_id` and approximate timestamps.

### 3. Preventing Duplicate Records in a Production Database
1. **Database-Level Constraints:** Enforce `PRIMARY KEY` / `UNIQUE` constraints on `user_id`, `event_id`, and `interaction_id`. For `users`, also enforce a unique constraint on a hashed natural identifier (e.g., hashed phone number / WhatsApp ID) so the same person cannot register multiple `user_id`s.
2. **Idempotent Ingestion (`UPSERT` / `ON CONFLICT DO NOTHING`):** Generate deterministic client/server UUIDs (or composite idempotency keys such as `(user_id, event_name, event_timestamp, session_id)` for events and `(user_id, interaction_timestamp, topic)` for interactions) so network retries during mobile/WhatsApp syncs do not insert duplicate rows.
3. **Stream/ETL Deduplication Window:** In ingestion pipelines (e.g., Kafka/Airflow/dbt), deduplicate incoming batches on the primary key and natural key within a sliding window before merging into warehouse tables.

### 4. Pre-Join Data Checks
Before joining `users`, `events`, and `chatbot_interactions`, I perform at least the following checks (implemented in our Python audit):
1. **Primary-Key Uniqueness Check:** Verify zero duplicate `user_id`s in `users` (and duplicate `event_id`/`interaction_id` in fact tables). Joining onto a duplicated dimension row (`U0015`) causes fan-out and double-counts every event and chat for that user.
2. **Referential Integrity (Orphan Key) Check:** Verify every `events.user_id` and `chatbot_interactions.user_id` exists in `users.user_id` (`LEFT ANTI JOIN` / `NOT IN`). Without this check, an `INNER JOIN` silently drops `E00011` (`U9999`), whereas a `LEFT JOIN` from `events` introduces `NULL` user attributes.
3. *(Bonus Check — Multi-Fact Fan-Out Prevention)*: Never `LEFT JOIN` `events` and `chatbot_interactions` directly to `users` in a single unaggregated query, as that produces a Cartesian product (`events × chats`) per user. Pre-aggregate each fact table in a CTE before joining.
4. *(Bonus Check — Chronological & Key Format Validation)*: Verify `event_timestamp >= signup_date` (0 pre-signup anomalies found), matching `platform` consistency (0 mismatches found), and whitespace/case consistency on join keys.

---

## Task B — Data Cleaning and Quality Checks

All cleaning was performed reproducibly via [clean_and_build_db.py](file:///home/aman/.gemini/antigravity/scratch/myna-mahila-assignment/scripts/clean_and_build_db.py). Raw tables are preserved untouched inside [myna_bolo_cleaned.xlsx](file:///home/aman/.gemini/antigravity/scratch/myna-mahila-assignment/data/cleaned/myna_bolo_cleaned.xlsx) alongside cleaned sheets, [cleaning_log.csv](file:///home/aman/.gemini/antigravity/scratch/myna-mahila-assignment/data/cleaned/cleaning_log.csv), and [quarantined_records.csv](file:///home/aman/.gemini/antigravity/scratch/myna-mahila-assignment/data/cleaned/quarantined_records.csv)—ensuring **no data is silently deleted**.

### Cleaning Summary & Log (10 Distinct Issues Found)

| Table | Issue Identified | Affected Records | Record ID(s) | Action Taken | Rationale |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `users` | Exact duplicate PK row | 1 | `U0015` (row 122) | **Removed** 1 duplicate copy; retained 1 canonical row | Prevents double-counting registered users and fan-out on joins. |
| `users` | Missing `state` (blank) | 1 | `U0008` | **Retained**; standardized to `'Unknown'` + flagged (`missing_state`) | User has 9 valid events & 4 chats; keeps totals intact while isolating missing state. |
| `users` | Missing `acquisition_channel` (blank) | 1 | `U0020` | **Retained**; standardized to `'Unknown'` + flagged (`missing_acquisition_channel`) | User has 19 valid events & 1 chat; avoids losing downstream activity. |
| `events` | Exact duplicate PK row | 1 | `E00006` (row 1382) | **Removed** 1 duplicate copy; retained 1 canonical row | Prevents inflating event totals for `U0001`. |
| `events` | Unmatched `user_id` (orphan FK) | 1 | `E00011` (`user_id=U9999`) | **Removed** from `events_cleaned` and moved to `quarantined_records` | `U9999` does not exist in `users` (likely synthetic/test record); quarantining preserves FK integrity without silent deletion. |
| `events` | Invalid `event_name` (`unknown_event`) | 1 | `E00021` (`U0002`) | **Retained** & flagged (`invalid_event_name`) | Timestamp/session/user are valid; keeping with flag lets funnel queries report or filter it transparently. |
| `events` | Missing `event_timestamp` (blank) | 1 | `E00031` (`U0003`) | **Retained**; stored as `NULL` in SQL + flagged (`missing_timestamp`) | Valid `app_open` count; avoids fabricating timestamps while safely excluding from time-series queries. |
| `chatbot_interactions` | Exact duplicate PK row | 1 | `C00041` (row 452) | **Removed** 1 duplicate copy; retained 1 canonical row | Prevents double-counting conversation volume for `U0092`. |
| `chatbot_interactions` | Missing `topic` (blank) | 1 | `C00013` (`U0120`) | **Retained**; standardized to `'Unknown'` + flagged (`missing_topic`) | Timestamp, `Answered` status, and `message_count = 6` are valid. |
| `chatbot_interactions` | Invalid `message_count` (`-1`) | 1 | `C00026` (`U0087`) | **Retained** row; converted `-1` → `NULL` + flagged (`invalid_negative_message_count`) | Negative counts corrupt `SUM`/`AVG`; nulling preserves the valid `Answered` interaction record. |

**Row Counts After Cleaning:**
- `users`: 121 raw → **120 cleaned**
- `events`: 1,381 raw → **1,379 cleaned** (1 duplicate removed, 1 orphan quarantined)
- `chatbot_interactions`: 451 raw → **450 cleaned**

### Recommended Data-Quality Rules for Future Data Collection
1. **Strict Schema & Enum Validation at Ingestion:** Enforce `NOT NULL` on `state`, `acquisition_channel`, `event_timestamp`, and `topic`, plus enum/allowlist checks on `event_name` (reject or route `unknown_event` to a dead-letter queue) and `CHECK (message_count > 0)` on `chatbot_interactions`.
2. **Enforce Foreign-Key & Referential Checks Before Warehouse Load:** Validate every incoming `events.user_id` and `chatbot_interactions.user_id` against `users.user_id`, routing test/orphan IDs (like `U9999`) to a quarantine table with automated alerts.
3. **Globally Unique Session IDs & Unified Chatbot Telemetry:** Replace pooled/reused `session_id`s (currently 365 of 426 `session_id`s are shared across multiple users) with per-user UUIDs, and ensure `chatbot_start` fires consistently across Web, Android, and WhatsApp whenever a `chatbot_interactions` session begins.

---

## Task C — SQL Assessment

- **SQL Dialect:** SQLite 3 (tested on SQLite 3.37.2 against `data/myna_bolo.db`)
- **Full Commented SQL File:** [myna_bolo_queries.sql](file:///home/aman/.gemini/antigravity/scratch/myna-mahila-assignment/sql/myna_bolo_queries.sql)
- **Techniques Demonstrated:** `CTEs` (`WITH`), `INNER JOIN` / `LEFT JOIN` / `CROSS JOIN`, `GROUP BY` aggregations, `CASE` expressions, `strftime`/`date` calendar arithmetic, and window functions (`SUM() OVER()`, `RANK() OVER()`, `DENSE_RANK() OVER()`).

### Verified Summary of Query Results
1. **Registered Users Overall & by State:** **120 unique users** — Maharashtra: **56 (46.67%)**, Andhra Pradesh: **30 (25.00%)**, Karnataka: **22 (18.33%)**, Haryana: **11 (9.17%)**, Unknown: **1 (0.83%)**.
2. **Events by `event_name` & `platform`:** **1,379 total events** across 19 `(event_name, platform)` combinations; top pair is `content_view` on Web (**132 events**, 38 users), followed by `app_open` on Android (**118**) and Web (**117**). `unknown_event` on Android accounts for 1 event (0.07%).
3. **Chatbot Starters & % of Registered Users:**
   - Using `events.event_name = 'chatbot_start'`: **90 users (75.00% of 120)**.
   - Reconciling with `chatbot_interactions`: **119 users (99.17% of 120)** have a recorded chatbot interaction (exposing a 29-user `chatbot_start` tracking gap).
4. **Monthly Active Users (MAU):**
   - `2026-08`: **33** MAU (94 events)
   - `2026-09`: **69** MAU (263 events)
   - `2026-10`: **102** MAU (448 events — peak)
   - `2026-11`: **87** MAU (340 events)
   - `2026-12`: **52** MAU (203 events)
   - `2027-01`: **13** MAU (30 events)
5. **User-Level Summary:** Pre-aggregated `event_summary` and `chat_summary` CTEs joined onto `users` (120 rows) preventing many-to-many multiplication, with NULL-safe `most_recent_activity_date` across both tables.
6. **State Ranking (Window Function):** `RANK()` and `DENSE_RANK()` assign 1: Maharashtra (56), 2: Andhra Pradesh (30), 3: Karnataka (22), 4: Haryana (11), 5: Unknown (1).
7. **Month-0 Active but Month+1 Inactive Users (6 users):** `U0039`, `U0038`, `U0087`, `U0075`, `U0111`, `U0089`.
   - **Retention Definition:** User recorded ≥1 valid-timestamp event in their signup calendar month (Month 0) AND ≥1 event in the immediately following calendar month (Month 1).
   - **Limitations:** (a) Calendar-month cutoffs penalize late-month signups unevenly vs. rolling 30-day windows (39 of 120 users had 0 events in Month 0 partly due to late-month signup dates and an average 9.1-day activation lag); (b) excludes `E00031` (NULL timestamp) and chatbot-only timestamps; (c) does not distinguish permanent churn from Month+2 resurrection.

---

## Task D — Product Analytics & Visualisation

Interactive, offline-capable HTML dashboard built at [dashboard.html](file:///home/aman/.gemini/antigravity/scratch/myna-mahila-assignment/dashboard/dashboard.html) (open in any browser; includes a **Print / Save PDF** button and interactive **Month Range, State, Platform, and Acquisition Channel** filters).

Includes all 6 visuals plus KPI summary cards and an explicit **KPI Definitions Table** (numerator, denominator, time period, and cleaning notes):
1. Registered Users & Monthly Active Users (MAU) over time (`2026-08` – `2027-01`)
2. Users & Events by State / Acquisition Channel (interactive toggle)
3. Event Mix by Platform (`Web`, `Android`, `WhatsApp`)
4. Chatbot Interactions by Topic & Response Status (`Answered`, `Escalated`, `Unanswered`)
5. User Journey Funnel (Denominator: Registered Users, with instrumentation gap callout)
6. Calendar-Month Cohort Retention Heatmap (Month 0 to Month +3)

---

## Task E — Insights and Communication

See the standalone 1-page executive brief: [insight_note.md](file:///home/aman/.gemini/antigravity/scratch/myna-mahila-assignment/docs/insight_note.md).

---

## Task F — Learning Agility

- **Feature / Tool Explored:** Building a **zero-dependency, offline-capable interactive BI dashboard in pure HTML/CSS/SVG + Vanilla JavaScript** backed by a reproducible **SQLite 3** analytics pipeline (using SQLite calendar-month date arithmetic `date(signup_date, 'start of month', '+1 month')`, window functions `SUM() OVER()` / `RANK() OVER()`, and client-side dynamic cohort-heatmap recalculation).
- **What Was Learned:**
  1. How subtle SQL join traps—such as joining two fact tables (`events` and `chatbot_interactions`) directly onto `users`—silently inflate metrics unless each fact table is pre-aggregated in a CTE first.
  2. How SQLite's `MAX(col1, col2)` scalar function returns `NULL` if *either* argument is `NULL`, requiring explicit `CASE` handling for users with zero chatbot interactions (such as `U0014`).
  3. How to construct valid OOXML `.xlsx` files programmatically using Python's standard library (`zipfile` + XML) and embed live filterable SVG charts directly in a single portable HTML file.
- **Resources Used:** SQLite official date/time and window-function documentation, OOXML SpreadsheetML structure reference, and standard Python `sqlite3`/`csv`/`zipfile` library docs.
- **What to Try Next:** Connect the cleaned SQLite/CSV pipeline to **Metabase** or **Looker Studio** for scheduled team sharing, and build **rolling 7-day / 30-day cohort retention curves** in SQL to eliminate calendar-month boundary bias.
