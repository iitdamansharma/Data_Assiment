# Myna Mahila Foundation — Data Analyst Intern Technical Assignment

Complete end-to-end solution for the **Myna Bolo Digital Platform** case study covering data understanding, data cleaning & audit logging, SQL analysis (SQLite 3), an interactive offline-capable product analytics dashboard, a 1-page executive insight note, and learning reflections.

---

## Repository Structure

```text
myna-mahila-assignment/
├── README.md                              # Tools, reproduction steps, assumptions & AI disclosure
├── data/
│   ├── raw/                               # Unmodified raw CSV exports from the assignment workbook
│   │   ├── users_raw.csv
│   │   ├── events_raw.csv
│   │   ├── chatbot_interactions_raw.csv
│   │   └── data_dictionary.csv
│   ├── cleaned/                           # Cleaned datasets, audit logs & multi-sheet Excel workbook
│   │   ├── myna_bolo_cleaned.xlsx         # 9-sheet workbook (cleaned, logs, quarantined, raw)
│   │   ├── users_cleaned.csv
│   │   ├── events_cleaned.csv
│   │   ├── chatbot_interactions_cleaned.csv
│   │   ├── cleaning_log.csv
│   │   └── quarantined_records.csv
│   └── myna_bolo.db                       # SQLite 3 database loaded with cleaned & log tables
├── sql/
│   └── myna_bolo_queries.sql              # Commented SQL queries for Task C (Queries 1–7)
├── dashboard/
│   └── dashboard.html                     # Interactive self-contained HTML/SVG dashboard (Task D)
├── docs/
│   ├── assignment_responses.md            # Complete responses to Tasks A–F
│   └── insight_note.md                    # Standalone 1-page executive insight note (Task E)
└── scripts/
    ├── clean_and_build_db.py              # Reproducible cleaning script + SQLite loader
    ├── export_xlsx.py                     # Multi-sheet .xlsx generator (Python stdlib OOXML)
    └── build_dashboard.py                 # Generates dashboard.html directly from cleaned CSVs
```

---

## Tools Used

- **Python 3 (Standard Library):** `csv`, `sqlite3`, `json`, `zipfile`, `xml.sax.saxutils` for auditing, cleaning, OOXML `.xlsx` generation, and dashboard compilation.
- **SQLite 3 (3.37.2):** Relational database with `PRIMARY KEY`, `FOREIGN KEY`, and `CHECK` constraints for executing Task C SQL queries.
- **HTML5 / CSS3 / SVG / Vanilla JavaScript:** Self-contained interactive dashboard (`dashboard/dashboard.html`) with live Month, State, Platform, and Acquisition Channel filters plus Print-to-PDF support.

---

## Steps to Reproduce

Run from the repository root (`myna-mahila-assignment/`):

1. **Clean raw CSVs, generate cleaning logs, and build the SQLite database (`data/myna_bolo.db`):**
   ```bash
   python3 scripts/clean_and_build_db.py
   ```
2. **Generate the multi-sheet Excel workbook (`data/cleaned/myna_bolo_cleaned.xlsx`):**
   ```bash
   python3 scripts/export_xlsx.py
   ```
3. **Execute all Task C SQL queries against `data/myna_bolo.db`:**
   ```bash
   python3 -c "import sqlite3; c=sqlite3.connect('data/myna_bolo.db'); print(c.execute('SELECT COUNT(*) FROM users').fetchone())"
   # Or open sql/myna_bolo_queries.sql in any SQLite client (DB Browser for SQLite, DBeaver, sqlite3 CLI)
   ```
4. **Rebuild (or open) the interactive dashboard (`dashboard/dashboard.html`):**
   ```bash
   python3 scripts/build_dashboard.py
   ```
   Open `dashboard/dashboard.html` in any web browser. To export a PDF snapshot for email submission, click **Print / Save PDF** in the top-right corner.

---

## Key Assumptions Made

1. **No Silent Deletions:** Only exact primary-key duplicate rows (`U0015`, `E00006`, `C00041`) were deduplicated (retaining 1 canonical row each). The orphan event `E00011` (`user_id = U9999`) was removed from `events_cleaned` to preserve foreign-key integrity and archived in `quarantined_records.csv` and the `quarantined_records` sheet/table.
2. **Missing Categorical Values Standardized to `'Unknown'`:** Blank `state` (`U0008`), `acquisition_channel` (`U0020`), and `topic` (`C00013`) were retained and set to `'Unknown'` with explicit `data_quality_flag` tags so user and interaction totals remain complete.
3. **Missing Timestamp & Invalid Numeric Values Nulled:** `E00031` (`event_timestamp` blank) and `C00026` (`message_count = -1`) were retained with `NULL` in those fields so counts stay accurate while time-series and `AVG(message_count)` aggregations are not distorted.
4. **`unknown_event` (`E00021`) Retained and Flagged:** Kept in `events_cleaned` (`data_quality_flag = 'invalid_event_name'`) for transparent reporting in event-mix queries.
5. **Chatbot Adoption Reconciliation:** `events.event_name = 'chatbot_start'` (90 users, 75.0%) undercounts actual chatbot users relative to `chatbot_interactions` (119 users, 99.2%); both metrics are reported explicitly rather than assuming one is wrong.
6. **Pooled `session_id`s:** `session_id` values (`S0001`–`S0450`) are shared across multiple users (365/426 IDs) in this synthetic dataset and are therefore not used for session-duration or session-level funnel grouping.

---

## AI Tool Disclosure (Per Assignment Section 6)

- **Tool Used:** Google Antigravity (AI coding and data analysis assistant).
- **How It Was Used:** Assisted with programmatic data-quality auditing across the three raw CSV tables, drafting the Python data-cleaning pipeline, SQLite query authoring/verification, OOXML Excel export scripting, and building the self-contained HTML/SVG dashboard and written summaries. All figures, SQL query results, and cleaning counts were executed and verified directly against the local SQLite database and cleaned CSV files.
# Data_Assiment
