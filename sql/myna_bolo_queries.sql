-- ============================================================================
-- MYNA MAHILA FOUNDATION — DATA ANALYST INTERN TECHNICAL ASSIGNMENT
-- Task C: SQL Assessment
-- ============================================================================
-- SQL Dialect : SQLite 3 (tested on SQLite 3.37.2 via data/myna_bolo.db)
-- Data Source : Cleaned tables (users, events, chatbot_interactions)
-- Assumptions :
--   1. Exact duplicate PKs removed prior to load (U0015, E00006, C00041).
--   2. Orphan event E00011 (user_id = 'U9999') quarantined out of events.
--   3. Missing state (U0008), missing acquisition_channel (U0020), and missing
--      topic (C00013) standardized to 'Unknown'.
--   4. Missing event_timestamp (E00031) stored as NULL; invalid negative
--      message_count (C00026) stored as NULL.
--   5. Invalid event_name ('unknown_event', E00021) retained and flagged.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Query 1: Total number of unique registered users, overall and by state
-- Demonstrates: CTE, GROUP BY, Window Function (SUM() OVER()), aggregation
-- ----------------------------------------------------------------------------
WITH state_counts AS (
    SELECT
        state,
        COUNT(DISTINCT user_id) AS unique_users
    FROM users
    GROUP BY state
)
SELECT
    state,
    unique_users,
    SUM(unique_users) OVER () AS total_registered_users,
    ROUND(100.0 * unique_users / SUM(unique_users) OVER (), 2) AS pct_of_users
FROM state_counts
ORDER BY unique_users DESC, state ASC;


-- ----------------------------------------------------------------------------
-- Query 2: Total events by event_name and platform
-- Demonstrates: GROUP BY aggregation across two dimensions + share calculation
-- Note: Includes E00021 ('unknown_event', flagged in data_quality_flag) for
--       full transparency; excludes quarantined orphan E00011 (U9999).
-- ----------------------------------------------------------------------------
SELECT
    event_name,
    platform,
    COUNT(*) AS total_events,
    COUNT(DISTINCT user_id) AS unique_users,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_all_events
FROM events
GROUP BY event_name, platform
ORDER BY total_events DESC, event_name ASC, platform ASC;


-- ----------------------------------------------------------------------------
-- Query 3: Users who started a chatbot interaction & % of registered users
-- Demonstrates: CTEs, LEFT JOIN, conditional COUNT(DISTINCT)
-- Note: We report both definitions explicitly because our audit uncovered a
--       tracking gap: 90 users logged 'chatbot_start' in events, whereas 119
--       users appear in the chatbot_interactions table (29 users interacted
--       with the chatbot without a recorded 'chatbot_start' event).
-- ----------------------------------------------------------------------------
WITH total_users AS (
    SELECT COUNT(DISTINCT user_id) AS registered_users
    FROM users
),
event_starters AS (
    SELECT COUNT(DISTINCT user_id) AS users_with_chatbot_start_event
    FROM events
    WHERE event_name = 'chatbot_start'
),
interaction_users AS (
    SELECT COUNT(DISTINCT user_id) AS users_in_chatbot_table
    FROM chatbot_interactions
)
SELECT
    tu.registered_users,
    es.users_with_chatbot_start_event,
    ROUND(100.0 * es.users_with_chatbot_start_event / tu.registered_users, 2)
        AS pct_chatbot_start_event,
    iu.users_in_chatbot_table,
    ROUND(100.0 * iu.users_in_chatbot_table / tu.registered_users, 2)
        AS pct_chatbot_interactions_table
FROM total_users tu
CROSS JOIN event_starters es
CROSS JOIN interaction_users iu;


-- ----------------------------------------------------------------------------
-- Query 4: Monthly Active Users (MAU)
-- Definition: Unique registered users with >= 1 valid-timestamp event in each
--             calendar month.
-- Note: Excludes 1 event with NULL event_timestamp (E00031, U0003).
-- ----------------------------------------------------------------------------
SELECT
    strftime('%Y-%m', event_timestamp) AS calendar_month,
    COUNT(DISTINCT user_id) AS monthly_active_users,
    COUNT(*) AS total_events_in_month
FROM events
WHERE event_timestamp IS NOT NULL
GROUP BY strftime('%Y-%m', event_timestamp)
ORDER BY calendar_month ASC;


-- ----------------------------------------------------------------------------
-- Query 5: User-level summary
-- Columns: user_id, signup_date, state, platform, total_events,
--          total_chatbot_interactions, most_recent_activity_date
-- Demonstrates: CTEs to prevent many-to-many fan-out before LEFT JOINs,
--               aggregations, and NULL-safe comparison across event & chat dates.
-- ----------------------------------------------------------------------------
WITH event_summary AS (
    SELECT
        user_id,
        COUNT(*) AS total_events,
        MAX(date(event_timestamp)) AS last_event_date
    FROM events
    GROUP BY user_id
),
chat_summary AS (
    SELECT
        user_id,
        COUNT(*) AS total_chatbot_interactions,
        MAX(date(interaction_timestamp)) AS last_chat_date
    FROM chatbot_interactions
    GROUP BY user_id
)
SELECT
    u.user_id,
    u.signup_date,
    u.state,
    u.platform,
    COALESCE(e.total_events, 0) AS total_events,
    COALESCE(c.total_chatbot_interactions, 0) AS total_chatbot_interactions,
    e.last_event_date,
    c.last_chat_date,
    CASE
        WHEN e.last_event_date IS NULL THEN c.last_chat_date
        WHEN c.last_chat_date IS NULL THEN e.last_event_date
        WHEN e.last_event_date >= c.last_chat_date THEN e.last_event_date
        ELSE c.last_chat_date
    END AS most_recent_activity_date
FROM users u
LEFT JOIN event_summary e ON u.user_id = e.user_id
LEFT JOIN chat_summary c  ON u.user_id = c.user_id
ORDER BY u.user_id ASC;


-- ----------------------------------------------------------------------------
-- Query 6: Rank states by number of registered users using a window function
-- Demonstrates: CTE, GROUP BY, RANK() / DENSE_RANK() window functions
-- ----------------------------------------------------------------------------
WITH state_users AS (
    SELECT
        state,
        COUNT(DISTINCT user_id) AS registered_users
    FROM users
    GROUP BY state
)
SELECT
    RANK() OVER (ORDER BY registered_users DESC) AS user_rank,
    DENSE_RANK() OVER (ORDER BY registered_users DESC) AS dense_rank_val,
    state,
    registered_users,
    ROUND(100.0 * registered_users / SUM(registered_users) OVER (), 2) AS pct_share
FROM state_users
ORDER BY user_rank ASC, state ASC;


-- ----------------------------------------------------------------------------
-- Query 7: Users active in signup month who did NOT record an event in the
--          following calendar month (Month+1 Churn / Non-Retention)
--
-- Retention Definition:
--   Calendar-Month M+1 Retention = A registered user who recorded >= 1 event
--   in their signup calendar month (Month 0) AND >= 1 event in the immediately
--   following calendar month (Month 1 = Month 0 + 1 calendar month).
--   This query returns users meeting Month 0 activity who had 0 events in
--   Month 1 (i.e., Month+1 churned users).
--
-- Limitations:
--   1. Calendar-month boundaries penalize late-month signups unevenly vs
--      rolling 30-day windows (e.g., someone signing up Oct 28 has only 4 days
--      left in October to record an active event in Month 0, whereas an Aug 1
--      signup has 31 days).
--   2. Only uses `events` timestamps as instructed; ignores activity only
--      logged in `chatbot_interactions` and excludes 1 event with NULL
--      timestamp (E00031, U0003).
--   3. Does not account for users who returned in Month+2 without Month+1
--      activity (resurrected users).
-- ----------------------------------------------------------------------------
WITH user_months AS (
    SELECT
        u.user_id,
        u.signup_date,
        u.state,
        u.platform,
        u.acquisition_channel,
        strftime('%Y-%m', u.signup_date) AS signup_month,
        strftime('%Y-%m', date(u.signup_date, 'start of month', '+1 month')) AS next_month
    FROM users u
),
monthly_event_activity AS (
    SELECT DISTINCT
        user_id,
        strftime('%Y-%m', event_timestamp) AS active_month
    FROM events
    WHERE event_timestamp IS NOT NULL
)
SELECT
    um.user_id,
    um.signup_date,
    um.signup_month,
    um.next_month,
    um.state,
    um.platform,
    um.acquisition_channel
FROM user_months um
INNER JOIN monthly_event_activity m0
    ON um.user_id = m0.user_id
   AND um.signup_month = m0.active_month
LEFT JOIN monthly_event_activity m1
    ON um.user_id = m1.user_id
   AND um.next_month = m1.active_month
WHERE m1.user_id IS NULL
ORDER BY um.signup_date ASC, um.user_id ASC;
