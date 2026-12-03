#!/usr/bin/env python3
"""
Clean raw Myna Bolo datasets, produce cleaning_log.csv and quarantined_records.csv,
and load both raw and cleaned tables into a SQLite database (data/myna_bolo.db).
"""

import csv
import os
import sqlite3

ROOT = "/home/aman/.gemini/antigravity/scratch/myna-mahila-assignment"
RAW_DIR = os.path.join(ROOT, "data", "raw")
CLEAN_DIR = os.path.join(ROOT, "data", "cleaned")
DB_PATH = os.path.join(ROOT, "data", "myna_bolo.db")

os.makedirs(CLEAN_DIR, exist_ok=True)


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    users_raw = load_csv(os.path.join(RAW_DIR, "users_raw.csv"))
    events_raw = load_csv(os.path.join(RAW_DIR, "events_raw.csv"))
    chats_raw = load_csv(os.path.join(RAW_DIR, "chatbot_interactions_raw.csv"))
    data_dict = load_csv(os.path.join(RAW_DIR, "data_dictionary.csv"))

    cleaning_log = []
    quarantined = []

    # ------------------------------------------------------------------
    # 1. Clean users
    # ------------------------------------------------------------------
    seen_users = set()
    users_cleaned = []
    dup_user_ids = []

    for row in users_raw:
        uid = row["user_id"].strip()
        if uid in seen_users:
            dup_user_ids.append(uid)
            continue
        seen_users.add(uid)

        flags = []
        state = row["state"].strip()
        if not state:
            state = "Unknown"
            flags.append("missing_state")

        acq = row["acquisition_channel"].strip()
        if not acq:
            acq = "Unknown"
            flags.append("missing_acquisition_channel")

        users_cleaned.append({
            "user_id": uid,
            "signup_date": row["signup_date"].strip(),
            "state": state,
            "age_group": row["age_group"].strip(),
            "acquisition_channel": acq,
            "platform": row["platform"].strip(),
            "data_quality_flag": ";".join(flags) if flags else "OK",
        })

    if dup_user_ids:
        cleaning_log.append({
            "table_name": "users",
            "issue_type": "Duplicate primary key (exact row duplicate)",
            "affected_records": len(dup_user_ids),
            "record_ids": ", ".join(dup_user_ids),
            "action_taken": "Removed duplicate row; retained 1 canonical record per user_id",
            "rationale": "Prevents double-counting registered users in cohort, state, and join aggregations.",
        })
    cleaning_log.append({
        "table_name": "users",
        "issue_type": "Missing categorical value (state is blank)",
        "affected_records": 1,
        "record_ids": "U0008",
        "action_taken": "Retained record; standardized blank state to 'Unknown' and flagged ('missing_state')",
        "rationale": "User has valid signup and 9 platform events; retaining avoids losing activity data while keeping state breakdowns transparent.",
    })
    cleaning_log.append({
        "table_name": "users",
        "issue_type": "Missing categorical value (acquisition_channel is blank)",
        "affected_records": 1,
        "record_ids": "U0020",
        "action_taken": "Retained record; standardized blank acquisition_channel to 'Unknown' and flagged ('missing_acquisition_channel')",
        "rationale": "User has 19 platform events and 1 chatbot interaction; retaining preserves downstream behaviour metrics.",
    })

    # ------------------------------------------------------------------
    # 2. Clean events
    # ------------------------------------------------------------------
    valid_user_ids = {r["user_id"] for r in users_cleaned}
    seen_events = set()
    events_cleaned = []
    dup_event_ids = []

    for row in events_raw:
        eid = row["event_id"].strip()
        uid = row["user_id"].strip()

        if eid in seen_events:
            dup_event_ids.append(eid)
            continue
        seen_events.add(eid)

        if uid not in valid_user_ids:
            quarantined.append({
                "source_table": "events",
                "record_id": eid,
                "user_id": uid,
                "reason": "Unmatched user_id (foreign key orphan; user_id not present in users table)",
                "raw_payload": str(row),
            })
            continue

        flags = []
        ename = row["event_name"].strip()
        if ename == "unknown_event":
            flags.append("invalid_event_name")

        ets = row["event_timestamp"].strip()
        if not ets:
            ets = ""  # Stored as NULL in SQLite
            flags.append("missing_timestamp")

        events_cleaned.append({
            "event_id": eid,
            "user_id": uid,
            "event_name": ename,
            "event_timestamp": ets,
            "platform": row["platform"].strip(),
            "session_id": row["session_id"].strip(),
            "data_quality_flag": ";".join(flags) if flags else "OK",
        })

    if dup_event_ids:
        cleaning_log.append({
            "table_name": "events",
            "issue_type": "Duplicate primary key (exact row duplicate)",
            "affected_records": len(dup_event_ids),
            "record_ids": ", ".join(dup_event_ids),
            "action_taken": "Removed duplicate row; retained 1 canonical record per event_id",
            "rationale": "Prevents inflating event counts and user engagement totals.",
        })
    cleaning_log.append({
        "table_name": "events",
        "issue_type": "Unmatched foreign key (user_id not in users)",
        "affected_records": 1,
        "record_ids": "E00011 (user_id=U9999)",
        "action_taken": "Removed from events_cleaned and moved to quarantined_records",
        "rationale": "U9999 has no matching user record (likely synthetic/test ID); quarantining preserves referential integrity without silent deletion.",
    })
    cleaning_log.append({
        "table_name": "events",
        "issue_type": "Invalid/unmapped event_name ('unknown_event')",
        "affected_records": 1,
        "record_ids": "E00021 (user_id=U0002)",
        "action_taken": "Retained record and flagged ('invalid_event_name')",
        "rationale": "Timestamp, session, and user are valid; retaining with a flag preserves total activity while allowing funnel/mix queries to handle or report it explicitly.",
    })
    cleaning_log.append({
        "table_name": "events",
        "issue_type": "Missing timestamp (event_timestamp is blank)",
        "affected_records": 1,
        "record_ids": "E00031 (user_id=U0003)",
        "action_taken": "Retained record; stored empty timestamp as NULL in SQL and flagged ('missing_timestamp')",
        "rationale": "Valid app_open event; avoids fabricating a timestamp while keeping event counts intact and excluding NULLs from time-series/retention queries.",
    })

    # ------------------------------------------------------------------
    # 3. Clean chatbot_interactions
    # ------------------------------------------------------------------
    seen_chats = set()
    chats_cleaned = []
    dup_chat_ids = []

    for row in chats_raw:
        cid = row["interaction_id"].strip()
        uid = row["user_id"].strip()

        if cid in seen_chats:
            dup_chat_ids.append(cid)
            continue
        seen_chats.add(cid)

        if uid not in valid_user_ids:
            quarantined.append({
                "source_table": "chatbot_interactions",
                "record_id": cid,
                "user_id": uid,
                "reason": "Unmatched user_id (foreign key orphan)",
                "raw_payload": str(row),
            })
            continue

        flags = []
        topic = row["topic"].strip()
        if not topic:
            topic = "Unknown"
            flags.append("missing_topic")

        mc_raw = row["message_count"].strip()
        mc_clean = mc_raw
        try:
            if int(mc_raw) <= 0:
                mc_clean = ""  # Stored as NULL in SQLite
                flags.append("invalid_negative_message_count")
        except ValueError:
            mc_clean = ""
            flags.append("invalid_non_numeric_message_count")

        chats_cleaned.append({
            "interaction_id": cid,
            "user_id": uid,
            "interaction_timestamp": row["interaction_timestamp"].strip(),
            "topic": topic,
            "response_status": row["response_status"].strip(),
            "message_count": mc_clean,
            "data_quality_flag": ";".join(flags) if flags else "OK",
        })

    if dup_chat_ids:
        cleaning_log.append({
            "table_name": "chatbot_interactions",
            "issue_type": "Duplicate primary key (exact row duplicate)",
            "affected_records": len(dup_chat_ids),
            "record_ids": ", ".join(dup_chat_ids),
            "action_taken": "Removed duplicate row; retained 1 canonical record per interaction_id",
            "rationale": "Prevents double-counting chatbot conversations and inflating user interaction totals.",
        })
    cleaning_log.append({
        "table_name": "chatbot_interactions",
        "issue_type": "Missing categorical value (topic is blank)",
        "affected_records": 1,
        "record_ids": "C00013 (user_id=U0120)",
        "action_taken": "Retained record; standardized blank topic to 'Unknown' and flagged ('missing_topic')",
        "rationale": "Interaction timestamp, status ('Answered'), and message_count (6) are valid; retaining preserves overall chatbot volume.",
    })
    cleaning_log.append({
        "table_name": "chatbot_interactions",
        "issue_type": "Invalid numeric value (message_count = -1)",
        "affected_records": 1,
        "record_ids": "C00026 (user_id=U0087)",
        "action_taken": "Retained interaction record; nulled invalid message_count (-1 -> NULL) and flagged ('invalid_negative_message_count')",
        "rationale": "Negative message counts are impossible; setting to NULL prevents distorting SUM/AVG message_count while retaining the valid interaction record.",
    })

    # Write cleaned CSVs
    write_csv(
        os.path.join(CLEAN_DIR, "users_cleaned.csv"),
        ["user_id", "signup_date", "state", "age_group", "acquisition_channel", "platform", "data_quality_flag"],
        users_cleaned,
    )
    write_csv(
        os.path.join(CLEAN_DIR, "events_cleaned.csv"),
        ["event_id", "user_id", "event_name", "event_timestamp", "platform", "session_id", "data_quality_flag"],
        events_cleaned,
    )
    write_csv(
        os.path.join(CLEAN_DIR, "chatbot_interactions_cleaned.csv"),
        ["interaction_id", "user_id", "interaction_timestamp", "topic", "response_status", "message_count", "data_quality_flag"],
        chats_cleaned,
    )
    write_csv(
        os.path.join(CLEAN_DIR, "cleaning_log.csv"),
        ["table_name", "issue_type", "affected_records", "record_ids", "action_taken", "rationale"],
        cleaning_log,
    )
    write_csv(
        os.path.join(CLEAN_DIR, "quarantined_records.csv"),
        ["source_table", "record_id", "user_id", "reason", "raw_payload"],
        quarantined,
    )

    # ------------------------------------------------------------------
    # 4. Build SQLite Database
    # ------------------------------------------------------------------
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON;")

    cur.executescript("""
        CREATE TABLE users (
            user_id             TEXT PRIMARY KEY,
            signup_date         TEXT NOT NULL,
            state               TEXT NOT NULL,
            age_group           TEXT NOT NULL,
            acquisition_channel TEXT NOT NULL,
            platform            TEXT NOT NULL,
            data_quality_flag   TEXT NOT NULL
        );

        CREATE TABLE events (
            event_id            TEXT PRIMARY KEY,
            user_id             TEXT NOT NULL,
            event_name          TEXT NOT NULL,
            event_timestamp     TEXT,
            platform            TEXT NOT NULL,
            session_id          TEXT NOT NULL,
            data_quality_flag   TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE chatbot_interactions (
            interaction_id        TEXT PRIMARY KEY,
            user_id               TEXT NOT NULL,
            interaction_timestamp TEXT NOT NULL,
            topic                 TEXT NOT NULL,
            response_status       TEXT NOT NULL,
            message_count         INTEGER CHECK (message_count IS NULL OR message_count > 0),
            data_quality_flag     TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE cleaning_log (
            log_id           INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name       TEXT NOT NULL,
            issue_type       TEXT NOT NULL,
            affected_records INTEGER NOT NULL,
            record_ids       TEXT NOT NULL,
            action_taken     TEXT NOT NULL,
            rationale        TEXT NOT NULL
        );

        CREATE TABLE quarantined_records (
            source_table TEXT NOT NULL,
            record_id    TEXT NOT NULL,
            user_id      TEXT NOT NULL,
            reason       TEXT NOT NULL,
            raw_payload  TEXT NOT NULL
        );

        CREATE TABLE data_dictionary (
            table_name  TEXT NOT NULL,
            column_name TEXT NOT NULL,
            description TEXT NOT NULL
        );
    """)

    cur.executemany(
        "INSERT INTO users VALUES (:user_id, :signup_date, :state, :age_group, :acquisition_channel, :platform, :data_quality_flag)",
        users_cleaned,
    )
    cur.executemany(
        "INSERT INTO events VALUES (:event_id, :user_id, :event_name, NULLIF(:event_timestamp, ''), :platform, :session_id, :data_quality_flag)",
        events_cleaned,
    )
    cur.executemany(
        "INSERT INTO chatbot_interactions VALUES (:interaction_id, :user_id, :interaction_timestamp, :topic, :response_status, NULLIF(:message_count, ''), :data_quality_flag)",
        chats_cleaned,
    )
    cur.executemany(
        "INSERT INTO cleaning_log (table_name, issue_type, affected_records, record_ids, action_taken, rationale) VALUES (:table_name, :issue_type, :affected_records, :record_ids, :action_taken, :rationale)",
        cleaning_log,
    )
    cur.executemany(
        "INSERT INTO quarantined_records VALUES (:source_table, :record_id, :user_id, :reason, :raw_payload)",
        quarantined,
    )
    cur.executemany(
        "INSERT INTO data_dictionary VALUES (:table_name, :column_name, :description)",
        data_dict,
    )

    conn.commit()
    conn.close()

    print(f"Cleaned counts -> users: {len(users_cleaned)}, events: {len(events_cleaned)}, chatbot_interactions: {len(chats_cleaned)}")
    print(f"Cleaning log entries: {len(cleaning_log)}, Quarantined records: {len(quarantined)}")
    print(f"SQLite DB written to {DB_PATH}")


if __name__ == "__main__":
    main()
