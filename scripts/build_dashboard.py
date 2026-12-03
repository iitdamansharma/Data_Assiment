#!/usr/bin/env python3
"""
Build a self-contained, offline-capable interactive HTML dashboard
(dashboard/dashboard.html) directly from the cleaned CSV files.
"""

import csv
import json
import os

ROOT = "/home/aman/.gemini/antigravity/scratch/myna-mahila-assignment"
CLEAN_DIR = os.path.join(ROOT, "data", "cleaned")
OUT_HTML = os.path.join(ROOT, "dashboard", "dashboard.html")

os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)


def load_csv(name):
    with open(os.path.join(CLEAN_DIR, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    users = load_csv("users_cleaned.csv")
    events = load_csv("events_cleaned.csv")
    chats = load_csv("chatbot_interactions_cleaned.csv")

    payload = {
        "users": users,
        "events": events,
        "chats": chats,
    }
    data_json = json.dumps(payload, separators=(",", ":"))

    html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Myna Bolo — Product & Programme Analytics Dashboard</title>
  <style>
    :root {
      --bg: #f6f4f8;
      --card: #ffffff;
      --ink: #1e1b24;
      --muted: #645d70;
      --border: #e5dfec;
      --plum: #8b1e63;
      --plum-dark: #681349;
      --plum-soft: #f7eaf2;
      --rose: #d9468f;
      --teal: #0f766e;
      --teal-soft: #e6f4f2;
      --amber: #d97706;
      --amber-soft: #fef3c7;
      --red: #dc2626;
      --red-soft: #fee2e2;
      --slate: #475569;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Arial, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.45;
    }
    .container {
      max-width: 1360px;
      margin: 0 auto;
      padding: 20px 24px 48px;
    }
    header {
      background: linear-gradient(135deg, var(--plum-dark) 0%, var(--plum) 60%, #b42b7a 100%);
      color: #fff;
      padding: 22px 26px;
      border-radius: 14px;
      margin-bottom: 18px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      box-shadow: 0 8px 24px rgba(104, 19, 73, 0.16);
    }
    header h1 {
      margin: 0 0 4px;
      font-size: 1.45rem;
      letter-spacing: -0.01em;
    }
    header p {
      margin: 0;
      font-size: 0.9rem;
      opacity: 0.92;
    }
    .header-actions {
      display: flex;
      gap: 10px;
      align-items: center;
    }
    .btn {
      border: 1px solid rgba(255,255,255,0.35);
      background: rgba(255,255,255,0.14);
      color: #fff;
      padding: 8px 14px;
      border-radius: 8px;
      font-size: 0.85rem;
      font-weight: 600;
      cursor: pointer;
    }
    .btn:hover { background: rgba(255,255,255,0.24); }
    .btn-light {
      background: #fff;
      color: var(--plum-dark);
      border-color: #fff;
    }
    .btn-light:hover { background: #fdf2f8; }

    /* Filters */
    .filter-bar {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 18px;
      margin-bottom: 18px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 12px;
      align-items: end;
    }
    .filter-group label {
      display: block;
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      margin-bottom: 5px;
    }
    .filter-group select, .filter-group input {
      width: 100%;
      padding: 7px 10px;
      border: 1px solid #d5cce0;
      border-radius: 8px;
      font-size: 0.88rem;
      background: #fff;
      color: var(--ink);
    }

    /* KPI Strip */
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 14px;
      margin-bottom: 20px;
    }
    .kpi-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-top: 4px solid var(--plum);
      border-radius: 12px;
      padding: 14px 16px;
      box-shadow: 0 2px 6px rgba(30,27,36,0.03);
    }
    .kpi-card.teal { border-top-color: var(--teal); }
    .kpi-card.amber { border-top-color: var(--amber); }
    .kpi-card.rose { border-top-color: var(--rose); }
    .kpi-label {
      font-size: 0.78rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      color: var(--muted);
    }
    .kpi-value {
      font-size: 1.75rem;
      font-weight: 800;
      margin: 4px 0 3px;
      color: var(--ink);
    }
    .kpi-sub {
      font-size: 0.78rem;
      color: var(--muted);
    }

    /* Charts Grid */
    .grid-2 {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 18px;
      margin-bottom: 18px;
    }
    @media (max-width: 960px) {
      .grid-2 { grid-template-columns: 1fr; }
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
      box-shadow: 0 2px 8px rgba(30,27,36,0.03);
    }
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      margin-bottom: 12px;
    }
    .card h2 {
      margin: 0;
      font-size: 1.04rem;
      color: var(--ink);
    }
    .card-subtitle {
      font-size: 0.8rem;
      color: var(--muted);
      margin-top: 2px;
    }
    .pill-toggle {
      display: inline-flex;
      background: #f1edf6;
      border-radius: 8px;
      padding: 3px;
      gap: 2px;
    }
    .pill-toggle button {
      border: none;
      background: transparent;
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--muted);
      cursor: pointer;
    }
    .pill-toggle button.active {
      background: #fff;
      color: var(--plum-dark);
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }

    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      font-size: 0.78rem;
      color: var(--muted);
      margin-bottom: 10px;
    }
    .legend-item {
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .swatch {
      width: 11px;
      height: 11px;
      border-radius: 3px;
      display: inline-block;
    }

    /* Horizontal bars */
    .bar-row {
      margin-bottom: 10px;
    }
    .bar-row-head {
      display: flex;
      justify-content: space-between;
      font-size: 0.83rem;
      margin-bottom: 3px;
    }
    .bar-row-head strong { font-weight: 600; }
    .bar-track {
      height: 18px;
      background: #f1edf6;
      border-radius: 6px;
      overflow: hidden;
      display: flex;
    }
    .bar-fill {
      height: 100%;
      transition: width 0.25s ease;
    }

    /* Funnel */
    .funnel-step {
      display: grid;
      grid-template-columns: 195px 1fr 110px;
      align-items: center;
      gap: 10px;
      margin-bottom: 9px;
      font-size: 0.84rem;
    }
    .funnel-bar-wrap {
      background: #f1edf6;
      border-radius: 6px;
      height: 24px;
      overflow: hidden;
    }
    .funnel-bar {
      height: 100%;
      background: linear-gradient(90deg, var(--plum) 0%, var(--rose) 100%);
      border-radius: 6px;
      display: flex;
      align-items: center;
      padding-left: 8px;
      color: #fff;
      font-size: 0.75rem;
      font-weight: 700;
    }
    .callout {
      margin-top: 10px;
      padding: 9px 12px;
      background: var(--plum-soft);
      border-left: 3px solid var(--plum);
      border-radius: 6px;
      font-size: 0.79rem;
      color: #4a1536;
    }

    /* Tables */
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.83rem;
    }
    th, td {
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }
    th {
      font-size: 0.75rem;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      color: var(--muted);
      background: #faf8fc;
    }
    td.num, th.num { text-align: right; }
    .heat-cell {
      text-align: center !important;
      font-weight: 700;
      border-radius: 6px;
    }

    .full-width { margin-bottom: 18px; }
    svg text { font-family: inherit; }

    @media print {
      body { background: #fff; }
      .header-actions, .filter-bar button { display: none; }
      .container { padding: 8px; }
      .card, .kpi-card { break-inside: avoid; box-shadow: none; }
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>Myna Bolo Digital Platform — Product &amp; Programme Analytics</h1>
        <p>Cleaned dataset: 120 registered users &bull; 1,379 platform events &bull; 450 chatbot interactions (Aug 2026 &ndash; Jan 2027)</p>
      </div>
      <div class="header-actions">
        <button class="btn" onclick="resetFilters()">Reset Filters</button>
        <button class="btn btn-light" onclick="window.print()">Print / Save PDF</button>
      </div>
    </header>

    <section class="filter-bar" aria-label="Dashboard Filters">
      <div class="filter-group">
        <label for="fStartMonth">Activity From (Month)</label>
        <select id="fStartMonth"></select>
      </div>
      <div class="filter-group">
        <label for="fEndMonth">Activity To (Month)</label>
        <select id="fEndMonth"></select>
      </div>
      <div class="filter-group">
        <label for="fState">State</label>
        <select id="fState"></select>
      </div>
      <div class="filter-group">
        <label for="fPlatform">Platform</label>
        <select id="fPlatform"></select>
      </div>
      <div class="filter-group">
        <label for="fChannel">Acquisition Channel</label>
        <select id="fChannel"></select>
      </div>
    </section>

    <section class="kpi-grid" id="kpiGrid"></section>

    <section class="grid-2">
      <div class="card">
        <div class="card-header">
          <div>
            <h2>1. Registered Users &amp; Monthly Active Users (MAU)</h2>
            <div class="card-subtitle">Signups (Aug&ndash;Oct 2026) vs. active users with &ge;1 event per calendar month</div>
          </div>
        </div>
        <div class="legend">
          <span class="legend-item"><span class="swatch" style="background:var(--plum)"></span>New Registered Users</span>
          <span class="legend-item"><span class="swatch" style="background:var(--teal)"></span>Monthly Active Users (MAU)</span>
        </div>
        <div id="chartTimeline"></div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2>2. Users &amp; Events by Dimension</h2>
            <div class="card-subtitle">Reach (unique users) and engagement depth (events/user)</div>
          </div>
          <div class="pill-toggle">
            <button id="btnDimState" class="active" onclick="setDimMode('state')">By State</button>
            <button id="btnDimChannel" onclick="setDimMode('channel')">By Channel</button>
          </div>
        </div>
        <div id="chartDim"></div>
      </div>
    </section>

    <section class="grid-2">
      <div class="card">
        <div class="card-header">
          <div>
            <h2>3. Event Mix by Platform</h2>
            <div class="card-subtitle">Distribution of platform events across Web, Android, and WhatsApp</div>
          </div>
        </div>
        <div class="legend">
          <span class="legend-item"><span class="swatch" style="background:#8b1e63"></span>Web</span>
          <span class="legend-item"><span class="swatch" style="background:#0f766e"></span>Android</span>
          <span class="legend-item"><span class="swatch" style="background:#d97706"></span>WhatsApp</span>
        </div>
        <div id="chartEventMix"></div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2>4. Chatbot Interactions by Topic &amp; Response Status</h2>
            <div class="card-subtitle">Resolution performance across 6 health topics (+1 Unknown)</div>
          </div>
        </div>
        <div class="legend">
          <span class="legend-item"><span class="swatch" style="background:#0f766e"></span>Answered</span>
          <span class="legend-item"><span class="swatch" style="background:#d97706"></span>Escalated</span>
          <span class="legend-item"><span class="swatch" style="background:#dc2626"></span>Unanswered</span>
        </div>
        <div id="chartTopics"></div>
      </div>
    </section>

    <section class="grid-2">
      <div class="card">
        <div class="card-header">
          <div>
            <h2>5. User Journey Funnel</h2>
            <div class="card-subtitle">Denominator: Registered users matching active filters</div>
          </div>
        </div>
        <div id="chartFunnel"></div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2>6. Cohort Retention Heatmap (Calendar Month)</h2>
            <div class="card-subtitle">% of signup cohort with &ge;1 event in Month 0, M+1, M+2, and M+3</div>
          </div>
        </div>
        <div id="chartCohort"></div>
      </div>
    </section>

    <section class="card full-width">
      <div class="card-header">
        <div>
          <h2>KPI Definitions, Formulas &amp; Data Scope</h2>
          <div class="card-subtitle">Explicit numerator, denominator, time period, and cleaning rules applied to all metrics above</div>
        </div>
      </div>
      <table>
        <thead>
          <tr>
            <th>KPI</th>
            <th>Numerator</th>
            <th>Denominator</th>
            <th>Time Period</th>
            <th>Notes &amp; Cleaning Assumptions</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Unique Registered Users</strong></td>
            <td>Count of distinct <code>user_id</code> in <code>users_cleaned</code></td>
            <td>N/A (absolute count)</td>
            <td>Aug 1 &ndash; Oct 28, 2026</td>
            <td>1 duplicate row (<code>U0015</code>) removed; <code>U0008</code> missing state coded as <code>Unknown</code>.</td>
          </tr>
          <tr>
            <td><strong>Monthly Active Users (MAU)</strong></td>
            <td>Distinct <code>user_id</code> with &ge;1 event in calendar month</td>
            <td>N/A (or total registered users for stickiness)</td>
            <td>Aug 2026 &ndash; Jan 2027</td>
            <td>Excludes orphan <code>E00011</code> (<code>U9999</code>) &amp; 1 event with NULL timestamp (<code>E00031</code>).</td>
          </tr>
          <tr>
            <td><strong>Avg Events per User</strong></td>
            <td>Total events in <code>events_cleaned</code></td>
            <td>Registered users in segment</td>
            <td>Aug 2026 &ndash; Jan 2027</td>
            <td>Includes 1 flagged <code>unknown_event</code> (<code>E00021</code>); excludes duplicate <code>E00006</code>.</td>
          </tr>
          <tr>
            <td><strong>Chatbot Adoption Rate</strong></td>
            <td>Users with <code>chatbot_start</code> event (or &ge;1 row in <code>chatbot_interactions</code>)</td>
            <td>Total registered users in segment</td>
            <td>Aug 2026 &ndash; Jan 2027</td>
            <td>Event-based = 75.0% (90/120); table-based = 99.2% (119/120) due to 29-user logging gap.</td>
          </tr>
          <tr>
            <td><strong>Chatbot Answered / Unresolved Rate</strong></td>
            <td>Interactions with <code>response_status = 'Answered'</code> (or <code>Escalated + Unanswered</code>)</td>
            <td>Total interactions in <code>chatbot_interactions_cleaned</code></td>
            <td>Aug 2026 &ndash; Jan 2027</td>
            <td>Duplicate <code>C00041</code> removed; <code>C00026</code> negative message_count set to NULL.</td>
          </tr>
          <tr>
            <td><strong>Cohort Retention (M+n)</strong></td>
            <td>Cohort users with &ge;1 valid-timestamp event in signup month + <em>n</em></td>
            <td>Total registered users in that signup month cohort</td>
            <td>Aug&ndash;Oct 2026 cohorts tracked through Jan 2027</td>
            <td>Calendar-month definition; late-month signups have fewer days in Month 0.</td>
          </tr>
        </tbody>
      </table>
    </section>
  </div>

  <script>
    const RAW_DATA = __DATA_JSON__;

    const ALL_MONTHS = ["2026-08", "2026-09", "2026-10", "2026-11", "2026-12", "2027-01"];
    let dimMode = "state";

    function uniqueSorted(arr) {
      return [...new Set(arr)].sort();
    }

    function populateFilters() {
      const fStart = document.getElementById("fStartMonth");
      const fEnd = document.getElementById("fEndMonth");
      ALL_MONTHS.forEach((m, i) => {
        fStart.add(new Option(m, m, i === 0, i === 0));
        fEnd.add(new Option(m, m, i === ALL_MONTHS.length - 1, i === ALL_MONTHS.length - 1));
      });

      const fillSelect = (id, values) => {
        const el = document.getElementById(id);
        el.add(new Option("All", "ALL", true, true));
        values.forEach(v => el.add(new Option(v, v)));
      };

      fillSelect("fState", uniqueSorted(RAW_DATA.users.map(u => u.state)));
      fillSelect("fPlatform", uniqueSorted(RAW_DATA.users.map(u => u.platform)));
      fillSelect("fChannel", uniqueSorted(RAW_DATA.users.map(u => u.acquisition_channel)));

      ["fStartMonth", "fEndMonth", "fState", "fPlatform", "fChannel"].forEach(id => {
        document.getElementById(id).addEventListener("change", renderAll);
      });
    }

    function resetFilters() {
      document.getElementById("fStartMonth").value = ALL_MONTHS[0];
      document.getElementById("fEndMonth").value = ALL_MONTHS[ALL_MONTHS.length - 1];
      document.getElementById("fState").value = "ALL";
      document.getElementById("fPlatform").value = "ALL";
      document.getElementById("fChannel").value = "ALL";
      renderAll();
    }

    function setDimMode(mode) {
      dimMode = mode;
      document.getElementById("btnDimState").classList.toggle("active", mode === "state");
      document.getElementById("btnDimChannel").classList.toggle("active", mode === "channel");
      renderAll();
    }

    function getFiltered() {
      let startM = document.getElementById("fStartMonth").value;
      let endM = document.getElementById("fEndMonth").value;
      if (startM > endM) { const tmp = startM; startM = endM; endM = tmp; }

      const fState = document.getElementById("fState").value;
      const fPlatform = document.getElementById("fPlatform").value;
      const fChannel = document.getElementById("fChannel").value;

      const users = RAW_DATA.users.filter(u =>
        (fState === "ALL" || u.state === fState) &&
        (fPlatform === "ALL" || u.platform === fPlatform) &&
        (fChannel === "ALL" || u.acquisition_channel === fChannel)
      );
      const userMap = new Map(users.map(u => [u.user_id, u]));

      const events = RAW_DATA.events.filter(e => {
        if (!userMap.has(e.user_id)) return false;
        if (!e.event_timestamp) return true; // keep NULL timestamp event unless user filtered out
        const m = e.event_timestamp.slice(0, 7);
        return m >= startM && m <= endM;
      });

      const chats = RAW_DATA.chats.filter(c => {
        if (!userMap.has(c.user_id)) return false;
        const m = c.interaction_timestamp.slice(0, 7);
        return m >= startM && m <= endM;
      });

      const activeMonths = ALL_MONTHS.filter(m => m >= startM && m <= endM);
      return { users, userMap, events, chats, activeMonths, startM, endM };
    }

    function renderKPIs(data) {
      const nUsers = data.users.length;
      const activeEventUsers = new Set(data.events.map(e => e.user_id)).size;
      const nEvents = data.events.length;
      const avgEvents = nUsers ? (nEvents / nUsers).toFixed(2) : "0.00";

      const chatStartUsers = new Set(data.events.filter(e => e.event_name === "chatbot_start").map(e => e.user_id)).size;
      const chatTableUsers = new Set(data.chats.map(c => c.user_id)).size;
      const chatStartPct = nUsers ? ((100 * chatStartUsers) / nUsers).toFixed(1) : "0.0";
      const chatTablePct = nUsers ? ((100 * chatTableUsers) / nUsers).toFixed(1) : "0.0";

      const nChats = data.chats.length;
      const answered = data.chats.filter(c => c.response_status === "Answered").length;
      const unresolved = nChats - answered;
      const ansPct = nChats ? ((100 * answered) / nChats).toFixed(1) : "0.0";

      // Peak MAU in activeMonths
      let peakMau = 0, peakM = "-";
      data.activeMonths.forEach(m => {
        const cnt = new Set(data.events.filter(e => e.event_timestamp && e.event_timestamp.startsWith(m)).map(e => e.user_id)).size;
        if (cnt > peakMau) { peakMau = cnt; peakM = m; }
      });

      const cards = [
        { cls: "", label: "Registered Users", val: nUsers, sub: `${activeEventUsers} active in selected window` },
        { cls: "teal", label: "Peak Monthly Active Users", val: peakMau, sub: `Peak month: ${peakM} (min &ge;1 event)` },
        { cls: "", label: "Total Platform Events", val: nEvents.toLocaleString(), sub: `${avgEvents} events per registered user` },
        { cls: "rose", label: "Chatbot Adoption", val: `${chatTablePct}%`, sub: `${chatTableUsers}/${nUsers} in chat logs (${chatStartPct}% via start event)` },
        { cls: "amber", label: "Chatbot Answered Rate", val: `${ansPct}%`, sub: `${answered}/${nChats} Answered (${unresolved} Escalated/Unanswered)` },
      ];

      document.getElementById("kpiGrid").innerHTML = cards.map(c => `
        <div class="kpi-card ${c.cls}">
          <div class="kpi-label">${c.label}</div>
          <div class="kpi-value">${c.val}</div>
          <div class="kpi-sub">${c.sub}</div>
        </div>
      `).join("");
    }

    function renderTimeline(data) {
      const months = data.activeMonths;
      if (!months.length) {
        document.getElementById("chartTimeline").innerHTML = "<p>No months selected.</p>";
        return;
      }
      const signupsByM = months.map(m => data.users.filter(u => u.signup_date.startsWith(m)).length);
      const mauByM = months.map(m => new Set(
        data.events.filter(e => e.event_timestamp && e.event_timestamp.startsWith(m)).map(e => e.user_id)
      ).size);

      const maxVal = Math.max(10, ...signupsByM, ...mauByM);
      const W = 580, H = 240, padL = 38, padR = 16, padT = 22, padB = 34;
      const plotW = W - padL - padR, plotH = H - padT - padB;
      const step = plotW / months.length;
      const barW = Math.min(28, step * 0.34);

      let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Registered users and MAU over time">`;
      // Grid lines
      for (let t = 0; t <= 4; t++) {
        const val = Math.round((maxVal * t) / 4);
        const y = padT + plotH - (plotH * t) / 4;
        svg += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#ece7f2" stroke-width="1"/>`;
        svg += `<text x="${padL - 6}" y="${y + 4}" font-size="10" fill="#645d70" text-anchor="end">${val}</text>`;
      }

      const linePts = [];
      months.forEach((m, i) => {
        const cx = padL + step * i + step / 2;
        const sVal = signupsByM[i];
        const mVal = mauByM[i];

        const sH = (sVal / maxVal) * plotH;
        const mH = (mVal / maxVal) * plotH;

        // Signup bar (left)
        svg += `<rect x="${cx - barW - 2}" y="${padT + plotH - sH}" width="${barW}" height="${sH}" rx="4" fill="#8b1e63"/>`;
        if (sVal > 0) {
          svg += `<text x="${cx - barW / 2 - 2}" y="${padT + plotH - sH - 4}" font-size="10" font-weight="700" fill="#8b1e63" text-anchor="middle">${sVal}</text>`;
        }

        // MAU bar (right)
        svg += `<rect x="${cx + 2}" y="${padT + plotH - mH}" width="${barW}" height="${mH}" rx="4" fill="#0f766e"/>`;
        svg += `<text x="${cx + barW / 2 + 2}" y="${padT + plotH - mH - 4}" font-size="10" font-weight="700" fill="#0f766e" text-anchor="middle">${mVal}</text>`;

        linePts.push(`${cx + barW / 2 + 2},${padT + plotH - mH}`);
        svg += `<text x="${cx}" y="${H - 12}" font-size="11" fill="#475569" text-anchor="middle">${m}</text>`;
      });

      svg += `<polyline fill="none" stroke="#0f766e" stroke-width="1.8" stroke-dasharray="3,3" points="${linePts.join(" ")}" opacity="0.65"/>`;
      svg += `</svg>`;
      document.getElementById("chartTimeline").innerHTML = svg;
    }

    function renderDimension(data) {
      const key = dimMode === "state" ? "state" : "acquisition_channel";
      const groups = {};
      data.users.forEach(u => {
        const k = u[key];
        if (!groups[k]) groups[k] = { name: k, users: 0, events: 0 };
        groups[k].users += 1;
      });
      data.events.forEach(e => {
        const u = data.userMap.get(e.user_id);
        if (u && groups[u[key]]) groups[u[key]].events += 1;
      });

      const list = Object.values(groups).sort((a, b) => b.users - a.users);
      const maxUsers = Math.max(1, ...list.map(g => g.users));

      document.getElementById("chartDim").innerHTML = list.map(g => {
        const pctW = (100 * g.users) / maxUsers;
        const avgEv = g.users ? (g.events / g.users).toFixed(2) : "0.00";
        return `
          <div class="bar-row">
            <div class="bar-row-head">
              <strong>${g.name}</strong>
              <span><b>${g.users}</b> users &bull; <b>${g.events}</b> events (${avgEv}/user)</span>
            </div>
            <div class="bar-track">
              <div class="bar-fill" style="width:${pctW}%; background: linear-gradient(90deg, #8b1e63, #d9468f);"></div>
            </div>
          </div>
        `;
      }).join("") || "<p>No data for selected filters.</p>";
    }

    function renderEventMix(data) {
      const platforms = ["Web", "Android", "WhatsApp"];
      const colors = { Web: "#8b1e63", Android: "#0f766e", WhatsApp: "#d97706" };
      const counts = {};
      data.events.forEach(e => {
        if (!counts[e.event_name]) counts[e.event_name] = { name: e.event_name, total: 0, Web: 0, Android: 0, WhatsApp: 0 };
        counts[e.event_name][e.platform] = (counts[e.event_name][e.platform] || 0) + 1;
        counts[e.event_name].total += 1;
      });
      const list = Object.values(counts).sort((a, b) => b.total - a.total);
      const maxTot = Math.max(1, ...list.map(x => x.total));

      document.getElementById("chartEventMix").innerHTML = list.map(item => {
        const segs = platforms.map(p => {
          const w = (100 * item[p]) / maxTot;
          return `<div class="bar-fill" title="${p}: ${item[p]}" style="width:${w}%; background:${colors[p]}"></div>`;
        }).join("");
        return `
          <div class="bar-row">
            <div class="bar-row-head">
              <code>${item.name}</code>
              <span><b>${item.total}</b> (W:${item.Web} / A:${item.Android} / WA:${item.WhatsApp})</span>
            </div>
            <div class="bar-track">${segs}</div>
          </div>
        `;
      }).join("") || "<p>No events match filters.</p>";
    }

    function renderTopics(data) {
      const topics = {};
      data.chats.forEach(c => {
        if (!topics[c.topic]) topics[c.topic] = { name: c.topic, total: 0, Answered: 0, Escalated: 0, Unanswered: 0 };
        topics[c.topic][c.response_status] += 1;
        topics[c.topic].total += 1;
      });
      const list = Object.values(topics).sort((a, b) => b.total - a.total);
      const maxTot = Math.max(1, ...list.map(x => x.total));

      document.getElementById("chartTopics").innerHTML = list.map(t => {
        const ansPct = ((100 * t.Answered) / t.total).toFixed(1);
        const wA = (100 * t.Answered) / maxTot;
        const wE = (100 * t.Escalated) / maxTot;
        const wU = (100 * t.Unanswered) / maxTot;
        return `
          <div class="bar-row">
            <div class="bar-row-head">
              <strong>${t.name}</strong>
              <span><b>${t.total}</b> chats &bull; ${ansPct}% Answered (${t.Escalated} Esc, ${t.Unanswered} Unans)</span>
            </div>
            <div class="bar-track">
              <div class="bar-fill" title="Answered: ${t.Answered}" style="width:${wA}%; background:#0f766e"></div>
              <div class="bar-fill" title="Escalated: ${t.Escalated}" style="width:${wE}%; background:#d97706"></div>
              <div class="bar-fill" title="Unanswered: ${t.Unanswered}" style="width:${wU}%; background:#dc2626"></div>
            </div>
          </div>
        `;
      }).join("") || "<p>No chatbot interactions match filters.</p>";
    }

    function renderFunnel(data) {
      const denom = data.users.length;
      if (!denom) {
        document.getElementById("chartFunnel").innerHTML = "<p>No users match filters.</p>";
        return;
      }
      const usersWithEvent = name => new Set(data.events.filter(e => e.event_name === name).map(e => e.user_id)).size;
      const anyEventUsers = new Set(data.events.map(e => e.user_id)).size;
      const chatTableUsers = new Set(data.chats.map(c => c.user_id)).size;

      const stages = [
        { label: "1. Registered Users", count: denom },
        { label: "2. Any Platform Event", count: anyEventUsers },
        { label: "3. App Open", count: usersWithEvent("app_open") },
        { label: "4. Content View", count: usersWithEvent("content_view") },
        { label: "5. Chatbot Start (event)", count: usersWithEvent("chatbot_start") },
        { label: "6. Service Info View", count: usersWithEvent("service_info_view") },
        { label: "7. Return Visit (event)", count: usersWithEvent("return_visit") },
      ];

      const rowsHtml = stages.map(s => {
        const pct = ((100 * s.count) / denom).toFixed(1);
        return `
          <div class="funnel-step">
            <div><strong>${s.label}</strong></div>
            <div class="funnel-bar-wrap">
              <div class="funnel-bar" style="width:${Math.max(pct, 4)}%">${pct}%</div>
            </div>
            <div style="text-align:right"><b>${s.count}</b> / ${denom}</div>
          </div>
        `;
      }).join("");

      const callout = `
        <div class="callout">
          <strong>Instrumentation Note:</strong> ${usersWithEvent("chatbot_start")} of ${denom} users logged a <code>chatbot_start</code> event,
          whereas <b>${chatTableUsers}</b> of ${denom} (${((100*chatTableUsers)/denom).toFixed(1)}%) appear in <code>chatbot_interactions</code>
          (29 users skipped <code>chatbot_start</code> logging).
        </div>
      `;
      document.getElementById("chartFunnel").innerHTML = rowsHtml + callout;
    }

    function renderCohort(data) {
      const cohorts = ["2026-08", "2026-09", "2026-10"];
      const monthIndex = ym => {
        const [y, m] = ym.split("-").map(Number);
        return y * 12 + m;
      };

      const userMonths = new Map();
      data.events.forEach(e => {
        if (!e.event_timestamp) return;
        const m = e.event_timestamp.slice(0, 7);
        if (!userMonths.has(e.user_id)) userMonths.set(e.user_id, new Set());
        userMonths.get(e.user_id).add(monthIndex(m));
      });

      const heatColor = pct => {
        if (pct === null) return "background:#f8fafc;color:#94a3b8";
        if (pct >= 80) return "background:#0f766e;color:#fff";
        if (pct >= 60) return "background:#14b8a6;color:#fff";
        if (pct >= 40) return "background:#f59e0b;color:#fff";
        return "background:#fee2e2;color:#991b1b";
      };

      const rows = cohorts.map(c => {
        const cUsers = data.users.filter(u => u.signup_date.startsWith(c));
        const cIdx = monthIndex(c);
        if (!cUsers.length) {
          return `<tr><td><strong>${c}</strong></td><td class="num">0</td><td colspan="4" style="text-align:center;color:#94a3b8">No users</td></tr>`;
        }
        const cells = [0, 1, 2, 3].map(offset => {
          const targetIdx = cIdx + offset;
          if (targetIdx > monthIndex("2027-01")) return `<td class="heat-cell" style="${heatColor(null)}">&mdash;</td>`;
          const active = cUsers.filter(u => userMonths.get(u.user_id)?.has(targetIdx)).length;
          const pct = Math.round((100 * active) / cUsers.length);
          return `<td class="heat-cell" style="${heatColor(pct)}">${pct}% <span style="font-weight:400;font-size:0.74rem">(${active})</span></td>`;
        }).join("");
        return `<tr><td><strong>${c}</strong></td><td class="num">${cUsers.length}</td>${cells}</tr>`;
      }).join("");

      document.getElementById("chartCohort").innerHTML = `
        <table>
          <thead>
            <tr>
              <th>Signup Cohort</th>
              <th class="num">Users</th>
              <th style="text-align:center">Month 0</th>
              <th style="text-align:center">Month +1</th>
              <th style="text-align:center">Month +2</th>
              <th style="text-align:center">Month +3</th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
        <div class="callout">
          <strong>Drop-off Pattern:</strong> Only 67.5% (81/120) of users are active in Month 0 (avg 9.1 days to first event).
          Engagement peaks in M+1/M+2 (89%&ndash;97%) before dropping sharply at M+3 (36%&ndash;51%).
        </div>
      `;
    }

    function renderAll() {
      const data = getFiltered();
      renderKPIs(data);
      renderTimeline(data);
      renderDimension(data);
      renderEventMix(data);
      renderTopics(data);
      renderFunnel(data);
      renderCohort(data);
    }

    populateFilters();
    renderAll();
  </script>
</body>
</html>
"""
    html = html.replace("__DATA_JSON__", data_json)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Dashboard written to {OUT_HTML} ({os.path.getsize(OUT_HTML)} bytes)")


if __name__ == "__main__":
    main()
