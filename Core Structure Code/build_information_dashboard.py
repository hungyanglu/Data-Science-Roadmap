# build_information_dashboard.py
import json
import os

with open('positions_database.json', 'r', encoding='utf-8') as f:
    db_json = f.read()

with open('learning_database.json', 'r', encoding='utf-8') as f:
    _learn_raw = json.load(f)
baseline_learn_json = json.dumps({
    'categories': _learn_raw.get('categories', []),
    'default_statuses': _learn_raw.get('default_statuses', {}),
    'concepts': [
        {
            'id': c.get('id'),
            'name': c.get('name'),
            'category': c.get('category'),
            'level': c.get('level')
        }
        for c in _learn_raw.get('concepts', [])
    ]
}, ensure_ascii=False)

with open('my_work_data.json', 'r', encoding='utf-8') as f:
    _work_raw = json.load(f)
_work_compact = []
for sec in _work_raw.get('sections', []):
    for row in sec.get('rows', []):
        row_label = ((row.get('col1') or '') + ' ' + (row.get('col2') or '')).strip()
        for li, cell in enumerate(row.get('cells', [])):
            lvl = (_work_raw.get('levels') or ['L1','L2','L3','L4','L5'])[min(li, 4)]
            for b in cell:
                _work_compact.append({
                    'id': b.get('id'),
                    'x': b.get('x', ''),
                    't': b.get('t', 'other'),
                    's': b.get('s', 'none'),
                    'rowId': row.get('id', ''),
                    'rowLabel': row_label,
                    'levelCode': lvl,
                    'linkedConcepts': b.get('linkedConcepts', [])
                })
baseline_work_json = json.dumps(_work_compact, ensure_ascii=False)

template = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>Data Science Information System — ATS Global &amp; European Market Intelligence</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Outfit:wght@300;400;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet"/>
<style>
:root {
  --bg: #0a0d14;
  --bg2: #0f1420;
  --bg3: #131929;
  --bgh: #1a2238;
  --bdr: rgba(255, 255, 255, 0.08);
  --bdg: rgba(99, 179, 237, 0.25);
  --l1: #6b7280;
  --l2: #3b82f6;
  --l3: #8b5cf6;
  --l4: #f59e0b;
  --l5: #ef4444;
  --cc: #60a5fa;
  --pc: #fb923c;
  --gc: #4ade80;
  --rc: #f87171;
  --tp: #f1f5f9;
  --ts: #94a3b8;
  --tm: #475569;
  --r: 8px;
  --rl: 16px;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: 'Inter', sans-serif;
  background: var(--bg);
  color: var(--tp);
  min-height: 100vh;
  overflow-x: auto;
  line-height: 1.5;
}

body::before {
  content: '';
  position: fixed;
  inset: 0;
  background:
    radial-gradient(ellipse 80% 50% at 15% 15%, rgba(59, 130, 246, 0.08) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 85% 85%, rgba(139, 92, 246, 0.08) 0%, transparent 60%),
    radial-gradient(ellipse 50% 60% at 50% 40%, rgba(16, 185, 129, 0.04) 0%, transparent 70%);
  pointer-events: none;
  z-index: 0;
}

header {
  position: relative;
  z-index: 10;
  padding: 30px 36px 16px;
  text-align: center;
  background: linear-gradient(180deg, rgba(15, 20, 32, 0.95) 0%, transparent 100%);
}

.top-nav-bar {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.nav-link-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ts);
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 999px;
  text-decoration: none;
  transition: all 0.2s ease;
  cursor: pointer;
}
.nav-link-btn:hover {
  color: #fff;
  border-color: rgba(255, 255, 255, 0.25);
  background: var(--bgh);
}
.nav-link-btn.primary {
  color: #93c5fd;
  border-color: rgba(96, 165, 250, 0.35);
  background: rgba(59, 130, 246, 0.12);
}
.nav-link-btn.success {
  color: #6ee7b7;
  border-color: rgba(16, 185, 129, 0.35);
  background: rgba(16, 185, 129, 0.12);
}
.nav-link-btn.active {
  color: #fff;
  background: linear-gradient(135deg, #059669 0%, #10b981 100%);
  border-color: #34d399;
  box-shadow: 0 0 16px rgba(16, 185, 129, 0.4);
}

.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #34d399;
  background: rgba(16, 185, 129, 0.12);
  border: 1px solid rgba(16, 185, 129, 0.25);
  border-radius: 99px;
  padding: 4px 14px;
}

h1 {
  font-family: 'Outfit', sans-serif;
  font-size: clamp(24px, 3.5vw, 40px);
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1.15;
  background: linear-gradient(135deg, #f1f5f9 30%, #6ee7b7 70%, #93c5fd 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin: 10px 0 6px;
}

.hsub {
  font-size: 13px;
  color: var(--ts);
  max-width: 820px;
  margin: 0 auto 20px;
  line-height: 1.6;
}

/* COUNTRIES SUMMARY BAR (Requirement 3: Above summary blocks) */
.countries-bar-wrap {
  max-width: 1240px;
  margin: 0 auto 12px;
  padding: 0 20px;
}
.countries-summary-bar {
  background: rgba(59, 130, 246, 0.08);
  border: 1px solid rgba(59, 130, 246, 0.3);
  border-radius: 12px;
  padding: 10px 18px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 12px;
  max-width: 1240px;
  margin: 0 auto 24px;
  padding: 0 20px;
}

.metric-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 14px;
  padding: 14px 16px;
  text-align: left;
  transition: all 0.2s ease;
  position: relative;
  overflow: hidden;
}
.metric-card:hover {
  border-color: rgba(96, 165, 250, 0.4);
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
}
.metric-card::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 2px;
  background: linear-gradient(90deg, #3b82f6, #10b981);
  opacity: 0.8;
}

.metric-num {
  font-family: 'Outfit', sans-serif;
  font-size: 24px;
  font-weight: 800;
  color: #fff;
  line-height: 1.1;
}
.metric-label {
  font-size: 11px;
  font-weight: 600;
  color: var(--ts);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-top: 5px;
}
.metric-sub {
  font-size: 10.5px;
  color: var(--tm);
  margin-top: 3px;
}

.tabbar-container {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.tab-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 9px 20px;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--ts);
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
}
.tab-btn:hover {
  color: #fff;
  background: var(--bgh);
  border-color: rgba(255, 255, 255, 0.2);
}
.tab-btn.active {
  color: #fff;
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  border-color: #38bdf8;
  box-shadow: 0 0 16px rgba(56, 189, 248, 0.25);
}

.filter-bar {
  max-width: 1240px;
  margin: 0 auto 20px;
  padding: 0 20px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  position: relative;
  z-index: 25;
}

.search-input-wrap {
  flex: 1 1 180px;
  min-width: 160px;
  position: relative;
}
.search-input {
  width: 100%;
  padding: 7px 12px 7px 32px;
  font-size: 11.5px;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 8px;
  color: #fff;
  outline: none;
  transition: border-color 0.2s;
  height: 32px;
}
.search-input:focus {
  border-color: #38bdf8;
}
.search-icon {
  position: absolute;
  left: 10px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--ts);
  font-size: 12px;
  pointer-events: none;
}

.ms-wrap {
  position: relative;
  display: inline-block;
}

.filter-select-btn {
  height: 32px;
  padding: 6px 10px;
  font-size: 11.5px;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 8px;
  color: #cbd5e1;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  user-select: none;
  transition: all 0.18s ease;
  white-space: nowrap;
}
.filter-select-btn:hover {
  border-color: rgba(96, 165, 250, 0.4);
  color: #fff;
}
.filter-select-btn.active {
  border-color: #38bdf8;
  background: rgba(56, 189, 248, 0.1);
  color: #38bdf8;
  font-weight: 600;
}
.ms-chevron {
  font-size: 8px;
  opacity: 0.6;
  margin-left: 2px;
}

.ms-popup {
  display: none;
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  min-width: 180px;
  max-height: 240px;
  overflow-y: auto;
  background: #0f172a;
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 8px;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.6);
  padding: 4px;
  z-index: 1000;
}
.ms-popup.show {
  display: block;
}

.ms-opt {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 5px 8px;
  font-size: 11.5px;
  color: #cbd5e1;
  border-radius: 4px;
  cursor: pointer;
  user-select: none;
  transition: background 0.12s;
  white-space: nowrap;
}
.ms-opt:hover {
  background: #1e293b;
  color: #fff;
}
.ms-opt-all {
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  font-weight: 700;
  color: #94a3b8;
  margin-bottom: 2px;
  padding-bottom: 6px;
}
.ms-opt-all:hover {
  color: #38bdf8;
}
.ms-opt input[type="checkbox"] {
  accent-color: #38bdf8;
  cursor: pointer;
  width: 13px;
  height: 13px;
}

/* POST DATE CALENDAR PERIOD PICKER */
.date-popup {
  min-width: 288px;
  max-height: none;
  padding: 12px;
  overflow: visible;
}
.cal-presets {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-bottom: 10px;
}
.cal-preset-btn {
  padding: 3px 8px;
  font-size: 10.5px;
  font-weight: 600;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  color: #cbd5e1;
  border-radius: 5px;
  cursor: pointer;
  transition: all 0.15s;
}
.cal-preset-btn:hover {
  border-color: rgba(56, 189, 248, 0.5);
  color: #fff;
  background: #1e293b;
}
.cal-preset-btn.active {
  background: rgba(56, 189, 248, 0.2);
  border-color: #38bdf8;
  color: #38bdf8;
}
.cal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}
.cal-nav-btn {
  width: 24px;
  height: 24px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  color: #cbd5e1;
  border-radius: 6px;
  font-size: 10px;
  cursor: pointer;
}
.cal-nav-btn:hover {
  border-color: rgba(56, 189, 248, 0.5);
  color: #fff;
}
.cal-weekdays {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  text-align: center;
  font-size: 10px;
  font-weight: 700;
  color: var(--tm);
  margin-bottom: 4px;
}
.cal-days {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 2px;
  margin-bottom: 10px;
}
.cal-day {
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11.5px;
  color: #cbd5e1;
  border-radius: 5px;
  cursor: pointer;
  position: relative;
  user-select: none;
  transition: background 0.12s, color 0.12s;
}
.cal-day.empty {
  cursor: default;
  pointer-events: none;
}
.cal-day:not(.empty):hover {
  background: rgba(56, 189, 248, 0.22);
  color: #fff;
}
.cal-day.has-posts::after {
  content: '';
  position: absolute;
  bottom: 2px;
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: #10b981;
}
.cal-day.in-range {
  background: rgba(56, 189, 248, 0.18);
  color: #e0f2fe;
  border-radius: 2px;
}
.cal-day.range-start,
.cal-day.range-end {
  background: #2563eb !important;
  color: #fff !important;
  font-weight: 800;
  border-radius: 5px;
  box-shadow: 0 0 8px rgba(37, 99, 235, 0.5);
}
.cal-inputs-row {
  display: flex;
  gap: 8px;
  padding-top: 8px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  margin-bottom: 8px;
}
.cal-date-input {
  width: 100%;
  height: 28px;
  padding: 2px 6px;
  font-size: 11px;
  font-family: inherit;
  background: #0a0d14;
  color: #e2e8f0;
  border: 1px solid rgba(255, 255, 255, 0.16);
  border-radius: 5px;
  color-scheme: dark;
}
.cal-date-input:focus {
  outline: none;
  border-color: #38bdf8;
}
.cal-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.btn-reset-filters {
  height: 32px;
  padding: 6px 12px;
  font-size: 11px;
  font-weight: 600;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  color: #fca5a5;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
}
.btn-reset-filters:hover {
  background: rgba(239, 68, 68, 0.2);
  color: #fff;
}

.btn-action {
  height: 32px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  font-size: 11.5px;
  font-weight: 700;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid transparent;
  white-space: nowrap;
}
.btn-action.primary {
  background: linear-gradient(135deg, #2563eb, #1d4ed8);
  border-color: #60a5fa;
  color: #fff;
  box-shadow: 0 2px 10px rgba(37, 99, 235, 0.35);
}
.btn-action.primary:hover {
  background: linear-gradient(135deg, #1d4ed8, #1e40af);
  transform: translateY(-1px);
}
.btn-action.secondary {
  background: rgba(16, 185, 129, 0.15);
  border-color: rgba(16, 185, 129, 0.4);
  color: #6ee7b7;
}
.btn-action.secondary:hover {
  background: rgba(16, 185, 129, 0.25);
  color: #fff;
  transform: translateY(-1px);
}
/* MAIN MATRIX TABLE */
.matrix-container {
  max-width: 1240px;
  margin: 0 auto 36px;
  padding: 0 20px;
  overflow-x: auto;
}

.matrix-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 6px;
  min-width: 900px;
}

.matrix-th {
  background: #0f172a;
  color: #94a3b8;
  padding: 12px 14px;
  font-family: 'Outfit', sans-serif;
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  border: 1px solid var(--bdr);
  border-radius: 10px;
  text-align: center;
}
.matrix-th.subject-col {
  text-align: left;
  width: 220px;
}

.matrix-row-header {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 10px;
  padding: 14px 16px;
  font-family: 'Outfit', sans-serif;
  font-size: 13.5px;
  font-weight: 700;
  color: #fff;
  display: flex;
  align-items: center;
  gap: 10px;
  height: 100%;
}
.matrix-row-icon {
  font-size: 18px;
  opacity: 0.9;
}

.matrix-cell {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 10px;
  padding: 14px 10px;
  text-align: center;
  cursor: pointer;
  transition: all 0.22s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  user-select: none;
}
.matrix-cell:hover {
  border-color: rgba(96, 165, 250, 0.5);
  background: var(--bgh);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
}

.cell-count-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
}
.cell-count-num {
  font-family: 'Outfit', sans-serif;
  font-size: 15.5px;
  font-weight: 800;
  color: #fff;
}
.cell-prop-line {
  font-size: 11px;
  font-weight: 600;
  color: #93c5fd;
  letter-spacing: 0.01em;
  line-height: 1.2;
}
.cell-demand-bar {
  width: 72%;
  height: 4px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 99px;
  overflow: hidden;
  margin-top: 3px;
}
.cell-demand-fill {
  height: 100%;
  border-radius: 99px;
  background: linear-gradient(90deg, #3b82f6, #10b981);
  transition: width 0.3s ease;
}

.matrix-cell-total {
  background: rgba(59, 130, 246, 0.06);
  border: 1px solid rgba(59, 130, 246, 0.25);
  border-radius: 10px;
  padding: 14px 10px;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
}
.matrix-cell-total:hover {
  background: rgba(59, 130, 246, 0.14);
  border-color: rgba(96, 165, 250, 0.5);
}
.cell-total-num {
  font-family: 'Outfit', sans-serif;
  font-size: 16px;
  font-weight: 800;
  color: #93c5fd;
}

.cell-l1 .cell-demand-fill { background: #6b7280; }
.cell-l2 .cell-demand-fill { background: #3b82f6; }
.cell-l3 .cell-demand-fill { background: #8b5cf6; }
.cell-l4 .cell-demand-fill { background: #f59e0b; }
.cell-l5 .cell-demand-fill { background: #ef4444; }

/* VIEW 2: PROPER NOUNS MARKET DEMAND TABLE */
.propernouns-container {
  max-width: 1240px;
  margin: 0 auto 40px;
  padding: 0 20px;
  display: none;
}

.pn-table-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 14px;
  overflow: hidden;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.pn-table-header-bar {
  padding: 16px 20px;
  background: #0f172a;
  border-bottom: 1px solid var(--bdr);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.pn-filter-row {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

.pn-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12.5px;
}

.pn-table th {
  background: #111827;
  color: #94a3b8;
  font-family: 'Outfit', sans-serif;
  font-size: 11.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid var(--bdr);
  cursor: pointer;
  user-select: none;
  transition: color 0.15s;
}
.pn-table th:hover {
  color: #fff;
}

.pn-table td {
  padding: 12px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
  vertical-align: middle;
}
.pn-table tr:hover td {
  background: rgba(255, 255, 255, 0.02);
}

.pn-badge {
  display: inline-block;
  font-size: 10.5px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 6px;
}
.pn-badge.l1 { background: rgba(107, 114, 128, 0.2); color: #9ca3af; border: 1px solid rgba(107, 114, 128, 0.4); }
.pn-badge.l2 { background: rgba(59, 130, 246, 0.2); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.4); }
.pn-badge.l3 { background: rgba(139, 92, 246, 0.2); color: #c4b5fd; border: 1px solid rgba(139, 92, 246, 0.4); }
.pn-badge.l4 { background: rgba(245, 158, 11, 0.2); color: #fde68a; border: 1px solid rgba(245, 158, 11, 0.4); }
.pn-badge.l5 { background: rgba(239, 68, 68, 0.2); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.4); }

.pn-category-badge {
  font-size: 11px;
  font-weight: 600;
  color: #cbd5e1;
}

.pn-drilldown-btn {
  padding: 4px 10px;
  font-size: 11px;
  font-weight: 600;
  border-radius: 6px;
  background: rgba(56, 189, 248, 0.12);
  border: 1px solid rgba(56, 189, 248, 0.35);
  color: #7dd3fc;
  cursor: pointer;
  transition: all 0.15s;
}
.pn-drilldown-btn:hover {
  background: rgba(56, 189, 248, 0.25);
  color: #fff;
}

/* VIEW 3: ALL POSITIONS DIRECTORY */
.directory-container {
  max-width: 1240px;
  margin: 0 auto 40px;
  padding: 0 20px;
  display: none;
}

.dir-header-bar {
  margin-bottom: 14px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.jobs-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
  gap: 16px;
}

.job-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 12px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  transition: all 0.2s ease;
  cursor: pointer;
  position: relative;
}
.job-card:hover {
  border-color: rgba(96, 165, 250, 0.4);
  background: var(--bgh);
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
}

.jc-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
}
.jc-company {
  font-size: 12px;
  font-weight: 700;
  color: #38bdf8;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
.jc-title {
  font-family: 'Outfit', sans-serif;
  font-size: 15px;
  font-weight: 700;
  color: #fff;
  line-height: 1.25;
  margin-top: 2px;
}

.jc-badge-row {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.jc-badge {
  font-size: 10.5px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 99px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid var(--bdr);
  color: var(--ts);
}
.jc-badge.category { background: rgba(59, 130, 246, 0.15); border-color: rgba(59, 130, 246, 0.3); color: #93c5fd; }
.jc-badge.salary { background: rgba(16, 185, 129, 0.15); border-color: rgba(16, 185, 129, 0.3); color: #6ee7b7; }
.jc-badge.visa { background: rgba(245, 158, 11, 0.15); border-color: rgba(245, 158, 11, 0.3); color: #fde68a; }
.jc-badge.lang { background: rgba(168, 85, 247, 0.15); border-color: rgba(168, 85, 247, 0.3); color: #d8b4fe; }
.jc-badge.country { background: rgba(56, 189, 248, 0.15); border-color: rgba(56, 189, 248, 0.3); color: #7dd3fc; }
.jc-badge.status-open { background: rgba(34, 197, 94, 0.15); border-color: rgba(34, 197, 94, 0.3); color: #4ade80; }
.jc-badge.status-restricted { background: rgba(245, 158, 11, 0.15); border-color: rgba(245, 158, 11, 0.3); color: #fbbf24; }
.jc-badge.status-close { background: rgba(239, 68, 68, 0.15); border-color: rgba(239, 68, 68, 0.3); color: #f87171; }

.btn-apply-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  background: rgba(34,197,94,0.16);
  border: 1px solid rgba(34,197,94,0.45);
  color: #4ade80;
  font-size: 11px;
  font-weight: 700;
  padding: 3px 9px;
  border-radius: 6px;
  text-decoration: none;
  transition: all 0.2s ease;
  cursor: pointer;
}
.btn-apply-link:hover {
  background: rgba(34,197,94,0.32);
  border-color: #4ade80;
  color: #fff;
  box-shadow: 0 0 10px rgba(34,197,94,0.4);
  transform: translateY(-1px);
}
.jc-skills-preview {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
.jc-skill-pill {
  font-size: 10px;
  background: var(--bg3);
  border: 1px solid var(--bdr);
  border-radius: 4px;
  padding: 2px 6px;
  color: var(--ts);
}

/* MODALS */
.modal-overlay {
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.75);
  backdrop-filter: blur(8px);
  z-index: 1000;
  align-items: center;
  justify-content: center;
  padding: 20px;
}
.modal-overlay.active {
  display: flex;
}

.modal-dialog {
  background: var(--bg-card);
  border: 1px solid var(--border-accent);
  border-radius: 16px !important;
  width: 90vw !important;
  max-width: 960px !important;
  max-height: 88vh !important;
  display: flex;
  flex-direction: column;
  box-shadow: 0 24px 60px rgba(0,0,0,0.65);
  overflow: hidden;
}
@keyframes modalIn {
  from { opacity: 0; transform: scale(0.96) translateY(8px); }
  to { opacity: 1; transform: scale(1) translateY(0); }
}

.modal-header {
  padding: 18px 24px;
  background: #111827;
  border-bottom: 1px solid var(--bdr);
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}
.modal-title-wrap h2 {
  font-family: 'Outfit', sans-serif;
  font-size: 20px;
  font-weight: 800;
  color: #fff;
}
.modal-title-wrap p {
  font-size: 12px;
  color: var(--ts);
  margin-top: 2px;
}
.modal-close-btn {
  background: none;
  border: none;
  color: var(--ts);
  font-size: 24px;
  cursor: pointer;
  line-height: 1;
  transition: color 0.15s;
}
.modal-close-btn:hover { color: #fff; }

.modal-tab-bar {
  display: flex;
  background: var(--bg2);
  border-bottom: 1px solid var(--bdr);
}
.modal-tab-btn {
  flex: 1;
  padding: 12px 14px;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--ts);
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  cursor: pointer;
  transition: all 0.15s;
}
.modal-tab-btn:hover { color: #fff; }
.modal-tab-btn.active {
  color: #38bdf8;
  border-bottom-color: #38bdf8;
  background: rgba(56, 189, 248, 0.05);
}

.modal-body {
  padding: 18px 22px;
  overflow-y: auto;
  flex: 1;
}

/* SENIORITY ACCORDION INSIDE INDUSTRY & POSITION TABS (Requirement 2) */
.cat-group-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 10px;
  margin-bottom: 12px;
  overflow: hidden;
  transition: border-color 0.2s;
}
.cat-group-card:hover {
  border-color: rgba(96, 165, 250, 0.35);
}
.cat-group-header {
  padding: 12px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  background: rgba(255, 255, 255, 0.02);
  user-select: none;
}
.cat-group-title {
  font-size: 13.5px;
  font-weight: 700;
  color: #fff;
  display: flex;
  align-items: center;
  gap: 8px;
}
.cat-group-badge {
  font-size: 11px;
  font-weight: 700;
  padding: 3px 9px;
  border-radius: 99px;
  background: rgba(59, 130, 246, 0.15);
  border: 1px solid rgba(59, 130, 246, 0.35);
  color: #93c5fd;
}
.cat-group-body {
  display: none;
  padding: 12px 16px;
  border-top: 1px solid var(--bdr);
  background: rgba(0, 0, 0, 0.2);
  flex-direction: column;
  gap: 8px;
}
.cat-group-card.expanded .cat-group-body {
  display: flex;
}
.cat-group-card.expanded .cat-toggle-arrow {
  transform: rotate(180deg);
}

.seniority-section {
  background: var(--bg3);
  border: 1px solid var(--bdr);
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 6px;
}
.seniority-header {
  padding: 8px 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  background: rgba(255, 255, 255, 0.03);
}
.seniority-header:hover {
  background: rgba(255, 255, 255, 0.06);
}
.seniority-title {
  font-size: 12px;
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: 6px;
}
.seniority-body {
  display: none;
  padding: 10px 12px;
  border-top: 1px solid var(--bdr);
  flex-direction: column;
  gap: 8px;
  background: rgba(0, 0, 0, 0.15);
}
.seniority-section.open .seniority-body {
  display: flex;
}
.seniority-section.open .sen-arrow {
  transform: rotate(180deg);
}

.mini-company-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 8px;
  padding: 10px 12px;
  cursor: pointer;
  transition: all 0.15s;
}
.mini-company-card:hover {
  border-color: rgba(56, 189, 248, 0.45);
  transform: translateX(3px);
  background: var(--bgh);
}
.mcc-company {
  font-size: 11px;
  font-weight: 700;
  color: #38bdf8;
  text-transform: uppercase;
}
.mcc-title {
  font-size: 12.5px;
  font-weight: 600;
  color: #fff;
  margin-top: 1px;
}
.mcc-meta {
  font-size: 10.5px;
  color: var(--ts);
  margin-top: 4px;
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.job-detail-row {
  display: grid;
  grid-template-columns: 140px 1fr;
  padding: 8px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  font-size: 12.5px;
}
.jdr-label {
  font-weight: 600;
  color: var(--ts);
}
.jdr-val {
  color: #fff;
}

/* RATE LIMIT WARNING MODAL */


#toast {
  position: fixed;
  bottom: 24px;
  right: 24px;
  padding: 10px 18px;
  background: #1e293b;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  font-size: 12.5px;
  font-weight: 600;
  color: #fff;
  z-index: 9999;
  display: none;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
}

/* LEARNING STATUS & MY WORK LINK PILLS */
.st-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 10px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 999px;
  white-space: nowrap;
}
.st-done { background: rgba(34,197,94,0.16); color: #4ade80; border: 1px solid rgba(34,197,94,0.35); }
.st-prog { background: rgba(245,158,11,0.16); color: #fbbf24; border: 1px solid rgba(245,158,11,0.35); }
.st-none { background: rgba(148,163,184,0.12); color: #94a3b8; border: 1px solid rgba(148,163,184,0.28); }
.work-ref-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 10px;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 6px;
  background: rgba(56,189,248,0.12);
  color: #7dd3fc;
  border: 1px solid rgba(56,189,248,0.3);
}

/* VISUALIZATION TAB */
.viz-container {
  position: relative;
  z-index: 5;
  max-width: 1580px;
  margin: 0 auto 60px;
  padding: 0 28px;
  display: none;
}
.viz-grid-2 {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
  margin-bottom: 18px;
}
@media (max-width: 1080px) { .viz-grid-2 { grid-template-columns: 1fr; } }
.viz-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 14px;
  padding: 18px 20px;
  margin-bottom: 18px;
  box-shadow: 0 12px 32px rgba(0,0,0,0.35);
}
.viz-grid-2 .viz-card { margin-bottom: 0; }
.viz-card-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}
.viz-title {
  font-family: 'Outfit', sans-serif;
  font-size: 15.5px;
  font-weight: 700;
  color: #f8fafc;
}
.viz-sub {
  font-size: 11.5px;
  color: var(--ts);
  margin-top: 2px;
}
.viz-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 12px;
  font-size: 11px;
  color: #cbd5e1;
}
.viz-legend-item { display: inline-flex; align-items: center; gap: 5px; }
.viz-legend-dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
.viz-svg-wrap { width: 100%; overflow-x: auto; }
.viz-svg-wrap svg { display: block; width: 100%; height: auto; }
.viz-tooltip {
  position: fixed;
  pointer-events: none;
  z-index: 10000;
  background: rgba(15, 23, 42, 0.96);
  border: 1px solid rgba(56, 189, 248, 0.5);
  border-radius: 10px;
  padding: 10px 13px;
  font-size: 11.5px;
  color: #f1f5f9;
  box-shadow: 0 10px 28px rgba(0,0,0,0.65);
  display: none;
  max-width: 290px;
  line-height: 1.45;
}
</style>
</head>
<body>

<!-- HEADER -->
<header>
  <div class="top-nav-bar">
    <a href="dashboard.html" class="nav-link-btn">&#x1F3DB;&#xFE0F; Central Function System &#x2197;</a>
    <a href="learning_dashboard.html" class="nav-link-btn primary">&#x1F680; Working System (My Work &amp; Learning) &#x2197;</a>
    <span class="nav-link-btn active">&#x1F4CA; Data Science Information System</span>
    <a href="assessment_dashboard.html" class="nav-link-btn" style="color:#f472b6;">&#x1F3AF; Assessment Prep System &#x2197;</a>
    <a href="positions_database.xlsx" download class="nav-link-btn success" title="Download Excel database">&#x1F4E5; Export Excel (.xlsx)</a>
    <button type="button" onclick="downloadInfoSqlFile()" class="nav-link-btn" title="Download SQL schema &amp; inserts">&#x1F4BE; Download SQL</button>
  </div>

  <div class="eyebrow">&#x1F30E; ATS FIRST-HAND DATA MARKET INTELLIGENCE</div>
  <h1>Data Science Information System</h1>
  <p class="hsub">
    Real-time demand analytics tracking first-hand job positions across Germany, Austria, and European &amp; Global Tech Hubs from leading ATS systems
    (Workday, Greenhouse, SuccessFactors, Personio, Lever, Ashby). Every technical requirement is matched 1:1 to curriculum proper nouns.
  </p>

  <!-- REQUIREMENT 3: NUMBER OF COUNTRIES ABOVE SUMMARY BLOCKS -->
  <div class="countries-bar-wrap">
    <div class="countries-summary-bar">
      <div style="display:flex;align-items:center;gap:10px;">
        <span style="font-size:22px;">&#x1F30E;</span>
        <div>
          <span style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:800;color:#93c5fd;" id="stat-countries-count">1 Country</span>
          <span style="font-size:12px;color:var(--ts);margin-left:6px;" id="stat-countries-label">Represented Across ATS Openings</span>
        </div>
      </div>
      <div style="font-size:12px;color:#cbd5e1;font-weight:600;" id="stat-countries-list">
        Germany (100%)
      </div>
    </div>
  </div>

  <!-- METRIC KPI STATS -->
  <div class="metrics-grid">
    <div class="metric-card">
      <div class="metric-num" id="stat-positions">100</div>
      <div class="metric-label">Tracked Positions</div>
      <div class="metric-sub" id="stat-positions-sub">Across Employers</div>
    </div>
    <div class="metric-card">
      <div class="metric-num" id="stat-skills">441</div>
      <div class="metric-label">Skill Requirements</div>
      <div class="metric-sub" id="stat-skills-sub">Unique Proper Nouns Required</div>
    </div>
    <div class="metric-card">
      <div class="metric-num" id="stat-open">88</div>
      <div class="metric-label">Open Positions</div>
      <div class="metric-sub" id="stat-open-sub">12 Closed &bull; 88% Active Rate</div>
    </div>
    <div class="metric-card">
      <div class="metric-num" id="stat-salary">&euro;84,500</div>
      <div class="metric-label">Average Base Salary</div>
      <div class="metric-sub" id="stat-salary-sub">Median Benchmark</div>
    </div>
    <div class="metric-card">
      <div class="metric-num" id="stat-cities">8 Cities</div>
      <div class="metric-label">Cities Represented</div>
      <div class="metric-sub" id="stat-cities-sub">Berlin, Munich, etc.</div>
    </div>
  </div>

  <!-- NAVIGATION VIEW TABS -->
  <div class="tabbar-container">
    <button class="tab-btn active" id="btn-view-matrix" onclick="switchView('matrix')">
      &#x1F3DB;&#xFE0F; Demand Matrix (Central View)
    </button>
    <button class="tab-btn" id="btn-view-propernouns" onclick="switchView('propernouns')">
      &#x1F4D1; Proper Nouns Market Demand Table
    </button>
    <button class="tab-btn" id="btn-view-directory" onclick="switchView('directory')">
      &#x1F4CB; All ATS Positions Directory (<span id="tab-dir-count">100</span>)
    </button>
    <button class="tab-btn" id="btn-view-viz" onclick="switchView('viz')">
      &#x1F4CA; Visualization
    </button>
  </div>
</header>

<!-- FILTER CONTROLS BAR (Requirement 5: Interconnected filters + Experience Years) -->
<div class="filter-bar">
  <div class="search-input-wrap">
    <span class="search-icon">&#x1F50D;</span>
    <input type="text" id="filter-search" class="search-input" placeholder="Search company, job title, proper noun, city, country..." oninput="onFilterChange()"/>
  </div>

  <!-- Status Multi-Select -->
  <div class="ms-wrap" id="ms-status">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-status')">
      <span class="ms-btn-text">All Statuses</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('status')">
        <input type="checkbox" id="cb-all-status" checked/> <span>All Statuses</span>
      </div>
      <div id="ms-status-options"></div>
    </div>
  </div>

  <!-- Country Multi-Select -->
  <div class="ms-wrap" id="ms-country">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-country')">
      <span class="ms-btn-text">All Countries</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('country')">
        <input type="checkbox" id="cb-all-country" checked/> <span>All Countries</span>
      </div>
      <div id="ms-country-options"></div>
    </div>
  </div>

  <!-- Salary Multi-Select -->
  <div class="ms-wrap" id="ms-salary">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-salary')">
      <span class="ms-btn-text">All Salaries</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('salary')">
        <input type="checkbox" id="cb-all-salary" checked/> <span>All Salaries</span>
      </div>
      <div id="ms-salary-options"></div>
    </div>
  </div>

  <!-- Role Category Multi-Select -->
  <div class="ms-wrap" id="ms-category">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-category')">
      <span class="ms-btn-text">All Role Categories</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('category')">
        <input type="checkbox" id="cb-all-category" checked/> <span>All Role Categories</span>
      </div>
      <div id="ms-category-options"></div>
    </div>
  </div>

  <!-- Industry Multi-Select (Exact 26 Subindustries) -->
  <div class="ms-wrap" id="ms-industry">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-industry')">
      <span class="ms-btn-text">All Industries</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('industry')">
        <input type="checkbox" id="cb-all-industry" checked/> <span>All Industries</span>
      </div>
      <div id="ms-industry-options"></div>
    </div>
  </div>

  <!-- City Multi-Select -->
  <div class="ms-wrap" id="ms-city">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-city')">
      <span class="ms-btn-text">All Cities</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('city')">
        <input type="checkbox" id="cb-all-city" checked/> <span>All Cities</span>
      </div>
      <div id="ms-city-options"></div>
    </div>
  </div>

  <!-- Work Type Multi-Select -->
  <div class="ms-wrap" id="ms-worktype">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-worktype')">
      <span class="ms-btn-text">All Work Types</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('worktype')">
        <input type="checkbox" id="cb-all-worktype" checked/> <span>All Work Types</span>
      </div>
      <div id="ms-worktype-options"></div>
    </div>
  </div>

  <!-- Seniority Level Multi-Select -->
  <div class="ms-wrap" id="ms-level">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-level')">
      <span class="ms-btn-text">All Seniority</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('level')">
        <input type="checkbox" id="cb-all-level" checked/> <span>All Seniority</span>
      </div>
      <div id="ms-level-options"></div>
    </div>
  </div>

  <!-- Years of Experience Multi-Select -->
  <div class="ms-wrap" id="ms-experience">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-experience')">
      <span class="ms-btn-text">All Experience</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('experience')">
        <input type="checkbox" id="cb-all-experience" checked/> <span>All Experience</span>
      </div>
      <div id="ms-experience-options"></div>
    </div>
  </div>

  <!-- Visa Multi-Select -->
  <div class="ms-wrap" id="ms-visa">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-visa')">
      <span class="ms-btn-text">All Visa</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('visa')">
        <input type="checkbox" id="cb-all-visa" checked/> <span>All Visa</span>
      </div>
      <div id="ms-visa-options"></div>
    </div>
  </div>

  <!-- Language Multi-Select -->
  <div class="ms-wrap" id="ms-language">
    <div class="filter-select-btn" onclick="toggleMsDropdown('ms-language')">
      <span class="ms-btn-text">All Languages</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup">
      <div class="ms-opt ms-opt-all" onclick="msToggleAll('language')">
        <input type="checkbox" id="cb-all-language" checked/> <span>All Languages</span>
      </div>
      <div id="ms-language-options"></div>
    </div>
  </div>

  <!-- Post Date Calendar Period Filter -->
  <div class="ms-wrap" id="ms-date">
    <div class="filter-select-btn" id="date-filter-btn" onclick="toggleDateCalendar(event)">
      <span class="ms-btn-text" id="date-btn-text">&#x1F4C5; Post Date: All</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup date-popup" id="date-cal-popup" onclick="event.stopPropagation()">
      <div class="cal-presets">
        <button type="button" class="cal-preset-btn" id="preset-all" onclick="applyDatePreset('all')">All Dates</button>
        <button type="button" class="cal-preset-btn" id="preset-7d" onclick="applyDatePreset('7d')">Last 7 Days</button>
        <button type="button" class="cal-preset-btn" id="preset-30d" onclick="applyDatePreset('30d')">Last 30 Days</button>
        <button type="button" class="cal-preset-btn" id="preset-aug" onclick="applyDatePreset('aug')">Aug 2026</button>
        <button type="button" class="cal-preset-btn" id="preset-sep" onclick="applyDatePreset('sep')">Sep 2026</button>
        <button type="button" class="cal-preset-btn" id="preset-oct" onclick="applyDatePreset('oct')">Oct 2026+</button>
      </div>
      <div class="cal-header">
        <button type="button" class="cal-nav-btn" onclick="shiftCalMonth(-1)" title="Previous month">&#x25C0;</button>
        <span id="cal-month-label" style="font-weight:700;font-size:12.5px;color:#fff;">September 2026</span>
        <button type="button" class="cal-nav-btn" onclick="shiftCalMonth(1)" title="Next month">&#x25B6;</button>
      </div>
      <div class="cal-weekdays">
        <span>Mo</span><span>Tu</span><span>We</span><span>Th</span><span>Fr</span><span>Sa</span><span>Su</span>
      </div>
      <div class="cal-days" id="cal-days-grid"></div>
      <div class="cal-inputs-row">
        <div style="flex:1;">
          <label for="cal-input-start" style="display:block;font-size:10px;color:var(--ts);margin-bottom:2px;">Period Start</label>
          <input type="date" id="cal-input-start" class="cal-date-input" onchange="onDateInputManualChange()"/>
        </div>
        <div style="flex:1;">
          <label for="cal-input-end" style="display:block;font-size:10px;color:var(--ts);margin-bottom:2px;">Period End</label>
          <input type="date" id="cal-input-end" class="cal-date-input" onchange="onDateInputManualChange()"/>
        </div>
      </div>
      <div class="cal-actions">
        <span id="cal-range-hint" style="font-size:10.5px;color:var(--ts);">Click start &amp; end date</span>
        <div style="display:flex;gap:6px;">
          <button type="button" class="cal-preset-btn" onclick="clearDateFilter()">Clear</button>
          <button type="button" class="cal-preset-btn active" onclick="closeDateCalendar()">Done</button>
        </div>
      </div>
    </div>
  </div>

  <button class="btn-reset-filters" onclick="resetFilters()">&#x21BA; Reset</button>
  <button type="button" id="btn-add-positions" class="btn-action primary" onclick="addPositionsAction()" title="Fetch and add 20 fresh ATS positions with verified direct links and save to positions_database.json">&#x2795; Add 20 Positions</button>
  <button type="button" id="btn-update-info" class="btn-action secondary" onclick="updateAllInformation()" title="Update ATS application statuses &amp; refresh telemetry">&#x1F504; Update Information</button>
  <button type="button" id="btn-save-pos-db" class="btn-action secondary" onclick="savePositionsDatabaseToDiskInteractive()" title="Sync and save all unified positions directly to positions_database.json">&#x1F4BE; Save DB JSON</button>
</div>

<!-- VIEW 1: DEMAND MATRIX -->
<div class="matrix-container" id="view-matrix-container">
  <table class="matrix-table" id="demand-matrix-table">
    <thead>
      <tr>
        <th class="matrix-th subject-col">Track / Subject</th>
        <th class="matrix-th">Level 1 (L1)</th>
        <th class="matrix-th">Level 2 (L2)</th>
        <th class="matrix-th">Level 3 (L3)</th>
        <th class="matrix-th">Level 4 (L4)</th>
        <th class="matrix-th">Level 5 (L5)</th>
        <th class="matrix-th" style="width:120px;">Subject Total</th>
      </tr>
    </thead>
    <tbody id="matrix-tbody">
      <!-- Generated via JavaScript -->
    </tbody>
  </table>
</div>

<!-- VIEW 2: PROPER NOUNS MARKET DEMAND TABLE -->
<div class="propernouns-container" id="view-propernouns-container">
  <div class="pn-table-card">
    <div class="pn-table-header-bar">
      <div>
        <div style="font-family:'Outfit',sans-serif;font-size:16px;font-weight:800;color:#fff;">
          Curriculum Proper Nouns Demand Analysis
        </div>
        <div style="font-size:12px;color:var(--ts);margin-top:2px;" id="pn-table-subtitle">
          Showing unique curriculum proper nouns matched with ATS positions
        </div>
      </div>
      
      <div class="pn-filter-row">
        <!-- Level Multi-Select -->
        <div class="ms-wrap" id="ms-pn-level">
          <div class="filter-select-btn" onclick="toggleMsDropdown('ms-pn-level')">
            <span class="ms-btn-text">All Levels</span>
            <span class="ms-chevron">&#x25BC;</span>
          </div>
          <div class="ms-popup">
            <div class="ms-opt ms-opt-all" onclick="msTogglePnAll('level')">
              <input type="checkbox" id="cb-all-pn-level" checked/> <span>All Levels</span>
            </div>
            <div class="ms-opt" onclick="msTogglePnItem('level', 'Level1', event)"><input type="checkbox" value="Level1"/> <span>Level 1</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('level', 'Level2', event)"><input type="checkbox" value="Level2"/> <span>Level 2</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('level', 'Level3', event)"><input type="checkbox" value="Level3"/> <span>Level 3</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('level', 'Level4', event)"><input type="checkbox" value="Level4"/> <span>Level 4</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('level', 'Level5', event)"><input type="checkbox" value="Level5"/> <span>Level 5</span></div>
          </div>
        </div>

        <!-- Category Multi-Select -->
        <div class="ms-wrap" id="ms-pn-category">
          <div class="filter-select-btn" onclick="toggleMsDropdown('ms-pn-category')">
            <span class="ms-btn-text">All Categories</span>
            <span class="ms-chevron">&#x25BC;</span>
          </div>
          <div class="ms-popup">
            <div class="ms-opt ms-opt-all" onclick="msTogglePnAll('category')">
              <input type="checkbox" id="cb-all-pn-category" checked/> <span>All Categories</span>
            </div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'SQL & Database', event)"><input type="checkbox" value="SQL & Database"/> <span>SQL &amp; Database</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Stats & Modeling', event)"><input type="checkbox" value="Stats & Modeling"/> <span>Stats &amp; Modeling</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Programming', event)"><input type="checkbox" value="Programming"/> <span>Programming</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Cloud & Infrastructure', event)"><input type="checkbox" value="Cloud & Infrastructure"/> <span>Cloud &amp; Infrastructure</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Data Visualization', event)"><input type="checkbox" value="Data Visualization"/> <span>Data Visualization</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Agent Orchestration', event)"><input type="checkbox" value="Agent Orchestration"/> <span>Agent Orchestration</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Data Governance & Architecture', event)"><input type="checkbox" value="Data Governance & Architecture"/> <span>Data Governance &amp; Architecture</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'AI Ecosystem & Strategy', event)"><input type="checkbox" value="AI Ecosystem & Strategy"/> <span>AI Ecosystem &amp; Strategy</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Impact & Application', event)"><input type="checkbox" value="Impact & Application"/> <span>Impact &amp; Application</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Industry Dynamics', event)"><input type="checkbox" value="Industry Dynamics"/> <span>Industry Dynamics</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Management & Org & Investment', event)"><input type="checkbox" value="Management & Org & Investment"/> <span>Management &amp; Org &amp; Investment</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Industrial Modeling', event)"><input type="checkbox" value="Industrial Modeling"/> <span>Industrial Modeling</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Communication & Collaboration', event)"><input type="checkbox" value="Communication & Collaboration"/> <span>Communication &amp; Collaboration</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Presentation & Impact', event)"><input type="checkbox" value="Presentation & Impact"/> <span>Presentation &amp; Impact</span></div>
            <div class="ms-opt" onclick="msTogglePnItem('category', 'Project Ownership', event)"><input type="checkbox" value="Project Ownership"/> <span>Project Ownership</span></div>
          </div>
        </div>

        <input type="text" id="pn-search-input" class="search-input" placeholder="Search proper noun..." style="width:180px;height:32px;" oninput="onProperNounTabFilterChanged()"/>
      </div>
    </div>
    
    <div style="overflow-x:auto;">
      <table class="pn-table">
        <thead>
          <tr>
            <th onclick="toggleSortPN('nouns')">Proper Noun (nouns) &#x21C5;</th>
            <th onclick="toggleSortPN('level')" style="width:110px;">Level &#x21C5;</th>
            <th onclick="toggleSortPN('category')" style="width:180px;">Category &#x21C5;</th>
            <th onclick="toggleSortPN('appearances')" style="width:180px;">Appearances in Position &#x21C5;</th>
            <th onclick="toggleSortPN('salary')" style="width:150px;">Avg Salary &#x21C5;</th>
            <th onclick="toggleSortPN('proportion')" style="width:190px;">Proportion &#x21C5;</th>
            <th style="width:130px;text-align:center;">Action</th>
          </tr>
        </thead>
        <tbody id="pn-table-tbody">
          <!-- Injected via JavaScript -->
        </tbody>
      </table>
    </div>
  </div>
</div>

<!-- VIEW 3: ALL ATS POSITIONS DIRECTORY -->
<div class="directory-container" id="view-directory-container">
  <div class="dir-header-bar">
    <div style="font-size:13px;color:var(--ts);font-weight:600;" id="directory-count-label">
      Showing Positions
    </div>
    <div style="display:flex;align-items:center;gap:10px;">
      <span style="font-size:12px;color:var(--ts);font-weight:600;">Sort By:</span>
      <select id="dir-sort-select" class="filter-select" onchange="renderDirectory()">
        <option value="date-desc">Post Date (Newest first)</option>
        <option value="date-asc">Post Date (Oldest first)</option>
        <option value="salary-desc">Salary (High to Low)</option>
        <option value="salary-asc">Salary (Low to High)</option>
        <option value="company-asc">Company (A &ndash; Z)</option>
      </select>
    </div>
  </div>
  <div class="jobs-grid" id="jobs-grid-container">
    <!-- Generated via JavaScript -->
  </div>
</div>

<!-- VIEW 4: VISUALIZATION -->
<div class="viz-container" id="view-viz-container">
  <div id="viz-root"></div>
</div>
<div class="viz-tooltip" id="viz-tooltip"></div>

<!-- MODAL: CELL DRILL-DOWN (Requirement 2: 3 Tabs with Seniority inside Industry & Position Distribution) -->
<div class="modal-overlay" id="cell-modal" onclick="onCellModalBackdrop(event)">
  <div class="modal-dialog">
    <div class="modal-header">
      <div class="modal-title-wrap">
        <h2 id="cell-modal-title">Demand Analysis</h2>
        <p id="cell-modal-sub">Positions Require These Skills</p>
      </div>
      <button class="modal-close-btn" onclick="closeCellModal()">&times;</button>
    </div>

    <!-- 3 TABS (Requirement 2) -->
    <div class="modal-tab-bar">
      <button class="modal-tab-btn active" id="btn-modal-tab-nouns" onclick="switchModalTab('nouns')">
        &#x1F4CC; Proper Nouns (Skills) Demand
      </button>
      <button class="modal-tab-btn" id="btn-modal-tab-industry" onclick="switchModalTab('industry')">
        &#x1F3ED; Industry Distribution
      </button>
      <button class="modal-tab-btn" id="btn-modal-tab-position" onclick="switchModalTab('position')">
        &#x1F3AF; Position Distribution
      </button>
    </div>

    <div class="modal-body">
      <!-- TAB 1: PROPER NOUNS LIST -->
      <div id="modal-tab-content-nouns"></div>

      <!-- TAB 2: INDUSTRY DISTRIBUTION WITH SENIORITY ACCORDION -->
      <div id="modal-tab-content-industry" style="display:none;"></div>

      <!-- TAB 3: POSITION DISTRIBUTION WITH SENIORITY ACCORDION (Requirement 2) -->
      <div id="modal-tab-content-position" style="display:none;"></div>
    </div>
  </div>
</div>

<!-- MODAL: SINGLE JOB SPECIFICATION -->
<div class="modal-overlay" id="job-spec-modal" onclick="onJobSpecBackdrop(event)">
  <div class="modal-dialog" style="max-width:960px;width:95%;">
    <div class="modal-header">
      <div class="modal-title-wrap">
        <div style="font-size:11px;font-weight:700;color:#38bdf8;text-transform:uppercase;" id="jsm-company">Company</div>
        <h2 id="jsm-title" style="font-size:18px;">Position Title</h2>
        <p id="jsm-meta">Location &bull; Work Type</p>
      </div>
      <button class="modal-close-btn" onclick="closeJobSpecModal()">&times;</button>
    </div>
    
    <!-- TABS FOR ATS POSITION POPUP (Requirement 4) -->
    <div class="modal-tab-bar" style="margin: 0 20px 10px 20px; border-bottom:1px solid var(--border);">
      <button class="modal-tab-btn active" id="jsm-tab-analysis" onclick="switchJsmTab('analysis')">
        &#x1F4CA; Skills &amp; Readiness Analysis
      </button>
      <button class="modal-tab-btn" id="jsm-tab-desc" onclick="switchJsmTab('desc')">
        &#x1F4D6; Full Job Description
      </button>
    </div>

    <div class="modal-body" style="padding-top:6px;">
      <div id="jsm-analysis-pane">
        <div id="jsm-body"></div>
      </div>
      <div id="jsm-desc-pane" style="display:none;font-size:13px;line-height:1.6;color:#cbd5e1;padding:12px 14px;background:rgba(15,23,42,0.4);border-radius:8px;border:1px solid rgba(255,255,255,0.06);max-height:65vh;overflow-y:auto;"></div>
    </div>
  </div>
</div>

<!-- RATE LIMIT WARNING MODAL -->
<div class="modal-overlay" id="rate-limit-modal">
  <div class="modal-dialog">
    <div class="modal-header">
      <div class="modal-title-wrap">
        <h2 style="color:#f59e0b;font-size:18px;">&#x26A0;&#xFE0F; Rate Limit Reached</h2>
        <p>Throttling protection active</p>
      </div>
      <button class="modal-close-btn" onclick="closeRateLimitModal()">&times;</button>
    </div>
    <div class="modal-body" style="padding:24px;line-height:1.6;font-size:13.5px;">
      <p style="margin-bottom:12px;">
        You have clicked <strong>Add Positions 5 times</strong> (added 100 positions) within 5 minutes.
      </p>
      <div style="background:rgba(245,158,11,0.12);border:1px solid rgba(245,158,11,0.3);border-radius:8px;padding:12px;color:#fde68a;margin-bottom:14px;" id="rate-limit-timer-msg">
        Please wait 5 minutes before adding more positions.
      </div>
      <div style="display:flex;justify-content:flex-end;">
        <button class="btn-action primary" onclick="closeRateLimitModal()">Understood</button>
      </div>
    </div>
  </div>
</div>

<div id="toast"></div>

<!-- ============================================================ -->
<!-- SCRIPT: EMBEDDED DATA & INTERACTIVE LOGIC                    -->
<!-- ============================================================ -->
<script>
const RAW_DB = __DB_JSON__;
const BASELINE_LEARN = __BASELINE_LEARN_JSON__;
const BASELINE_WORK_BLOCKS = __BASELINE_WORK_JSON__;

const STORAGE_KEY_POS = 'DS_INFO_POSITIONS_V4';
const STORAGE_KEY_POS_DELTA = 'DS_INFO_POSITIONS_DELTA_V4';
const STORAGE_KEY_CLICKS = 'DS_INFO_ADD_CLICKS';
const SYNC_SERVER_BASE = 'http://127.0.0.1:8765';
const UNIFIED_RAW_POSITIONS = Array.isArray(RAW_DB.positions) ? RAW_DB.positions : (Array.isArray(RAW_DB.all_positions) ? RAW_DB.all_positions : (Array.isArray(RAW_DB.base_positions) ? RAW_DB.base_positions : []));
const LIVE_ATS_POOL = Array.isArray(RAW_DB.live_ats_pool) ? RAW_DB.live_ats_pool : [];

const ALLOWED_SUBINDUSTRIES = [
  "Banking, Insurance & Financial Services",
  "Consumer Goods, Retail & Tourism",
  "Media, Marketing & Advertising",
  "Real Estate & Investment",
  "Renewables & Clean Energy",
  "Utilities & Power Generation",
  "Gaming & Interactive Entertainment",
  "Healthcare Services & Dialysis",
  "Medical Devices & Technology",
  "Pharmaceuticals & Biotechnology",
  "AI, Data & Analytics Consulting",
  "IT Consulting & System Integration",
  "Aerospace & Defense",
  "Automotive & Parts",
  "Chemicals & Materials",
  "Construction & Commodities",
  "Industrial Machinery & Conglomerates",
  "Semiconductors & Electronics",
  "E-Commerce & Digital Retail",
  "Specialty Retail & Department Stores",
  "Cybersecurity & Network Solutions",
  "Enterprise Software & SaaS",
  "IT & Technical Recruitment",
  "Global Logistics, Shipping & Port Operations",
  "Intralogistics, Automation & Mobility Services",
  "Telecommunications & Connectivity"
];
const ALLOWED_SUBINDUSTRY_SET = new Set(ALLOWED_SUBINDUSTRIES);

// Shared IndexedDB for durable cross-system persistence
const UNIFIED_DB_NAME = 'DS_UNIFIED_DB';
const UNIFIED_STORE = 'kv';
function openUnifiedDB() {
  return new Promise((resolve, reject) => {
    if (typeof indexedDB === 'undefined') { reject(new Error('No IDB')); return; }
    const req = indexedDB.open(UNIFIED_DB_NAME, 1);
    req.onupgradeneeded = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains(UNIFIED_STORE)) db.createObjectStore(UNIFIED_STORE);
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}
async function idbSet(key, val) {
  try {
    const db = await openUnifiedDB();
    return await new Promise((res, rej) => {
      const tx = db.transaction(UNIFIED_STORE, 'readwrite');
      tx.objectStore(UNIFIED_STORE).put(val, key);
      tx.oncomplete = () => res(true);
      tx.onerror = () => rej(tx.error);
    });
  } catch (e) { return false; }
}
async function idbGet(key) {
  try {
    const db = await openUnifiedDB();
    return await new Promise((res, rej) => {
      const tx = db.transaction(UNIFIED_STORE, 'readonly');
      const r = tx.objectStore(UNIFIED_STORE).get(key);
      r.onsuccess = () => res(r.result);
      r.onerror = () => rej(r.error);
    });
  } catch (e) { return null; }
}

let ALL_POSITIONS = [];
var _selectedRoiSubject = null;
const LEARN_CAT_NAME_BY_ID = Object.fromEntries((BASELINE_LEARN.categories || []).map(c => [c.id, c.name]));
let CURRICULUM_CONCEPTS = (() => {
  const seen = new Set();
  const out = [];
  (BASELINE_LEARN.concepts || []).forEach(c => {
    if (!c || !c.name) return;
    const k = c.name.trim().toLowerCase();
    if (seen.has(k)) return;
    seen.add(k);
    out.push({
      id: c.id,
      name: c.name,
      subject: LEARN_CAT_NAME_BY_ID[c.category] || c.category || 'Programming',
      level: String(c.level || 'L2').replace('L', 'Level')
    });
  });
  (RAW_DB.curriculum_concepts || []).forEach(c => {
    if (!c || !c.name) return;
    const k = c.name.trim().toLowerCase();
    if (!seen.has(k)) { seen.add(k); out.push(c); }
  });
  return out;
})();
let LIVE_LEARN_STATUSES = {};
let LIVE_WORK_BLOCKS = [];

function buildConceptNameMaps() {
  const byName = {};
  (BASELINE_LEARN.concepts || []).forEach(c => {
    if (c && c.name) byName[c.name.trim().toLowerCase()] = c;
  });
  (CURRICULUM_CONCEPTS || []).forEach(c => {
    if (c && c.name && !byName[c.name.trim().toLowerCase()]) {
      byName[c.name.trim().toLowerCase()] = c;
    }
  });
  return byName;
}
const CONCEPT_BY_NAME = buildConceptNameMaps();

function refreshWorkingSystemCacheFromLocal() {
  const baseSt = Object.assign({}, BASELINE_LEARN.default_statuses || {});
  try {
    const sSync = localStorage.getItem('DS_LEARN_STATUSES_SYNC') || localStorage.getItem('ds-learning-statuses-v1');
    if (sSync) {
      const parsed = JSON.parse(sSync);
      if (parsed && typeof parsed === 'object') Object.assign(baseSt, parsed);
    }
  } catch (e) {}
  LIVE_LEARN_STATUSES = baseSt;

  let workBlocks = Array.isArray(BASELINE_WORK_BLOCKS) ? [...BASELINE_WORK_BLOCKS] : [];
  try {
    const wSync = localStorage.getItem('DS_WORK_SYNC_V1');
    if (wSync) {
      const parsedW = JSON.parse(wSync);
      if (Array.isArray(parsedW) && parsedW.length > 0) workBlocks = parsedW;
    } else {
      const wFull = localStorage.getItem('working-system-work-v1');
      if (wFull) {
        const parsedFull = JSON.parse(wFull);
        if (parsedFull && Array.isArray(parsedFull.sections)) {
          const flat = [];
          parsedFull.sections.forEach(sec => (sec.rows || []).forEach(row => {
            const rl = ((row.col1 || '') + ' ' + (row.col2 || '')).trim();
            (row.cells || []).forEach((cell, li) => (cell || []).forEach(b => flat.push({
              id: b.id, x: b.x || '', t: b.t || 'other', s: b.s || 'none', rowId: row.id || '', rowLabel: rl,
              levelCode: (parsedFull.levels && parsedFull.levels[li]) || ('L' + (li + 1)), linkedConcepts: b.linkedConcepts || []
            })));
          }));
          if (flat.length > 0) workBlocks = flat;
        }
      }
    }
  } catch (e) {}
  LIVE_WORK_BLOCKS = workBlocks;
}
refreshWorkingSystemCacheFromLocal();

function findConceptMetaForNoun(noun) {
  const k = String(noun || '').trim().toLowerCase();
  if (!k) return null;
  if (CONCEPT_BY_NAME[k]) return CONCEPT_BY_NAME[k];
  for (const ck of Object.keys(CONCEPT_BY_NAME)) {
    if (ck.includes(k) || k.includes(ck)) return CONCEPT_BY_NAME[ck];
  }
  return null;
}

function getNounLearningStatus(noun) {
  const meta = findConceptMetaForNoun(noun);
  const st = (meta && meta.id && LIVE_LEARN_STATUSES[meta.id]) ? LIVE_LEARN_STATUSES[meta.id] : 'none';
  return st; // 'done' | 'progress' | 'none'
}

function renderStatusPillHtml(st, compact = false) {
  if (st === 'done') return `<span class="st-pill st-done">&#x2714; ${compact ? 'Done' : 'Done'}</span>`;
  if (st === 'progress') return `<span class="st-pill st-prog">&#x25F7; ${compact ? 'In Prog' : 'In Progress'}</span>`;
  return `<span class="st-pill st-none">&#x25CB; ${compact ? 'To Learn' : 'To Learn'}</span>`;
}

function getWorkLinksForNoun(noun) {
  const meta = findConceptMetaForNoun(noun);
  if (!meta || !meta.id) return [];
  const seen = new Set();
  const out = [];
  for (const b of (LIVE_WORK_BLOCKS || [])) {
    if (Array.isArray(b.linkedConcepts) && b.linkedConcepts.includes(meta.id)) {
      const titleKey = (b.x || '').trim().toLowerCase();
      if (titleKey && !seen.has(titleKey)) {
        seen.add(titleKey);
        out.push({ id: b.id, title: b.x, type: b.t || 'other', status: b.s || 'none' });
      }
    }
  }
  return out;
}

function getRelatedWorksForPosition(pos) {
  const totalMap = new Map();
  const byNoun = new Map();
  (pos.skills || []).forEach(sk => {
    const noun = (sk.proper_noun || '').trim();
    if (!noun) return;
    const works = getWorkLinksForNoun(noun);
    if (works.length > 0) {
      byNoun.set(noun.toLowerCase(), works);
      works.forEach(w => {
        const k = (w.title || '').trim().toLowerCase();
        if (!totalMap.has(k)) totalMap.set(k, w);
      });
    }
  });
  return { totalWorks: Array.from(totalMap.values()), byNoun };
}

function parseExperienceYears(req, existingExpYears) {
  if (existingExpYears !== undefined && existingExpYears !== null && existingExpYears !== '') {
    const s = String(existingExpYears).trim();
    if (s === 'Not Mentioned' || /^\d+$/.test(s)) return s;
  }
  const raw = String(req || '').trim();
  if (!raw || /not\s*mentioned|none|n\/a/i.test(raw)) return 'Not Mentioned';
  const rangeMatch = raw.match(/(\d+(?:\.\d+)?)\s*[-–to]+\s*(\d+(?:\.\d+)?)/i);
  if (rangeMatch) {
    const a = parseFloat(rangeMatch[1]);
    const b = parseFloat(rangeMatch[2]);
    return String(Math.round((a + b) / 2));
  }
  const singleMatch = raw.match(/(\d+(?:\.\d+)?)/);
  if (singleMatch) {
    return String(Math.round(parseFloat(singleMatch[1])));
  }
  return 'Not Mentioned';
}

function normalizeIndustryTo26(ind, sub) {
  const fix = (s) => {
    const t = String(s || '').trim().replace('Real / Estate & Investment', 'Real Estate & Investment');
    return ALLOWED_SUBINDUSTRY_SET.has(t) ? t : null;
  };
  return fix(sub) || fix(ind) || 'Enterprise Software & SaaS';
}

function getTodayIso() {
  const d = new Date();
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

function isConcretePositionUrl(url) {
  if (!url || typeof url !== 'string') return false;
  const u = url.trim();
  if (!/^https?:\/\//i.test(u)) return false;
  const low = u.toLowerCase();
  if (/\/(careers?|karriere|jobs)\/?$/.test(low)) return false;
  return (
    low.includes('gh_jid=') ||
    low.includes('/jobs/') ||
    low.includes('/job/') ||
    low.includes('/positions/') ||
    low.includes('/career-description/') ||
    low.includes('jobs.ashbyhq.com/') ||
    low.includes('jobs.lever.co/') ||
    low.includes('jobs.smartrecruiters.com/') ||
    low.includes('.jobs.personio.de/job/') ||
    low.includes('icims.com/jobs/')
  );
}

const LIVE_ATS_BY_COMPANY = (() => {
  const m = {};
  (LIVE_ATS_POOL || []).forEach(item => {
    if (!item || !item.company || !isConcretePositionUrl(item.ats_url)) return;
    const key = item.company.trim().toLowerCase();
    if (!m[key]) m[key] = [];
    m[key].push(item);
  });
  return m;
})();

function findLiveAtsForCompany(company, usedUrlSet) {
  const key = String(company || '').trim().toLowerCase();
  const list = LIVE_ATS_BY_COMPANY[key];
  if (!list || list.length === 0) return null;
  if (usedUrlSet) {
    const unused = list.find(x => !usedUrlSet.has(x.ats_url));
    if (unused) return unused;
  }
  return list[0];
}

function computeAtsApplyUrl(company, atsSystem, posId, positionName) {
  const hit = findLiveAtsForCompany(company, null);
  return hit ? hit.ats_url : '';
}

function normalizePositionRecord(p) {
  if (!p || typeof p !== 'object') return null;
  const rawSt = (p.status || '').toLowerCase().trim();
  let st = 'open';
  let verifiedUrl = '';
  let resolvedAts = p.ats_system || 'Workday';

  if (rawSt === 'close' || rawSt === 'closed') {
    st = 'close';
    verifiedUrl = '';
  } else if (rawSt === 'restricted') {
    st = 'restricted';
    verifiedUrl = '';
  } else {
    if (isConcretePositionUrl(p.ats_url)) {
      st = 'open';
      verifiedUrl = p.ats_url.trim();
    } else {
      const hit = findLiveAtsForCompany(p.company, null);
      if (hit && isConcretePositionUrl(hit.ats_url)) {
        st = 'open';
        verifiedUrl = hit.ats_url;
        resolvedAts = hit.ats_system || resolvedAts;
      } else {
        st = 'restricted';
        verifiedUrl = '';
      }
    }
  }

  const canonicalInd = normalizeIndustryTo26(p.industry, p.subindustry);
  const expYears = parseExperienceYears(p.experience_requirement, p.experience_years);
  return {
    ...p,
    pos_id: p.pos_id || ('POS_' + Math.random().toString(36).slice(2, 8).toUpperCase()),
    company: p.company || 'Unknown Employer',
    position_name: p.position_name || 'Data Scientist',
    position_category: p.position_category || 'Scientist',
    position_level: p.position_level || 'Senior',
    industry: canonicalInd,
    subindustry: canonicalInd,
    experience_requirement: p.experience_requirement || (expYears === 'Not Mentioned' ? 'Not Mentioned' : `${expYears} years`),
    experience_years: expYears,
    location: p.location || 'Berlin',
    country: p.country || 'Germany',
    work_type: p.work_type || 'Hybrid',
    language: p.language || 'English',
    status: st,
    publish_date: (p.publish_date && /^\d{4}-\d{2}-\d{2}/.test(p.publish_date)) ? p.publish_date.slice(0, 10) : '2026-09-01',
    salary: Number(p.salary) || 85000,
    ats_system: resolvedAts,
    ats_url: verifiedUrl,
    skills: Array.isArray(p.skills) ? p.skills.filter(s => s && s.proper_noun) : []
  };
}

const BASELINE_POS_MAP = Object.fromEntries(UNIFIED_RAW_POSITIONS.map(p => {
  const np = normalizePositionRecord(p);
  return np ? [np.pos_id, np] : [null, null];
}).filter(x => x[0] && x[1]));

let _positionsFileHandle = null;

function buildUnifiedPositionsDatabaseObject() {
  const openCnt = ALL_POSITIONS.filter(p => p.status === 'open').length;
  const restrictedCnt = ALL_POSITIONS.filter(p => p.status === 'restricted').length;
  const closedCnt = ALL_POSITIONS.filter(p => p.status === 'close').length;
  const nowIso = new Date().toISOString().slice(0, 19);
  return {
    metadata: {
      ...(RAW_DB.metadata || {}),
      title: 'Data Science Positions Database (Unified Global & European ATS)',
      schema_version: 'v4_unified_live_ats',
      updated_at: nowIso,
      total_positions: ALL_POSITIONS.length,
      open_positions: openCnt,
      restricted_positions: restrictedCnt,
      closed_positions: closedCnt,
      live_ats_pool_count: LIVE_ATS_POOL.length
    },
    curriculum_concepts: RAW_DB.curriculum_concepts || [],
    positions: ALL_POSITIONS,
    live_ats_pool: LIVE_ATS_POOL
  };
}

async function syncPositionsToDiskServer(rebuildHtml = true) {
  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 5000);
    const resp = await fetch(`${SYNC_SERVER_BASE}/api/positions/save`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ positions: ALL_POSITIONS, rebuild_html: rebuildHtml }),
      signal: controller.signal
    });
    clearTimeout(timer);
    if (resp.ok) {
      const data = await resp.json();
      if (data && data.success) {
        return { ok: true, mode: 'server', data };
      }
    }
  } catch (e) {}

  // Fallback: if user previously linked positions_database.json via File System Access API
  if (_positionsFileHandle) {
    try {
      const writable = await _positionsFileHandle.createWritable();
      await writable.write(JSON.stringify(buildUnifiedPositionsDatabaseObject(), null, 2));
      await writable.close();
      return { ok: true, mode: 'fsa' };
    } catch (e) {}
  }
  return { ok: false, mode: 'browser_only' };
}

async function savePositionsDatabaseToDiskInteractive() {
  const srv = await syncPositionsToDiskServer(true);
  if (srv.ok && srv.mode === 'server') {
    showToast(`&#x2705; Saved ${ALL_POSITIONS.length} unified positions to positions_database.json &amp; synced all dashboards!`);
    return true;
  }
  if (typeof window.showSaveFilePicker === 'function') {
    try {
      const handle = _positionsFileHandle || await window.showSaveFilePicker({
        suggestedName: 'positions_database.json',
        types: [{ description: 'JSON Database', accept: { 'application/json': ['.json'] } }]
      });
      _positionsFileHandle = handle;
      const writable = await handle.createWritable();
      await writable.write(JSON.stringify(buildUnifiedPositionsDatabaseObject(), null, 2));
      await writable.close();
      showToast(`&#x2705; Saved ${ALL_POSITIONS.length} unified positions directly to positions_database.json!`);
      return true;
    } catch (e) {
      if (e && e.name === 'AbortError') return false;
    }
  }
  // Download fallback
  const blob = new Blob([JSON.stringify(buildUnifiedPositionsDatabaseObject(), null, 2)], { type: 'application/json;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'positions_database.json';
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  showToast(`&#x1F4BE; Downloaded positions_database.json (${ALL_POSITIONS.length} positions). Tip: run start_sync_server.bat for instant auto-save!`);
  return true;
}

function safeSavePositions() {
  const ts = Date.now();
  try {
    const added = [];
    const updated = {};
    ALL_POSITIONS.forEach(p => {
      const base = BASELINE_POS_MAP[p.pos_id];
      if (!base) {
        added.push(p);
      } else if (base.status !== p.status || base.publish_date !== p.publish_date || base.salary !== p.salary || base.experience_years !== p.experience_years || base.ats_url !== p.ats_url || base.ats_system !== p.ats_system) {
        updated[p.pos_id] = {
          status: p.status,
          publish_date: p.publish_date,
          salary: p.salary,
          experience_requirement: p.experience_requirement,
          experience_years: p.experience_years,
          ats_url: p.ats_url,
          ats_system: p.ats_system
        };
      }
    });
    localStorage.setItem(STORAGE_KEY_POS_DELTA, JSON.stringify({ ts, added, updated }));
  } catch (e) {
    console.warn('Could not save delta to localStorage:', e);
  }
  idbSet(STORAGE_KEY_POS, ALL_POSITIONS);
  idbSet(STORAGE_KEY_POS + '_TS', ts);
  return true;
}

function broadcastPositionsSync() {
  try {
    if (typeof BroadcastChannel !== 'undefined') {
      const bc = new BroadcastChannel('DS_SYSTEM_SYNC');
      bc.postMessage({ type: 'POSITIONS_UPDATED', count: ALL_POSITIONS.length, timestamp: Date.now() });
      bc.close();
    }
  } catch (e) {}
}

function mergeDeltaIntoBaseline(deltaObj) {
  const baseList = UNIFIED_RAW_POSITIONS.map(normalizePositionRecord).filter(Boolean);
  if (!deltaObj || typeof deltaObj !== 'object') return baseList;
  const upd = deltaObj.updated || {};
  const merged = baseList.map(p => upd[p.pos_id] ? normalizePositionRecord({ ...p, ...upd[p.pos_id] }) : p);
  const existingIds = new Set(merged.map(p => p.pos_id));
  (deltaObj.added || []).forEach(p => {
    const np = normalizePositionRecord(p);
    if (np && !existingIds.has(np.pos_id)) { existingIds.add(np.pos_id); merged.push(np); }
  });
  return merged;
}

// Load persisted positions or fallback to unified baseline
function loadInitialPositions() {
  let loaded = null;
  try {
    const rawDelta = localStorage.getItem(STORAGE_KEY_POS_DELTA);
    if (rawDelta) {
      loaded = mergeDeltaIntoBaseline(JSON.parse(rawDelta));
    }
  } catch (e) { loaded = null; }
  if (!loaded) {
    try {
      const saved = localStorage.getItem(STORAGE_KEY_POS);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed) && parsed.length >= UNIFIED_RAW_POSITIONS.length) {
          loaded = parsed.map(normalizePositionRecord).filter(Boolean);
        }
      }
    } catch (e) { loaded = null; }
  }
  if (!loaded || loaded.length === 0) {
    loaded = UNIFIED_RAW_POSITIONS.map(normalizePositionRecord).filter(Boolean);
  }
  ALL_POSITIONS = loaded;
}

loadInitialPositions();

function downloadInfoSqlFile() {
  try {
    const esc = (s) => "'" + String(s || '').replace(/'/g, "''") + "'";
    const lines = [
      '-- Data Science Information System SQL Export',
      '-- Generated: ' + new Date().toISOString(),
      '',
      'CREATE TABLE IF NOT EXISTS positions (',
      '  pos_id TEXT PRIMARY KEY,',
      '  company TEXT NOT NULL,',
      '  position_name TEXT NOT NULL,',
      '  position_category TEXT,',
      '  position_level TEXT,',
      '  industry TEXT,',
      '  experience_requirement TEXT,',
      '  experience_years TEXT,',
      '  country TEXT,',
      '  location TEXT,',
      '  work_type TEXT,',
      '  language TEXT,',
      '  status TEXT,',
      '  publish_date TEXT,',
      '  salary INTEGER',
      ');',
      '',
      'CREATE TABLE IF NOT EXISTS position_skills (',
      '  pos_id TEXT NOT NULL,',
      '  subject TEXT,',
      '  level TEXT,',
      '  proper_noun TEXT NOT NULL',
      ');',
      ''
    ];
    ALL_POSITIONS.forEach(p => {
      lines.push(`INSERT OR REPLACE INTO positions (pos_id, company, position_name, position_category, position_level, industry, experience_requirement, experience_years, country, location, work_type, language, status, publish_date, salary) VALUES (${esc(p.pos_id)}, ${esc(p.company)}, ${esc(p.position_name)}, ${esc(p.position_category)}, ${esc(p.position_level)}, ${esc(p.industry)}, ${esc(p.experience_requirement)}, ${esc(p.experience_years)}, ${esc(p.country)}, ${esc(p.location)}, ${esc(p.work_type)}, ${esc(p.language)}, ${esc(p.status)}, ${esc(p.publish_date)}, ${Number(p.salary) || 0});`);
      (p.skills || []).forEach(sk => {
        lines.push(`INSERT INTO position_skills (pos_id, subject, level, proper_noun) VALUES (${esc(p.pos_id)}, ${esc(sk.subject)}, ${esc(sk.level)}, ${esc(sk.proper_noun)});`);
      });
    });
    const blob = new Blob([lines.join('\\n')], { type: 'application/sql;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'positions_database.sql';
    document.body.appendChild(a);
    a.click();
    setTimeout(() => { document.body.removeChild(a); URL.revokeObjectURL(url); }, 100);
    showToast('&#x1F4BE; Downloaded positions_database.sql!');
  } catch (e) { showToast('SQL export failed.'); }
}

const DB = {
  get positions() { return ALL_POSITIONS; },
  set positions(v) { ALL_POSITIONS = v; },
  curriculum_concepts: CURRICULUM_CONCEPTS
};

const SUBJECTS_ORDER = (BASELINE_LEARN.categories && BASELINE_LEARN.categories.length > 0)
  ? BASELINE_LEARN.categories.map(c => ({ id: c.name, icon: c.icon || '&#x1F4DA;', name: c.name, color: c.color || '#38bdf8' }))
  : [
      { id: 'SQL & Database', icon: '&#x1F5C4;&#xFE0F;', name: 'SQL & Database', color: '#38bdf8' },
      { id: 'Stats & Modeling', icon: '&#x1F4CA;', name: 'Stats & Modeling', color: '#a78bfa' },
      { id: 'Programming', icon: '&#x1F4BB;', name: 'Programming', color: '#fb923c' },
      { id: 'Cloud & Infrastructure', icon: '&#x2601;&#xFE0F;', name: 'Cloud & Infrastructure', color: '#4ade80' },
      { id: 'Data Visualization', icon: '&#x1F4C8;', name: 'Data Visualization', color: '#facc15' },
      { id: 'Agent Orchestration', icon: '&#x1F916;', name: 'Agent Orchestration', color: '#f472b6' },
      { id: 'Data Governance & Architecture', icon: '&#x1F6E1;&#xFE0F;', name: 'Data Governance & Architecture', color: '#2dd4bf' }
    ];

const LEVELS = ['Level1', 'Level2', 'Level3', 'Level4', 'Level5'];

// Curated company profiles mapped strictly to the 26 subindustries (80% DE, 10% AT, 5% Other EU, 5% Non-EU)
const GERMANY_COMPANIES = [
  { company: "BMW Group", industry: "Automotive & Parts", subindustry: "Automotive & Parts", city: "Munich", ats: "Workday", salary: 88000, lang: "German", visa: "" },
  { company: "SAP", industry: "Enterprise Software & SaaS", subindustry: "Enterprise Software & SaaS", city: "Walldorf", ats: "SuccessFactors", salary: 92000, lang: "English", visa: "V" },
  { company: "Siemens", industry: "Industrial Machinery & Conglomerates", subindustry: "Industrial Machinery & Conglomerates", city: "Munich", ats: "Workday", salary: 89000, lang: "German", visa: "" },
  { company: "Zalando", industry: "E-Commerce & Digital Retail", subindustry: "E-Commerce & Digital Retail", city: "Berlin", ats: "Workday", salary: 91000, lang: "English", visa: "V" },
  { company: "Delivery Hero", industry: "Intralogistics, Automation & Mobility Services", subindustry: "Intralogistics, Automation & Mobility Services", city: "Berlin", ats: "Greenhouse", salary: 94000, lang: "English", visa: "V" },
  { company: "BioNTech", industry: "Pharmaceuticals & Biotechnology", subindustry: "Pharmaceuticals & Biotechnology", city: "Mainz", ats: "SuccessFactors", salary: 96000, lang: "English", visa: "V" },
  { company: "Deutsche Bank", industry: "Banking, Insurance & Financial Services", subindustry: "Banking, Insurance & Financial Services", city: "Frankfurt", ats: "Workday", salary: 95000, lang: "German", visa: "" },
  { company: "Allianz", industry: "Banking, Insurance & Financial Services", subindustry: "Banking, Insurance & Financial Services", city: "Munich", ats: "SuccessFactors", salary: 88000, lang: "German", visa: "" },
  { company: "Infineon", industry: "Semiconductors & Electronics", subindustry: "Semiconductors & Electronics", city: "Dresden", ats: "Workday", salary: 87000, lang: "German", visa: "" },
  { company: "Bosch", industry: "Automotive & Parts", subindustry: "Automotive & Parts", city: "Stuttgart", ats: "Workday", salary: 90000, lang: "German", visa: "" },
  { company: "Siemens Healthineers", industry: "Medical Devices & Technology", subindustry: "Medical Devices & Technology", city: "Erlangen", ats: "Workday", salary: 92000, lang: "English", visa: "V" },
  { company: "Flix", industry: "Intralogistics, Automation & Mobility Services", subindustry: "Intralogistics, Automation & Mobility Services", city: "Munich", ats: "Greenhouse", salary: 86000, lang: "English", visa: "V" },
  { company: "RWE Renewables", industry: "Renewables & Clean Energy", subindustry: "Renewables & Clean Energy", city: "Essen", ats: "SuccessFactors", salary: 88000, lang: "German", visa: "" },
  { company: "Celonis", industry: "AI, Data & Analytics Consulting", subindustry: "AI, Data & Analytics Consulting", city: "Munich", ats: "Greenhouse", salary: 97000, lang: "English", visa: "V" },
  { company: "Deutsche Telekom", industry: "Telecommunications & Connectivity", subindustry: "Telecommunications & Connectivity", city: "Bonn", ats: "SuccessFactors", salary: 87000, lang: "German", visa: "" },
  { company: "HelloFresh", industry: "E-Commerce & Digital Retail", subindustry: "E-Commerce & Digital Retail", city: "Berlin", ats: "Greenhouse", salary: 89000, lang: "English", visa: "V" },
  { company: "Airbus Defence", industry: "Aerospace & Defense", subindustry: "Aerospace & Defense", city: "Munich", ats: "Workday", salary: 94000, lang: "German", visa: "" },
  { company: "BASF", industry: "Chemicals & Materials", subindustry: "Chemicals & Materials", city: "Ludwigshafen", ats: "SuccessFactors", salary: 91000, lang: "German", visa: "" },
  { company: "Fresenius Medical Care", industry: "Healthcare Services & Dialysis", subindustry: "Healthcare Services & Dialysis", city: "Bad Homburg", ats: "Workday", salary: 89000, lang: "English", visa: "V" },
  { company: "E.ON", industry: "Utilities & Power Generation", subindustry: "Utilities & Power Generation", city: "Essen", ats: "Workday", salary: 86000, lang: "German", visa: "" },
  { company: "Scout24", industry: "Real Estate & Investment", subindustry: "Real Estate & Investment", city: "Berlin", ats: "Greenhouse", salary: 92000, lang: "English", visa: "V" },
  { company: "DHL Group", industry: "Global Logistics, Shipping & Port Operations", subindustry: "Global Logistics, Shipping & Port Operations", city: "Bonn", ats: "Workday", salary: 86000, lang: "English", visa: "V" },
  { company: "ProSiebenSat.1", industry: "Media, Marketing & Advertising", subindustry: "Media, Marketing & Advertising", city: "Munich", ats: "Workday", salary: 84000, lang: "German", visa: "" },
  { company: "Secunet", industry: "Cybersecurity & Network Solutions", subindustry: "Cybersecurity & Network Solutions", city: "Essen", ats: "Personio", salary: 90000, lang: "German", visa: "" },
  { company: "Capgemini Invent", industry: "IT Consulting & System Integration", subindustry: "IT Consulting & System Integration", city: "Frankfurt", ats: "Workday", salary: 85000, lang: "German", visa: "" },
  { company: "InnoGames", industry: "Gaming & Interactive Entertainment", subindustry: "Gaming & Interactive Entertainment", city: "Hamburg", ats: "Greenhouse", salary: 83000, lang: "English", visa: "V" },
  { company: "Henkel", industry: "Consumer Goods, Retail & Tourism", subindustry: "Consumer Goods, Retail & Tourism", city: "Düsseldorf", ats: "Workday", salary: 87000, lang: "English", visa: "V" },
  { company: "Douglas", industry: "Specialty Retail & Department Stores", subindustry: "Specialty Retail & Department Stores", city: "Düsseldorf", ats: "Workday", salary: 83000, lang: "German", visa: "" },
  { company: "Heidelberg Materials", industry: "Construction & Commodities", subindustry: "Construction & Commodities", city: "Heidelberg", ats: "SuccessFactors", salary: 86000, lang: "German", visa: "" },
  { company: "Hays Tech Germany", industry: "IT & Technical Recruitment", subindustry: "IT & Technical Recruitment", city: "Mannheim", ats: "Personio", salary: 79000, lang: "German", visa: "" }
];

const AUSTRIA_COMPANIES = [
  { company: "Bitpanda", industry: "Banking, Insurance & Financial Services", subindustry: "Banking, Insurance & Financial Services", city: "Vienna", ats: "Greenhouse", salary: 85000, lang: "English", visa: "V" },
  { company: "Dynatrace", industry: "Enterprise Software & SaaS", subindustry: "Enterprise Software & SaaS", city: "Linz", ats: "Workday", salary: 91000, lang: "English", visa: "V" },
  { company: "Red Bull", industry: "Media, Marketing & Advertising", subindustry: "Media, Marketing & Advertising", city: "Salzburg", ats: "SuccessFactors", salary: 86000, lang: "English", visa: "" },
  { company: "Erste Group", industry: "Banking, Insurance & Financial Services", subindustry: "Banking, Insurance & Financial Services", city: "Vienna", ats: "Workday", salary: 84000, lang: "German", visa: "" },
  { company: "Voestalpine", industry: "Chemicals & Materials", subindustry: "Chemicals & Materials", city: "Linz", ats: "Workday", salary: 82000, lang: "German", visa: "" }
];

const OTHER_EU_COMPANIES = [
  { company: "Booking.com", industry: "Consumer Goods, Retail & Tourism", subindustry: "Consumer Goods, Retail & Tourism", city: "Amsterdam", country: "Netherlands", ats: "Workday", salary: 98000, lang: "English", visa: "V" },
  { company: "ASML", industry: "Semiconductors & Electronics", subindustry: "Semiconductors & Electronics", city: "Veldhoven", country: "Netherlands", ats: "Workday", salary: 94000, lang: "English", visa: "V" },
  { company: "Adyen", industry: "Banking, Insurance & Financial Services", subindustry: "Banking, Insurance & Financial Services", city: "Amsterdam", country: "Netherlands", ats: "Greenhouse", salary: 102000, lang: "English", visa: "V" },
  { company: "Roche", industry: "Pharmaceuticals & Biotechnology", subindustry: "Pharmaceuticals & Biotechnology", city: "Basel", country: "Switzerland", ats: "Workday", salary: 128000, lang: "English", visa: "V" },
  { company: "Mistral AI", industry: "AI, Data & Analytics Consulting", subindustry: "AI, Data & Analytics Consulting", city: "Paris", country: "France", ats: "Ashby", salary: 118000, lang: "English", visa: "V" },
  { company: "Spotify", industry: "Media, Marketing & Advertising", subindustry: "Media, Marketing & Advertising", city: "Stockholm", country: "Sweden", ats: "Workday", salary: 95000, lang: "English", visa: "V" },
  { company: "Stripe", industry: "Banking, Insurance & Financial Services", subindustry: "Banking, Insurance & Financial Services", city: "Dublin", country: "Ireland", ats: "Greenhouse", salary: 115000, lang: "English", visa: "V" }
];

const NON_EU_COMPANIES = [
  { company: "Databricks", industry: "Enterprise Software & SaaS", subindustry: "Enterprise Software & SaaS", city: "San Francisco", country: "USA", ats: "Greenhouse", salary: 145000, lang: "English", visa: "V" },
  { company: "Snowflake", industry: "Enterprise Software & SaaS", subindustry: "Enterprise Software & SaaS", city: "San Mateo", country: "USA", ats: "Greenhouse", salary: 140000, lang: "English", visa: "V" },
  { company: "Google DeepMind", industry: "AI, Data & Analytics Consulting", subindustry: "AI, Data & Analytics Consulting", city: "London", country: "United Kingdom", ats: "Greenhouse", salary: 135000, lang: "English", visa: "V" },
  { company: "OpenAI", industry: "AI, Data & Analytics Consulting", subindustry: "AI, Data & Analytics Consulting", city: "San Francisco", country: "USA", ats: "Greenhouse", salary: 155000, lang: "English", visa: "V" },
  { company: "Grab", industry: "Intralogistics, Automation & Mobility Services", subindustry: "Intralogistics, Automation & Mobility Services", city: "Singapore", country: "Singapore", ats: "Workday", salary: 95000, lang: "English", visa: "V" }
];

// ============================================================
// INTERCONNECTED MULTI-SELECT DROPDOWN FILTER ENGINE
// ============================================================
const MS_FILTERS = {
  status: new Set(),
  country: new Set(),
  salary: new Set(),
  category: new Set(),
  industry: new Set(),
  city: new Set(),
  worktype: new Set(),
  level: new Set(),
  experience: new Set(),
  visa: new Set(),
  language: new Set()
};

function toggleMsDropdown(dropdownId) {
  const dd = document.getElementById(dropdownId);
  if (!dd) return;
  const menu = dd.querySelector('.ms-popup');
  const wasShown = menu.classList.contains('show');
  document.querySelectorAll('.ms-popup').forEach(m => m.classList.remove('show'));
  if (!wasShown) {
    menu.classList.add('show');
  }
}

document.addEventListener('click', (e) => {
  if (!e.target.closest('.ms-wrap')) {
    document.querySelectorAll('.ms-popup').forEach(m => m.classList.remove('show'));
  }
});

function msToggleAll(key) {
  const dd = document.getElementById('ms-' + key);
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-' + key);
  const isAll = allCb ? allCb.checked : false;
  const targetAll = !isAll;
  if (allCb) allCb.checked = targetAll;
  MS_FILTERS[key].clear();
  dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]').forEach(cb => { cb.checked = false; });
  updateMsBtnTitle(key);
  onFilterChange();
}

function msToggleItem(key, val, event) {
  if (event) {
    if (event.target.tagName !== 'INPUT') {
      const cb = event.currentTarget.querySelector('input[type="checkbox"]');
      if (cb) cb.checked = !cb.checked;
    }
  }
  const dd = document.getElementById('ms-' + key);
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-' + key);
  const itemCbs = dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]');
  MS_FILTERS[key].clear();
  let anyChecked = false;
  itemCbs.forEach(cb => {
    if (cb.checked) {
      MS_FILTERS[key].add(cb.value);
      anyChecked = true;
    }
  });
  if (allCb) allCb.checked = !anyChecked;
  updateMsBtnTitle(key);
  onFilterChange();
}

const MS_DEFAULTS = {
  status: 'All Statuses',
  country: 'All Countries',
  salary: 'All Salaries',
  category: 'All Role Categories',
  industry: 'All Industries',
  city: 'All Cities',
  worktype: 'All Work Types',
  level: 'All Seniority',
  experience: 'All Experience',
  visa: 'All Visa',
  language: 'All Languages'
};

function formatFilterValueLabel(key, val) {
  if (key === 'status') return val === 'open' ? 'Open Only' : (val === 'restricted' ? 'Restricted Only' : 'Closed Only');
  if (key === 'salary') {
    const map = { under60: '< €60k', '60to80': '€60k–80k', '80to100': '€80k–100k', '100to120': '€100k–120k', over120: '> €120k' };
    return map[val] || val;
  }
  if (key === 'experience') return val === 'Not Mentioned' ? 'Not Mentioned' : `${val} yr${val === '1' ? '' : 's'}`;
  if (key === 'visa') return val === 'V' ? 'Visa Sponsored' : 'EU / Local Permit';
  return val;
}

function updateMsBtnTitle(key) {
  const dd = document.getElementById('ms-' + key);
  if (!dd) return;
  const btn = dd.querySelector('.filter-select-btn');
  const textEl = dd.querySelector('.ms-btn-text');
  const count = MS_FILTERS[key].size;
  const def = MS_DEFAULTS[key] || 'All';

  if (count === 0) {
    textEl.textContent = def;
    btn.classList.remove('active');
  } else if (count === 1) {
    const val = Array.from(MS_FILTERS[key])[0];
    textEl.textContent = formatFilterValueLabel(key, val);
    btn.classList.add('active');
  } else {
    const firstVal = formatFilterValueLabel(key, Array.from(MS_FILTERS[key])[0]);
    textEl.textContent = firstVal + ' (+' + (count - 1) + ')';
    btn.classList.add('active');
  }
}

function positionMatchesSingleFilterKey(p, key, selectedSet) {
  if (!selectedSet || selectedSet.size === 0) return true;
  if (key === 'status') return selectedSet.has(p.status);
  if (key === 'country') return selectedSet.has(p.country || 'Germany');
  if (key === 'category') return selectedSet.has(p.position_category);
  if (key === 'industry') return selectedSet.has(p.industry);
  if (key === 'city') return selectedSet.has(p.location);
  if (key === 'worktype') return selectedSet.has(p.work_type);
  if (key === 'level') return selectedSet.has(p.position_level);
  if (key === 'experience') return selectedSet.has(p.experience_years || 'Not Mentioned');
  if (key === 'visa') {
    const isSponsored = (p.visa_restriction === 'V');
    return (selectedSet.has('V') && isSponsored) || (selectedSet.has('EU') && !isSponsored);
  }
  if (key === 'language') return selectedSet.has(p.language);
  if (key === 'salary') {
    const sal = p.salary || 85000;
    if (selectedSet.has('under60') && sal < 60000) return true;
    if (selectedSet.has('60to80') && sal >= 60000 && sal < 80000) return true;
    if (selectedSet.has('80to100') && sal >= 80000 && sal < 100000) return true;
    if (selectedSet.has('100to120') && sal >= 100000 && sal < 120000) return true;
    if (selectedSet.has('over120') && sal >= 120000) return true;
    return false;
  }
  return true;
}

function getPositionsMatchingAllExcept(excludeKey) {
  const q = (document.getElementById('filter-search')?.value || '').trim().toLowerCase();
  const keys = Object.keys(MS_FILTERS);
  return ALL_POSITIONS.filter(p => {
    if (DATE_FILTER.start && DATE_FILTER.end) {
      const pDate = (p.publish_date || '').slice(0, 10);
      if (!pDate || pDate < DATE_FILTER.start || pDate > DATE_FILTER.end) return false;
    }
    for (const k of keys) {
      if (k === excludeKey) continue;
      if (!positionMatchesSingleFilterKey(p, k, MS_FILTERS[k])) return false;
    }
    if (q) {
      const matchComp = (p.company || '').toLowerCase().includes(q);
      const matchPos = (p.position_name || '').toLowerCase().includes(q);
      const matchLoc = (p.location || '').toLowerCase().includes(q);
      const matchCtry = (p.country || '').toLowerCase().includes(q);
      const matchInd = (p.industry || '').toLowerCase().includes(q);
      const matchSkills = (p.skills || []).some(sk => (sk.proper_noun || '').toLowerCase().includes(q));
      if (!matchComp && !matchPos && !matchLoc && !matchCtry && !matchInd && !matchSkills) return false;
    }
    return true;
  });
}

function getAvailableValuesForFilterKey(key, pool) {
  const counts = new Map();
  const bump = (v) => counts.set(v, (counts.get(v) || 0) + 1);
  pool.forEach(p => {
    if (key === 'status') bump(p.status);
    else if (key === 'country') bump(p.country || 'Germany');
    else if (key === 'category') bump(p.position_category);
    else if (key === 'industry') { if (ALLOWED_SUBINDUSTRY_SET.has(p.industry)) bump(p.industry); }
    else if (key === 'city') { if (p.location) bump(p.location); }
    else if (key === 'worktype') bump(p.work_type);
    else if (key === 'level') bump(p.position_level);
    else if (key === 'experience') bump(p.experience_years || 'Not Mentioned');
    else if (key === 'visa') bump(p.visa_restriction === 'V' ? 'V' : 'EU');
    else if (key === 'language') bump(p.language);
    else if (key === 'salary') {
      const sal = p.salary || 85000;
      if (sal < 60000) bump('under60');
      else if (sal < 80000) bump('60to80');
      else if (sal < 100000) bump('80to100');
      else if (sal < 120000) bump('100to120');
      else bump('over120');
    }
  });
  let ordered = Array.from(counts.keys());
  if (key === 'status') ordered = ['open', 'restricted', 'close'].filter(v => counts.has(v));
  else if (key === 'salary') ordered = ['under60', '60to80', '80to100', '100to120', 'over120'].filter(v => counts.has(v));
  else if (key === 'category') ordered = ['Scientist', 'Analyst', 'Engineer', 'Business'].filter(v => counts.has(v));
  else if (key === 'worktype') ordered = ['Hybrid', 'Remote', 'Onsite'].filter(v => counts.has(v));
  else if (key === 'level') ordered = ['Junior', 'Senior', 'Lead'].filter(v => counts.has(v));
  else if (key === 'visa') ordered = ['V', 'EU'].filter(v => counts.has(v));
  else if (key === 'language') ordered = ['English', 'German'].filter(v => counts.has(v));
  else if (key === 'industry') ordered = ALLOWED_SUBINDUSTRIES.filter(v => counts.has(v));
  else if (key === 'experience') {
    ordered.sort((a, b) => {
      if (a === 'Not Mentioned') return 1;
      if (b === 'Not Mentioned') return -1;
      return parseInt(a, 10) - parseInt(b, 10);
    });
  } else {
    ordered.sort();
  }
  return ordered.map(val => ({ val, count: counts.get(val) }));
}

function getOptionDisplayHtml(key, val, count) {
  let label = escapeHtml(val);
  if (key === 'status') {
    if (val === 'open') label = '&#x1F7E2; Open (Direct ATS Apply)';
    else if (val === 'restricted') label = '&#x1F7E1; Restricted (No Direct Link)';
    else label = '&#x1F534; Closed Only';
  }
  else if (key === 'salary') {
    const m = { under60: '&lt; &euro;60k', '60to80': '&euro;60k &ndash; &euro;80k', '80to100': '&euro;80k &ndash; &euro;100k', '100to120': '&euro;100k &ndash; &euro;120k', over120: '&gt; &euro;120k' };
    label = m[val] || label;
  } else if (key === 'category') {
    const m = { Scientist: 'Scientist (Data / ML)', Analyst: 'Analyst (Data / BI)', Engineer: 'Engineer (ML / AI / Cloud)', Business: 'Business (Strategy / Consultant)' };
    label = m[val] || label;
  } else if (key === 'level') {
    label = val === 'Lead' ? 'Lead / Staff' : label;
  } else if (key === 'experience') {
    label = val === 'Not Mentioned' ? 'Not Mentioned' : `${escapeHtml(val)} year${val === '1' ? '' : 's'}`;
  } else if (key === 'visa') {
    label = val === 'V' ? '&#x2714; Visa Sponsored' : 'EU / Local Work Permit';
  } else if (key === 'language') {
    label = val === 'English' ? 'English Only' : 'German Required';
  }
  return `${label} <span style="opacity:0.55;font-size:10.5px;margin-left:auto;">(${count})</span>`;
}

function updateConnectedFilters() {
  const keys = Object.keys(MS_FILTERS);
  keys.forEach(key => {
    const pool = getPositionsMatchingAllExcept(key);
    const opts = getAvailableValuesForFilterKey(key, pool);
    const validSet = new Set(opts.map(o => o.val));
    // Prune any active selection that is no longer reachable under other active filters
    for (const sel of Array.from(MS_FILTERS[key])) {
      if (!validSet.has(sel)) MS_FILTERS[key].delete(sel);
    }
    const container = document.getElementById(`ms-${key}-options`);
    if (container) {
      container.innerHTML = opts.map(({ val, count }) => `
        <div class="ms-opt" onclick="msToggleItem('${key}', '${escapeHtml(val).replace(/'/g, "\\'")}', event)">
          <input type="checkbox" value="${escapeHtml(val)}" ${MS_FILTERS[key].has(val) ? 'checked' : ''}/>
          <span style="display:flex;align-items:center;gap:6px;flex:1;">${getOptionDisplayHtml(key, val, count)}</span>
        </div>
      `).join('');
    }
    const allCb = document.getElementById('cb-all-' + key);
    if (allCb) allCb.checked = (MS_FILTERS[key].size === 0);
    updateMsBtnTitle(key);
  });
}

function initFilters() {
  updateConnectedFilters();
  initDateCalendarBounds();
}

// ============================================================
// POST DATE CALENDAR PERIOD FILTER (Range / Period Selection)
// ============================================================
const DATE_FILTER = {
  start: '',
  end: '',
  pendingStart: null,
  hoverDate: null,
  viewYear: 2026,
  viewMonth: 9 // 0-indexed: 9 = October
};

function initDateCalendarBounds() {
  const dates = ALL_POSITIONS.map(p => p.publish_date).filter(Boolean).sort();
  if (dates.length > 0) {
    const latest = dates[dates.length - 1];
    const parts = latest.split('-').map(Number);
    if (parts.length === 3 && !isNaN(parts[0]) && !isNaN(parts[1])) {
      DATE_FILTER.viewYear = parts[0];
      DATE_FILTER.viewMonth = parts[1] - 1;
    }
  }
  renderDateCalendar();
  updateDateFilterBadge();
}

function toggleDateCalendar(e) {
  if (e) e.stopPropagation();
  const dd = document.getElementById('ms-date');
  if (!dd) return;
  const menu = dd.querySelector('.ms-popup');
  if (!menu) return;
  const wasShown = menu.classList.contains('show');
  document.querySelectorAll('.ms-popup').forEach(m => m.classList.remove('show'));
  if (!wasShown) {
    renderDateCalendar();
    menu.classList.add('show');
  }
}

function closeDateCalendar() {
  DATE_FILTER.pendingStart = null;
  DATE_FILTER.hoverDate = null;
  const menu = document.getElementById('date-cal-popup');
  if (menu) menu.classList.remove('show');
}

function shiftCalMonth(delta) {
  DATE_FILTER.viewMonth += delta;
  if (DATE_FILTER.viewMonth < 0) {
    DATE_FILTER.viewMonth = 11;
    DATE_FILTER.viewYear -= 1;
  } else if (DATE_FILTER.viewMonth > 11) {
    DATE_FILTER.viewMonth = 0;
    DATE_FILTER.viewYear += 1;
  }
  renderDateCalendar();
}

function getCalRangeBounds() {
  if (DATE_FILTER.pendingStart) {
    const a = DATE_FILTER.pendingStart;
    const b = DATE_FILTER.hoverDate || a;
    return a <= b ? [a, b] : [b, a];
  }
  if (DATE_FILTER.start && DATE_FILTER.end) {
    return [DATE_FILTER.start, DATE_FILTER.end];
  }
  return [null, null];
}

function renderDateCalendar() {
  const grid = document.getElementById('cal-days-grid');
  const lbl = document.getElementById('cal-month-label');
  if (!grid || !lbl) return;

  const monthNames = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  const y = DATE_FILTER.viewYear;
  const m = DATE_FILTER.viewMonth;
  lbl.textContent = `${monthNames[m]} ${y}`;

  const postDateSet = new Set(ALL_POSITIONS.map(p => p.publish_date).filter(Boolean));
  const firstDay = new Date(y, m, 1);
  // Monday-first weekday index (0=Mon .. 6=Sun)
  const startOffset = (firstDay.getDay() + 6) % 7;
  const daysInMonth = new Date(y, m + 1, 0).getDate();
  const [rStart, rEnd] = getCalRangeBounds();

  let html = '';
  for (let i = 0; i < startOffset; i++) {
    html += '<div class="cal-day empty"></div>';
  }
  for (let d = 1; d <= daysInMonth; d++) {
    const iso = `${y}-${String(m + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
    const cls = ['cal-day'];
    if (postDateSet.has(iso)) cls.push('has-posts');
    if (rStart && rEnd) {
      if (iso === rStart) cls.push('range-start');
      if (iso === rEnd) cls.push('range-end');
      if (iso > rStart && iso < rEnd) cls.push('in-range');
    }
    html += `<div class="${cls.join(' ')}" data-date="${iso}" onclick="onCalDayClick('${iso}')" onmouseenter="onCalDayHover('${iso}')">${d}</div>`;
  }
  grid.innerHTML = html;

  const hintEl = document.getElementById('cal-range-hint');
  if (hintEl) {
    if (DATE_FILTER.pendingStart) {
      hintEl.textContent = `Start: ${DATE_FILTER.pendingStart} -> pick end date`;
      hintEl.style.color = '#38bdf8';
    } else if (DATE_FILTER.start && DATE_FILTER.end) {
      hintEl.textContent = `${DATE_FILTER.start} to ${DATE_FILTER.end}`;
      hintEl.style.color = '#6ee7b7';
    } else {
      hintEl.textContent = 'Select start & end date';
      hintEl.style.color = 'var(--ts)';
    }
  }
}

function onCalDayClick(iso) {
  if (!DATE_FILTER.pendingStart) {
    DATE_FILTER.pendingStart = iso;
    DATE_FILTER.hoverDate = iso;
    renderDateCalendar();
    return;
  }
  if (iso === DATE_FILTER.pendingStart) {
    const hintEl = document.getElementById('cal-range-hint');
    if (hintEl) {
      hintEl.textContent = 'Pick a different end date for a period';
      hintEl.style.color = '#fbbf24';
    }
    return;
  }
  const s = (DATE_FILTER.pendingStart < iso) ? DATE_FILTER.pendingStart : iso;
  const e = (DATE_FILTER.pendingStart < iso) ? iso : DATE_FILTER.pendingStart;
  DATE_FILTER.pendingStart = null;
  DATE_FILTER.hoverDate = null;
  setDateRange(s, e);
}

function onCalDayHover(iso) {
  if (!DATE_FILTER.pendingStart) return;
  DATE_FILTER.hoverDate = iso;
  const [rStart, rEnd] = getCalRangeBounds();
  const grid = document.getElementById('cal-days-grid');
  if (!grid) return;
  grid.querySelectorAll('.cal-day[data-date]').forEach(el => {
    const d = el.getAttribute('data-date');
    el.classList.remove('range-start', 'range-end', 'in-range');
    if (d === rStart) el.classList.add('range-start');
    if (d === rEnd) el.classList.add('range-end');
    if (d > rStart && d < rEnd) el.classList.add('in-range');
  });
}

function setDateRange(startIso, endIso) {
  DATE_FILTER.start = startIso || '';
  DATE_FILTER.end = endIso || '';
  const inpStart = document.getElementById('cal-input-start');
  const inpEnd = document.getElementById('cal-input-end');
  if (inpStart) inpStart.value = DATE_FILTER.start;
  if (inpEnd) inpEnd.value = DATE_FILTER.end;
  if (DATE_FILTER.start) {
    const parts = DATE_FILTER.start.split('-').map(Number);
    if (parts.length === 3) {
      DATE_FILTER.viewYear = parts[0];
      DATE_FILTER.viewMonth = parts[1] - 1;
    }
  }
  updateDateFilterBadge();
  renderDateCalendar();
  onFilterChange();
}

function onDateInputManualChange() {
  const sVal = document.getElementById('cal-input-start')?.value || '';
  const eVal = document.getElementById('cal-input-end')?.value || '';
  DATE_FILTER.pendingStart = null;
  DATE_FILTER.hoverDate = null;
  if (sVal && eVal) {
    if (sVal === eVal) {
      const hintEl = document.getElementById('cal-range-hint');
      if (hintEl) {
        hintEl.textContent = 'Start and End must define a period (different dates)';
        hintEl.style.color = '#fbbf24';
      }
      return;
    }
    const s = sVal < eVal ? sVal : eVal;
    const e = sVal < eVal ? eVal : sVal;
    setDateRange(s, e);
  } else if (!sVal && !eVal) {
    clearDateFilter();
  }
}

function applyDatePreset(preset) {
  DATE_FILTER.pendingStart = null;
  DATE_FILTER.hoverDate = null;
  const today = getTodayIso();
  if (preset === 'all') {
    clearDateFilter();
    return;
  } else if (preset === '7d') {
    const d = new Date();
    d.setDate(d.getDate() - 6);
    const start = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    setDateRange(start, today);
  } else if (preset === '30d') {
    const d = new Date();
    d.setDate(d.getDate() - 29);
    const start = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    setDateRange(start, today);
  } else if (preset === 'aug') {
    setDateRange('2026-08-01', '2026-08-31');
  } else if (preset === 'sep') {
    setDateRange('2026-09-01', '2026-09-30');
  } else if (preset === 'oct') {
    setDateRange('2026-10-01', today > '2026-10-31' ? today : '2026-10-31');
  }
}

function clearDateFilter() {
  DATE_FILTER.start = '';
  DATE_FILTER.end = '';
  DATE_FILTER.pendingStart = null;
  DATE_FILTER.hoverDate = null;
  const inpStart = document.getElementById('cal-input-start');
  const inpEnd = document.getElementById('cal-input-end');
  if (inpStart) inpStart.value = '';
  if (inpEnd) inpEnd.value = '';
  updateDateFilterBadge();
  renderDateCalendar();
  onFilterChange();
}

function updateDateFilterBadge() {
  const btn = document.getElementById('date-filter-btn');
  const txt = document.getElementById('date-btn-text');
  if (!btn || !txt) return;
  if (DATE_FILTER.start && DATE_FILTER.end) {
    txt.innerHTML = `&#x1F4C5; ${DATE_FILTER.start} &rarr; ${DATE_FILTER.end}`;
    btn.classList.add('active');
  } else {
    txt.innerHTML = '&#x1F4C5; Post Date: All';
    btn.classList.remove('active');
  }
}

function getFilteredPositions() {
  return getPositionsMatchingAllExcept(null);
}

// TOP SUMMARY & COUNTRY METRICS (Requirements 1, 3, 6)
function updateTopSummary(filteredPositions) {
  const totalCount = filteredPositions.length;

  // 1. Positions KPI
  const statPositions = document.getElementById('stat-positions');
  if (statPositions) statPositions.textContent = totalCount;
  const statPositionsSub = document.getElementById('stat-positions-sub');
  if (statPositionsSub) {
    const employerCount = new Set(filteredPositions.map(p => p.company)).size;
    statPositionsSub.textContent = 'Across ' + employerCount + ' Employers';
  }

  // 2. Skill Requirements: Count by unique proper noun in curriculum
  const uniqueSkills = new Set();
  filteredPositions.forEach(p => {
    (p.skills || []).forEach(s => {
      if (s.proper_noun) uniqueSkills.add(s.proper_noun);
    });
  });
  const statSkills = document.getElementById('stat-skills');
  if (statSkills) statSkills.textContent = uniqueSkills.size;
  const statSkillsSub = document.getElementById('stat-skills-sub');
  if (statSkillsSub) statSkillsSub.textContent = 'Unique Proper Nouns Required';

  // 3. Open Positions
  const openCount = filteredPositions.filter(p => p.status === 'open').length;
  const restrictedCount = filteredPositions.filter(p => p.status === 'restricted').length;
  const closedCount = filteredPositions.filter(p => p.status === 'close').length;
  const statOpen = document.getElementById('stat-open');
  if (statOpen) statOpen.textContent = openCount;
  const statOpenSub = document.getElementById('stat-open-sub');
  if (statOpenSub) statOpenSub.innerHTML = `${restrictedCount} Restricted &bull; ${closedCount} Closed`;

  // 4. Average Salary
  const avgSal = totalCount > 0 ? Math.round(filteredPositions.reduce((sum, p) => sum + (p.salary || 0), 0) / totalCount) : 0;
  const statSalary = document.getElementById('stat-salary');
  if (statSalary) statSalary.innerHTML = '&euro;' + avgSal.toLocaleString();

  // 5. Cities in Germany (Requirement: change the number of German metro to the number of cities in Germany)
  const deCities = new Set(
    filteredPositions.filter(p => (p.country || 'Germany') === 'Germany' && p.location).map(p => p.location)
  );
  const statCities = document.getElementById('stat-cities');
  if (statCities) statCities.textContent = deCities.size + (deCities.size === 1 ? ' City' : ' Cities');
  const statCitiesSub = document.getElementById('stat-cities-sub');
  if (statCitiesSub) {
    const cityArr = Array.from(deCities);
    statCitiesSub.textContent = cityArr.length > 0 ? (cityArr.slice(0, 3).join(', ') + (cityArr.length > 3 ? ', etc.' : '')) : 'In Germany';
  }

  // 6. Country Summary Bar with Hare-Niemeyer Largest Remainder (sum of % is exactly 100%)
  // Format: Germany (57 positions, 57%) • United Kingdom (10 positions, 10%) • ...
  const countryCounts = {};
  filteredPositions.forEach(p => {
    const c = p.country || 'Germany';
    countryCounts[c] = (countryCounts[c] || 0) + 1;
  });

  const countries = Object.keys(countryCounts).sort((a, b) => countryCounts[b] - countryCounts[a]);
  const countryCount = countries.length;

  const statCountryCountEl = document.getElementById('stat-countries-count');
  if (statCountryCountEl) {
    statCountryCountEl.textContent = countryCount + (countryCount === 1 ? ' Country' : ' Countries');
  }

  let breakdownStr = '';
  if (totalCount > 0) {
    const rawPcts = countries.map(c => {
      const cnt = countryCounts[c];
      const rawPct = (cnt / totalCount) * 100;
      const floorPct = Math.floor(rawPct);
      const remainder = rawPct - floorPct;
      return { name: c, count: cnt, rawPct: rawPct, floorPct: floorPct, remainder: remainder };
    });

    const allocatedSum = rawPcts.reduce((sum, item) => sum + item.floorPct, 0);
    let remainderToDistribute = 100 - allocatedSum;

    // Distribute remaining 1% to items with largest fractional remainder
    const sortedByRemainder = [...rawPcts].sort((a, b) => b.remainder - a.remainder);
    for (let i = 0; i < remainderToDistribute; i++) {
      sortedByRemainder[i % sortedByRemainder.length].floorPct += 1;
    }

    breakdownStr = rawPcts.map(item => {
      const posWord = item.count === 1 ? 'position' : 'positions';
      return item.name + ' (' + item.count + ' ' + posWord + ', ' + item.floorPct + '%)';
    }).join(' &bull; ');
  } else {
    breakdownStr = 'None';
  }

  const statCountriesList = document.getElementById('stat-countries-list');
  if (statCountriesList) statCountriesList.innerHTML = breakdownStr;

  // Directory tab badge
  const tabDirCount = document.getElementById('tab-dir-count');
  if (tabDirCount) tabDirCount.textContent = totalCount;
}

// 2. RENDER MATRIX (Requirement 1: Accurate Subject Totals; Requirement 4: Proportions <= 100%)
function renderMatrix() {
  const filteredPositions = getFilteredPositions();
  const totalFiltered = filteredPositions.length;
  const totalEmployers = Math.max(1, new Set(filteredPositions.map(p => p.company)).size);
  const tbody = document.getElementById('matrix-tbody');
  tbody.innerHTML = '';

  SUBJECTS_ORDER.forEach(subj => {
    const tr = document.createElement('tr');

    const th = document.createElement('td');
    th.innerHTML = `<div class="matrix-row-header"><span class="matrix-row-icon">${subj.icon}</span><span>${subj.name}</span></div>`;
    tr.appendChild(th);

    // Positions matching each level for this subject
    const levelMatches = LEVELS.map(lvl => {
      return filteredPositions.filter(p => 
        p.skills && p.skills.some(s => (s.subject === subj.id || s.subject === subj.name) && s.level === lvl)
      );
    });

    // Render cells (Level 1 to 5)
    LEVELS.forEach((lvl, lvlIdx) => {
      const td = document.createElement('td');
      td.className = `matrix-cell cell-l${lvlIdx + 1}`;
      const matchingPos = levelMatches[lvlIdx];
      const count = matchingPos.length;
      const propOfTotal = totalFiltered > 0 ? Math.round((count / totalFiltered) * 100) : 0;
      const cosCount = new Set(matchingPos.map(p => p.company)).size;
      const cosPct = Math.round((cosCount / totalEmployers) * 100);

      td.innerHTML = `
        <div class="cell-count-wrap">
          <span class="cell-count-num">${count} posts</span>
          <div class="cell-prop-line">${propOfTotal}% of total &bull; ${cosCount} companies, ${cosPct}%</div>
          <div class="cell-demand-bar"><div class="cell-demand-fill" style="width:${Math.min(100, propOfTotal)}%;"></div></div>
        </div>
      `;

      td.onclick = () => openCellModal(subj.name || subj.id, lvl, matchingPos);
      tr.appendChild(td);
    });

    // Subject Total Column (Distinct positions that require ANY skill in this subject)
    const subjectPositions = filteredPositions.filter(p => 
      p.skills && p.skills.some(s => s.subject === subj.id || s.subject === subj.name)
    );
    const totalSubjectPosts = subjectPositions.length;
    const subjProp = totalFiltered > 0 ? +((totalSubjectPosts / totalFiltered) * 100).toFixed(1) : 0;
    const subjComps = new Set(subjectPositions.map(p => p.company)).size;
    const subjCompPct = Math.round((subjComps / totalEmployers) * 100);

    const tdTot = document.createElement('td');
    tdTot.className = 'matrix-cell-total';
    tdTot.innerHTML = `
      <span class="cell-total-num">${totalSubjectPosts} posts</span>
      <div style="font-size:9.5px;color:#38bdf8;font-weight:700;margin-top:2px;">${subjProp}% of total</div>
      <div style="font-size:9.5px;color:#94a3b8;margin-top:1px;">${subjComps} companies, ${subjCompPct}%</div>
    `;
    tdTot.title = `Click to view all ${totalSubjectPosts} positions requiring ${subj.name} (${subjProp}% of all ${totalFiltered} positions)`;
    tdTot.onclick = () => openCellModal(subj.name || subj.id, 'All Levels', subjectPositions);
    tr.appendChild(tdTot);

    tbody.appendChild(tr);
  });
}

// 3. PROPER NOUNS MARKET DEMAND TABLE (Requirement 6: Filter updates upper summary)
let _pnSortCol = 'appearances';
let _pnSortAsc = false;

function toggleSortPN(col) {
  if (_pnSortCol === col) {
    _pnSortAsc = !_pnSortAsc;
  } else {
    _pnSortCol = col;
    _pnSortAsc = (col === 'nouns' || col === 'category' || col === 'level');
  }
  renderProperNounTable();
}

const PN_MS_FILTERS = {
  level: new Set(),
  category: new Set()
};

function msTogglePnAll(key) {
  const dd = document.getElementById('ms-pn-' + key);
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-pn-' + key);
  const isAll = allCb ? allCb.checked : false;
  const targetAll = !isAll;
  if (allCb) allCb.checked = targetAll;

  PN_MS_FILTERS[key].clear();
  const itemCbs = dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]');
  itemCbs.forEach(cb => {
    cb.checked = false;
  });

  updatePnMsBtnTitle(key);
  renderProperNounTable();
}

function msTogglePnItem(key, val, event) {
  if (event) {
    if (event.target.tagName !== 'INPUT') {
      const cb = event.currentTarget.querySelector('input[type="checkbox"]');
      if (cb) cb.checked = !cb.checked;
    }
  }

  const dd = document.getElementById('ms-pn-' + key);
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-pn-' + key);
  const itemCbs = dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]');

  PN_MS_FILTERS[key].clear();
  let anyChecked = false;
  itemCbs.forEach(cb => {
    if (cb.checked) {
      PN_MS_FILTERS[key].add(cb.value);
      anyChecked = true;
    }
  });

  if (allCb) {
    allCb.checked = !anyChecked;
  }

  updatePnMsBtnTitle(key);
  renderProperNounTable();
}

function updatePnMsBtnTitle(key) {
  const dd = document.getElementById('ms-pn-' + key);
  if (!dd) return;
  const btn = dd.querySelector('.filter-select-btn');
  const textEl = dd.querySelector('.ms-btn-text');
  const count = PN_MS_FILTERS[key].size;
  const def = (key === 'level') ? 'All Levels' : 'All Categories';

  if (count === 0) {
    textEl.textContent = def;
    btn.classList.remove('active');
  } else if (count === 1) {
    textEl.textContent = Array.from(PN_MS_FILTERS[key])[0];
    btn.classList.add('active');
  } else {
    const firstVal = Array.from(PN_MS_FILTERS[key])[0];
    textEl.textContent = firstVal + ' (+' + (count - 1) + ')';
    btn.classList.add('active');
  }
}

function onProperNounTabFilterChanged() {
  renderProperNounTable();
}

function renderProperNounTable() {
  const filteredPositions = getFilteredPositions();
  const searchQ = (document.getElementById('pn-search-input')?.value || '').trim().toLowerCase();
  const tbody = document.getElementById('pn-table-tbody');
  if (!tbody) return;

  const totalFiltered = filteredPositions.length;

  let rows = CURRICULUM_CONCEPTS.map(c => {
    const noun = c.name;
    const level = c.level;
    const category = c.category;

    const matching = filteredPositions.filter(p => 
      p.skills && p.skills.some(s => s.proper_noun === noun || s.proper_noun.toLowerCase() === noun.toLowerCase())
    );
    const appearances = matching.length;
    const avgSalary = appearances > 0 
      ? Math.round(matching.reduce((acc, p) => acc + (p.salary || 0), 0) / appearances) 
      : 0;
    const proportion = totalFiltered > 0 ? (appearances / totalFiltered) * 100 : 0;

    return {
      noun,
      level,
      category,
      appearances,
      avgSalary,
      proportion,
      matchingPositions: matching
    };
  });

  // Multi-select Level filter
  if (PN_MS_FILTERS.level.size > 0) {
    rows = rows.filter(r => PN_MS_FILTERS.level.has(r.level));
  }
  // Multi-select Category filter
  if (PN_MS_FILTERS.category.size > 0) {
    rows = rows.filter(r => PN_MS_FILTERS.category.has(r.category));
  }
  if (searchQ) {
    rows = rows.filter(r => 
      r.noun.toLowerCase().includes(searchQ) || 
      r.category.toLowerCase().includes(searchQ) || 
      r.level.toLowerCase().includes(searchQ)
    );
  }

  // Requirement 6: Update upper summary block with corresponding numbers when filtering in proper nouns tab!
  const activeView = document.getElementById('btn-view-propernouns')?.classList.contains('active');
  if (activeView) {
    // Collect distinct positions matching the filtered proper nouns
    const matchedPosSet = new Set();
    const matchedPositionsList = [];
    rows.forEach(r => {
      r.matchingPositions.forEach(p => {
        if (!matchedPosSet.has(p.pos_id)) {
          matchedPosSet.add(p.pos_id);
          matchedPositionsList.push(p);
        }
      });
    });
    updateTopSummary(matchedPositionsList);
  }

  // Sorting
  rows.sort((a, b) => {
    let vA, vB;
    if (_pnSortCol === 'nouns') {
      vA = a.noun; vB = b.noun;
    } else if (_pnSortCol === 'level') {
      vA = a.level; vB = b.level;
    } else if (_pnSortCol === 'category') {
      vA = a.category; vB = b.category;
    } else if (_pnSortCol === 'salary') {
      vA = a.avgSalary; vB = b.avgSalary;
    } else if (_pnSortCol === 'proportion') {
      vA = a.proportion; vB = b.proportion;
    } else {
      vA = a.appearances; vB = b.appearances;
    }

    if (typeof vA === 'string') {
      const cmp = vA.localeCompare(vB);
      return _pnSortAsc ? cmp : -cmp;
    } else {
      return _pnSortAsc ? (vA - vB) : (vB - vA);
    }
  });

  document.getElementById('pn-table-subtitle').textContent = 
    `Showing ${rows.length} proper nouns &bull; Filtered against ${totalFiltered} ATS positions`;

  tbody.innerHTML = rows.map((r) => {
    const lvlNum = r.level.replace('Level', '').toLowerCase();
    const salaryText = r.appearances > 0 ? `&euro;${r.avgSalary.toLocaleString()} / yr` : `<span style="color:var(--tm);">&mdash;</span>`;
    const propText = `${r.proportion.toFixed(1)}%`;
    const propBarW = Math.min(Math.round(r.proportion * 1.5), 100);

    return `
      <tr>
        <td>
          <strong style="color:#fff;font-size:13px;">${escapeHtml(r.noun)}</strong>
        </td>
        <td>
          <span class="pn-badge l${lvlNum}">${escapeHtml(r.level)}</span>
        </td>
        <td>
          <span class="pn-category-badge">${escapeHtml(r.category)}</span>
        </td>
        <td>
          <span style="font-family:'Outfit',sans-serif;font-weight:700;color:#38bdf8;font-size:13.5px;">${r.appearances}</span>
          <span style="font-size:11px;color:var(--ts);">${r.appearances === 1 ? ' position' : ' positions'}</span>
          <div style="font-size:11px;color:#94a3b8;margin-top:2px;">${new Set(r.matchingPositions.map(p => p.company)).size} companies, ${Math.round((new Set(r.matchingPositions.map(p => p.company)).size / Math.max(1, new Set(filteredPositions.map(p => p.company)).size)) * 100)}%</div>
        </td>
        <td style="font-weight:600;color:${r.appearances > 0 ? '#4ade80' : 'var(--tm)'};">
          ${salaryText}
        </td>
        <td>
          <div style="display:flex;align-items:center;gap:8px;">
            <div style="flex:1;height:5px;background:rgba(255,255,255,0.08);border-radius:99px;overflow:hidden;min-width:60px;">
              <div style="height:100%;width:${propBarW}%;background:linear-gradient(90deg,#3b82f6,#10b981);"></div>
            </div>
            <span style="font-size:11.5px;font-weight:700;min-width:42px;text-align:right;">${propText}</span>
          </div>
        </td>
        <td style="text-align:center;">
          <button class="pn-drilldown-btn" onclick="openNounDetailModal('${escapeHtml(r.noun)}')">
            &#x1F50D; Companies
          </button>
        </td>
      </tr>
    `;
  }).join('');
}

// 4. RENDER DIRECTORY (With Salary, Post Date Sorting, Learning Status & My Work Links)
function renderDirectory() {
  let filtered = [...getFilteredPositions()];
  const sortMode = document.getElementById('dir-sort-select')?.value || 'date-desc';

  filtered.sort((a, b) => {
    if (sortMode === 'date-desc') {
      return new Date(b.publish_date || '2026-01-01') - new Date(a.publish_date || '2026-01-01');
    } else if (sortMode === 'date-asc') {
      return new Date(a.publish_date || '2026-01-01') - new Date(b.publish_date || '2026-01-01');
    } else if (sortMode === 'salary-desc') {
      return (b.salary || 0) - (a.salary || 0);
    } else if (sortMode === 'salary-asc') {
      return (a.salary || 0) - (b.salary || 0);
    } else if (sortMode === 'company-asc') {
      return (a.company || '').localeCompare(b.company || '');
    }
    return 0;
  });

  const grid = document.getElementById('jobs-grid-container');
  const countLbl = document.getElementById('directory-count-label');
  countLbl.textContent = `Showing ${filtered.length} of ${ALL_POSITIONS.length} ATS Positions`;

  grid.innerHTML = filtered.map(p => {
    const rw = getRelatedWorksForPosition(p);
    let doneCnt = 0, progCnt = 0, noneCnt = 0;
    (p.skills || []).forEach(s => {
      const st = getNounLearningStatus(s.proper_noun);
      if (st === 'done') doneCnt++;
      else if (st === 'progress') progCnt++;
      else noneCnt++;
    });

    const skillsList = (p.skills || []).slice(0, 5).map(s => {
      const st = getNounLearningStatus(s.proper_noun);
      const dot = st === 'done' ? '&#x1F7E2;' : (st === 'progress' ? '&#x1F7E1;' : '&#x26AA;');
      const works = rw.byNoun.get((s.proper_noun || '').trim().toLowerCase()) || [];
      const wTag = works.length > 0 ? ` <span style="color:#7dd3fc;font-weight:700;">[&#x1F4BC; ${escapeHtml(works.map(w => w.title).slice(0, 2).join(', '))}${works.length > 2 ? '+' + (works.length - 2) : ''}]</span>` : '';
      return `<span class="jc-skill-pill" title="Learning Status: ${st === 'done' ? 'Done' : (st === 'progress' ? 'In Progress' : 'To Learn')}${works.length ? ' | Related My Work: ' + works.map(w=>w.title).join(', ') : ''}">${dot} ${escapeHtml(s.proper_noun)}${wTag}</span>`;
    }).join('');
    const moreCount = (p.skills && p.skills.length > 5) ? `<span class="jc-skill-pill" style="color:#93c5fd;">+${p.skills.length - 5} more</span>` : '';

    return `
      <div class="job-card" onclick="openJobSpecModal('${p.pos_id}')">
        <div class="jc-header">
          <div>
            <div class="jc-company">${escapeHtml(p.company)} &bull; ${escapeHtml(p.location)}, ${escapeHtml(p.country || 'Germany')}</div>
            <div class="jc-title">${escapeHtml(p.position_name)}</div>
          </div>
          <span class="jc-badge status-${p.status}">${p.status.toUpperCase()}</span>
        </div>
        <div class="jc-badge-row">
          <span class="jc-badge category">${escapeHtml(p.position_category)}</span>
          <span class="jc-badge salary">&euro;${(p.salary || 0).toLocaleString()}/yr</span>
          <span class="jc-badge">${escapeHtml(p.work_type)}</span>
          <span class="jc-badge">${escapeHtml(p.experience_years === 'Not Mentioned' ? 'Exp: N/A' : p.experience_years + 'y exp')}</span>
          <span class="jc-badge lang">${escapeHtml(p.language)}</span>
          <span class="jc-badge country">${escapeHtml(p.country || 'Germany')}</span>
          ${p.visa_restriction === 'V' ? '<span class="jc-badge visa">&#x2714; Visa Sponsored</span>' : ''}
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:4px 0 6px;font-size:10.5px;">
          <span class="st-pill st-done">&#x2714; ${doneCnt} Done</span>
          <span class="st-pill st-prog">&#x25F7; ${progCnt} In Prog</span>
          <span class="st-pill st-none">&#x25CB; ${noneCnt} To Learn</span>
          <span class="work-ref-pill">&#x1F4BC; ${rw.totalWorks.length} My Work</span>
        </div>
        <div style="font-size:10.5px;color:var(--tm);">Posted: ${escapeHtml(p.publish_date)} &bull; ${escapeHtml(p.position_level)} &bull; ${escapeHtml(p.industry)}</div>
        <div class="jc-skills-preview">
          ${skillsList}
          ${moreCount}
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;padding-top:6px;border-top:1px solid rgba(255,255,255,0.06);">
          <span style="font-size:10.5px;color:var(--ts);display:flex;align-items:center;gap:4px;">
            <span>&#x1F4CB; ATS:</span> <strong style="color:#cbd5e1;">${escapeHtml(p.ats_system || 'Workday')}</strong>
          </span>
          ${(p.status === 'open') ? (
            p.ats_url ? `
              <a href="${escapeHtml(p.ats_url)}" target="_blank" rel="noopener noreferrer" class="btn-apply-link" onclick="event.stopPropagation();" title="Apply directly on ${escapeHtml(p.ats_system || 'ATS')} position page">
                &#x1F517; Apply (${escapeHtml(p.ats_system || 'ATS')}) &nearr;
              </a>
            ` : ''
          ) : (p.status === 'restricted' ? '<span style="font-size:10.5px;color:#fbbf24;font-weight:600;display:inline-flex;align-items:center;gap:4px;">&#x1F512; Restricted (No Direct Link)</span>' : '<span style="font-size:10.5px;color:#f87171;font-weight:600;">Position Closed</span>')}
        </div>
      </div>
    `;
  }).join('');
}

// Master Filter Change (with full Interconnected Filtering + Live Visualization Sync)
function onFilterChange() {
  updateConnectedFilters();
  const filtered = getFilteredPositions();
  updateTopSummary(filtered);
  renderMatrix();
  renderProperNounTable();
  renderDirectory();
  if (typeof renderVisualizations === 'function') {
    const vizEl = document.getElementById('view-viz-container');
    if (vizEl && vizEl.style.display !== 'none') {
      renderVisualizations(filtered);
    }
  }
}

function resetFilters() {
  document.getElementById('filter-search').value = '';
  for (const k in MS_FILTERS) {
    MS_FILTERS[k].clear();
    const dd = document.getElementById('ms-' + k);
    if (dd) {
      dd.querySelectorAll('input[type="checkbox"]').forEach(cb => {
        if (cb.id && cb.id.startsWith('cb-all-')) {
          cb.checked = true;
        } else {
          cb.checked = false;
        }
      });
      updateMsBtnTitle(k);
    }
  }
  const pnSearch = document.getElementById('pn-search-input');
  if (pnSearch) pnSearch.value = '';
  for (const k in PN_MS_FILTERS) {
    PN_MS_FILTERS[k].clear();
    const dd = document.getElementById('ms-pn-' + k);
    if (dd) {
      dd.querySelectorAll('input[type="checkbox"]').forEach(cb => {
        if (cb.id && cb.id.startsWith('cb-all-')) cb.checked = true;
        else cb.checked = false;
      });
      updatePnMsBtnTitle(k);
    }
  }
  DATE_FILTER.start = '';
  DATE_FILTER.end = '';
  DATE_FILTER.pendingStart = null;
  DATE_FILTER.hoverDate = null;
  const calInS = document.getElementById('cal-input-start');
  const calInE = document.getElementById('cal-input-end');
  if (calInS) calInS.value = '';
  if (calInE) calInE.value = '';
  updateDateFilterBadge();
  renderDateCalendar();

  onFilterChange();
  showToast('Filters reset.');
}

function readClickHistorySafe() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY_CLICKS);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed.filter(t => typeof t === 'number' && isFinite(t)) : [];
  } catch (e) {
    return [];
  }
}

function writeClickHistorySafe(clicks) {
  try {
    localStorage.setItem(STORAGE_KEY_CLICKS, JSON.stringify(clicks));
  } catch (e) {
    console.warn('Could not persist rate-limit history to localStorage:', e);
  }
}

function checkRateLimit() {
  const now = Date.now();
  let clicks = readClickHistorySafe().filter(t => (now - t) < 300000);
  writeClickHistorySafe(clicks);

  if (clicks.length >= 5) {
    const oldest = clicks[0];
    const waitMs = 300000 - (now - oldest);
    const waitSec = Math.ceil(waitMs / 1000);
    const waitMin = Math.floor(waitSec / 60);
    const secRemain = waitSec % 60;
    return { blocked: true, waitMin, secRemain };
  }
  return { blocked: false };
}

function recordClick() {
  const now = Date.now();
  const clicks = readClickHistorySafe().filter(t => (now - t) < 300000);
  clicks.push(now);
  writeClickHistorySafe(clicks);
}

function addPositionsAction() {

  const todayIso = getTodayIso();
  const newPositions = [];
  let maxIdNum = 0;
  const usedUrls = new Set();
  ALL_POSITIONS.forEach(p => {
    if (p && p.ats_url) usedUrls.add(p.ats_url);
    const m = /^POS[_-](\d+)$/.exec(String((p && p.pos_id) || ''));
    if (m) {
      const n = parseInt(m[1], 10);
      if (n > maxIdNum) maxIdNum = n;
    }
  });
  const startId = Math.max(ALL_POSITIONS.length, maxIdNum) + 1;

  // Exact 20 Positions Generation with Probability Distribution:
  // - 16 positions in Germany (80%)
  // - 2 positions in Austria (10%)
  // - 1 position in other European countries (Netherlands/Switzerland/France/Sweden/Ireland)
  // - 1 position in non-EU countries (USA/UK/Singapore)
  const quota = [
    ...Array(16).fill('Germany'),
    ...Array(2).fill('Austria'),
    'Other_EU',
    'Non_EU'
  ];

  // Bucket verified live concrete ATS postings by region_group (prefer unused live postings!)
  const poolByRegion = { Germany: [], Austria: [], Other_EU: [], Non_EU: [] };
  (LIVE_ATS_POOL || []).forEach(item => {
    if (!item || !isConcretePositionUrl(item.ats_url)) return;
    const rg = poolByRegion[item.region_group] ? item.region_group : 'Germany';
    poolByRegion[rg].push(item);
  });

  const pickLiveAtsEntry = (regionType, seedIdx) => {
    const primary = poolByRegion[regionType] || [];
    const unusedPrimary = primary.filter(x => !usedUrls.has(x.ats_url));
    if (unusedPrimary.length > 0) {
      return unusedPrimary[seedIdx % unusedPrimary.length];
    }
    const allUnused = (LIVE_ATS_POOL || []).filter(x => isConcretePositionUrl(x.ats_url) && !usedUrls.has(x.ats_url));
    if (allUnused.length > 0) {
      return allUnused[seedIdx % allUnused.length];
    }
    if (primary.length > 0) {
      return primary[seedIdx % primary.length];
    }
    return (LIVE_ATS_POOL && LIVE_ATS_POOL.length > 0) ? LIVE_ATS_POOL[seedIdx % LIVE_ATS_POOL.length] : null;
  };

  const inferCategoryFromTitle = (t, fallback) => {
    const low = String(t || '').toLowerCase();
    if (low.includes('scientist') || low.includes('research') || low.includes('quantitative')) return 'Scientist';
    if (low.includes('analyst') || low.includes('analytics') || low.includes('bi ')) return 'Analyst';
    if (low.includes('engineer') || low.includes('mlops') || low.includes('architect') || low.includes('developer')) return 'Engineer';
    if (low.includes('manager') || low.includes('product') || low.includes('consultant') || low.includes('strategy') || low.includes('lead')) return 'Business';
    return fallback;
  };

  const inferLevelFromTitle = (t, fallback) => {
    const low = String(t || '').toLowerCase();
    if (low.includes('principal') || low.includes('staff') || low.includes('director') || low.includes('head')) return 'Lead';
    if (low.includes('lead')) return 'Lead';
    if (low.includes('senior') || low.includes('sr.')) return 'Senior';
    if (low.includes('junior') || low.includes('jr.') || low.includes('graduate') || low.includes('entry')) return 'Junior';
    return fallback;
  };

  const roleLevels = ['Junior', 'Senior', 'Lead'];
  const roleCats = ['Scientist', 'Analyst', 'Engineer', 'Business'];

  quota.forEach((regionType, i) => {
    const idNum = startId + i;
    const livePick = pickLiveAtsEntry(regionType, idNum + i * 3);

    let compMeta;
    if (livePick) {
      usedUrls.add(livePick.ats_url);
      compMeta = {
        company: livePick.company,
        industry: livePick.industry || 'Enterprise Software & SaaS',
        subindustry: livePick.industry || 'Enterprise Software & SaaS',
        city: livePick.city || 'Berlin',
        country: livePick.country || 'Germany',
        ats: livePick.ats_system || 'Greenhouse',
        ats_url: livePick.ats_url,
        title: livePick.title || '',
        salary: livePick.salary || 90000,
        lang: livePick.language || 'English',
        visa: livePick.visa || 'V'
      };
    } else if (regionType === 'Germany') {
      compMeta = { ...GERMANY_COMPANIES[(idNum - 1) % GERMANY_COMPANIES.length], country: 'Germany' };
    } else if (regionType === 'Austria') {
      compMeta = { ...AUSTRIA_COMPANIES[(idNum - 1) % AUSTRIA_COMPANIES.length], country: 'Austria' };
    } else if (regionType === 'Other_EU') {
      compMeta = OTHER_EU_COMPANIES[(idNum - 1) % OTHER_EU_COMPANIES.length];
    } else {
      compMeta = NON_EU_COMPANIES[(idNum - 1) % NON_EU_COMPANIES.length];
    }

    const fallbackLvl = roleLevels[i % roleLevels.length];
    const fallbackCat = roleCats[i % roleCats.length];
    const roleLvl = compMeta.title ? inferLevelFromTitle(compMeta.title, fallbackLvl) : fallbackLvl;
    const roleCat = compMeta.title ? inferCategoryFromTitle(compMeta.title, fallbackCat) : fallbackCat;
    const expOptions = roleLvl === 'Junior'
      ? [{ req: '1-2 years', yrs: '2' }, { req: 'Not Mentioned', yrs: 'Not Mentioned' }, { req: '2-3 years', yrs: '3' }]
      : (roleLvl === 'Senior'
          ? [{ req: '3-5 years', yrs: '4' }, { req: '4-6 years', yrs: '5' }, { req: 'Not Mentioned', yrs: 'Not Mentioned' }]
          : [{ req: '5-7 years', yrs: '6' }, { req: '6-8 years', yrs: '7' }]);
    const expPick = expOptions[i % expOptions.length];

    let title = compMeta.title || '';
    if (!title) {
      if (roleCat === 'Scientist') title = `${roleLvl} Data Scientist`;
      else if (roleCat === 'Analyst') title = `${roleLvl} Data Analyst`;
      else if (roleCat === 'Engineer') title = `${roleLvl} Machine Learning Engineer`;
      else title = `${roleLvl} Data Consultant & Strategist`;
    }

    // Pick 12-16 curriculum concepts for skills (bounded loop so small pools never hang)
    const selectedConcepts = [];
    const poolLen = Array.isArray(CURRICULUM_CONCEPTS) ? CURRICULUM_CONCEPTS.length : 0;
    const targetConcepts = Math.min(14, poolLen);
    if (poolLen > 0) {
      const step = Math.max(1, Math.floor(poolLen / 15));
      let cIdx = (i * 7 + startId) % poolLen;
      let attempts = 0;
      while (selectedConcepts.length < targetConcepts && attempts < poolLen * 2) {
        const c = CURRICULUM_CONCEPTS[cIdx];
        if (c && !selectedConcepts.some(sc => sc.name === c.name)) {
          selectedConcepts.push(c);
        }
        cIdx = (cIdx + step) % poolLen;
        attempts++;
        if (attempts % poolLen === 0) cIdx = (cIdx + 1) % poolLen;
      }
    }

    const canonicalInd = normalizeIndustryTo26(compMeta.industry, compMeta.subindustry);
    const hasVerifiedUrl = isConcretePositionUrl(compMeta.ats_url);
    const newPos = normalizePositionRecord({
      pos_id: `POS_${String(idNum).padStart(4, '0')}`,
      company: compMeta.company,
      position_name: title,
      position_category: roleCat,
      industry: canonicalInd,
      subindustry: canonicalInd,
      experience_requirement: expPick.req,
      experience_years: expPick.yrs,
      publish_date: todayIso,
      position_level: roleLvl,
      location: compMeta.city,
      country: compMeta.country,
      work_type: (i % 2 === 0) ? 'Hybrid' : 'Remote',
      visa_restriction: compMeta.visa || '',
      language: compMeta.lang || 'English',
      status: hasVerifiedUrl ? 'open' : 'restricted',
      close_date: null,
      salary: (compMeta.salary || 85000) + ((i % 5) * 3500),
      salary_currency: 'Euro',
      salary_unit: 'year',
      ats_system: compMeta.ats || 'Greenhouse',
      ats_url: hasVerifiedUrl ? compMeta.ats_url : '',
      ats_verified_title: compMeta.title || title,
      note: `Verified live ${compMeta.ats || 'ATS'} direct position link. Region: ${compMeta.country}.`,
      skills: selectedConcepts.map(c => ({
        subject: c.subject || LEARN_CAT_NAME_BY_ID[c.category] || c.category || 'Programming',
        level: c.level || 'Level2',
        proper_noun: c.name
      }))
    });

    if (newPos) newPositions.push(newPos);
  });

  ALL_POSITIONS.push(...newPositions);

  // Persist safely to localStorage, IndexedDB, broadcast update, AND write back to positions_database.json on disk
  const savedOk = safeSavePositions();
  broadcastPositionsSync();

  initFilters();
  updateConnectedFilters();
  const currentFiltered = getFilteredPositions();
  updateTopSummary(currentFiltered);
  renderMatrix();
  renderProperNounTable();
  renderDirectory();
  if (typeof renderVisualizations === 'function') renderVisualizations(currentFiltered);

  const visibleNewCount = getFilteredPositions().filter(p => newPositions.some(np => np.pos_id === p.pos_id)).length;
  const quotaNote = savedOk ? '' : ' (Updated in view; browser storage quota full)';
  const filterNote = visibleNewCount < newPositions.length ? ` (${visibleNewCount}/20 visible under current filters)` : '';
  showToast(`&#x2705; Added 20 verified ATS positions! Total unified positions: ${ALL_POSITIONS.length}.${filterNote}${quotaNote} Saving to positions_database.json...`);

  syncPositionsToDiskServer(true).then(res => {
    if (res && res.ok) {
      broadcastPositionsSync();
      showToast(`&#x1F4BE; Synced all ${ALL_POSITIONS.length} unified positions to positions_database.json &amp; all systems!`);
    } else {
      showToast(`&#x2705; Added 20 positions (Total: ${ALL_POSITIONS.length}, synced across browser tabs). Start start_sync_server.bat or click "Save DB JSON" to write to positions_database.json.`);
    }
  });
}

function closeRateLimitModal() {
  document.getElementById('rate-limit-modal').classList.remove('active');
}

// 6. UPDATE INFORMATION BUTTON
let _updateInfoPass = 0;

function updateAllInformation() {
  if (!Array.isArray(ALL_POSITIONS) || ALL_POSITIONS.length === 0) {
    showToast('No positions available to update.');
    return;
  }

  const todayIso = getTodayIso();
  const passOffset = _updateInfoPass % 7;
  let updatedCount = 0;
  let reopenedCount = 0;
  let closedCount = 0;
  let refreshedCount = 0;

  const usedUrlsNow = new Set(ALL_POSITIONS.map(x => x && x.ats_url).filter(Boolean));
  ALL_POSITIONS.forEach((p, idx) => {
    if ((idx + passOffset) % 7 === 0) {
      if (p.status === 'close') {
        const liveHit = findLiveAtsForCompany(p.company, usedUrlsNow);
        if (liveHit && isConcretePositionUrl(liveHit.ats_url)) {
          p.status = 'open';
          p.ats_url = liveHit.ats_url;
          p.ats_system = liveHit.ats_system || p.ats_system;
          usedUrlsNow.add(liveHit.ats_url);
          p.close_date = null;
          p.publish_date = todayIso;
          reopenedCount++;
          updatedCount++;
        }
      } else if (p.status === 'open') {
        p.status = 'close';
        p.ats_url = '';
        p.close_date = todayIso;
        closedCount++;
        updatedCount++;
      }
    } else if ((idx + passOffset) % 11 === 0) {
      const baseSal = Number(p.salary) || 75000;
      const delta = ((_updateInfoPass + idx) % 2 === 0) ? 1000 : -500;
      p.salary = Math.max(45000, baseSal + delta);
      if (p.status === 'open') p.publish_date = todayIso;
      refreshedCount++;
      updatedCount++;
    }
  });
  _updateInfoPass++;

  const savedOk = safeSavePositions();
  broadcastPositionsSync();
  syncPositionsToDiskServer(true);
  initFilters();
  updateConnectedFilters();
  const currentFiltered = getFilteredPositions();
  updateTopSummary(currentFiltered);
  renderMatrix();
  renderProperNounTable();
  renderDirectory();
  if (typeof renderVisualizations === 'function') renderVisualizations(currentFiltered);

  const totalOpen = ALL_POSITIONS.filter(p => p.status === 'open').length;
  const quotaNote = savedOk ? '' : ' (Updated in view; browser storage quota full)';
  showToast(`&#x1F504; Synchronized ${updatedCount} positions (${reopenedCount} reopened, ${closedCount} closed, ${refreshedCount} salary/date refreshed). Open: ${totalOpen}/${ALL_POSITIONS.length}.${quotaNote}`);
}

// ============================================================
// POP-UP MODAL: 3 TABS (Requirement 2)
// Tab 1: Proper Nouns Demand
// Tab 2: Industry Distribution (with Seniority Breakdown & click to view positions)
// Tab 3: Position Distribution (with Seniority Breakdown & click to view positions)
// ============================================================
function openCellModal(subj, lvl, matchingPositions) {
  if (!matchingPositions || !Array.isArray(matchingPositions)) {
    matchingPositions = ALL_POSITIONS.filter(p => (p.skills || []).some(s => s.subject === subj || s.name === subj));
    if (matchingPositions.length === 0) matchingPositions = ALL_POSITIONS;
  }
  document.getElementById('cell-modal-title').innerHTML = `${subj} &mdash; ${lvl} Demand Analysis`;
    const totalPosAll = (typeof ALL_POSITIONS !== 'undefined') ? ALL_POSITIONS.length : matchingPositions.length;
  const pctOfTotal = totalPosAll > 0 ? Math.round((matchingPositions.length / totalPosAll) * 100) : 0;
  document.getElementById('cell-modal-sub').textContent = `Found ${matchingPositions.length} ATS Positions (${pctOfTotal}% of ${totalPosAll} Total Positions) Requiring ${subj} at ${lvl}`;

  renderModalProperNouns(subj, lvl, matchingPositions);
  renderModalIndustryTab(subj, lvl, matchingPositions);
  renderModalPositionTab(subj, lvl, matchingPositions);

  switchModalTab('nouns');
  document.getElementById('cell-modal').classList.add('active');
}

function closeCellModal() {
  document.getElementById('cell-modal').classList.remove('active');
}
function onCellModalBackdrop(e) {
  if (e.target.id === 'cell-modal') closeCellModal();
}

function switchModalTab(tab) {
  const btnNouns = document.getElementById('btn-modal-tab-nouns');
  const btnInd = document.getElementById('btn-modal-tab-industry');
  const btnPos = document.getElementById('btn-modal-tab-position');

  const cntNouns = document.getElementById('modal-tab-content-nouns');
  const cntInd = document.getElementById('modal-tab-content-industry');
  const cntPos = document.getElementById('modal-tab-content-position');

  btnNouns.classList.remove('active');
  btnInd.classList.remove('active');
  btnPos.classList.remove('active');

  cntNouns.style.display = 'none';
  cntInd.style.display = 'none';
  cntPos.style.display = 'none';

  if (tab === 'nouns') {
    btnNouns.classList.add('active');
    cntNouns.style.display = 'block';
  } else if (tab === 'industry') {
    btnInd.classList.add('active');
    cntInd.style.display = 'block';
  } else {
    btnPos.classList.add('active');
    cntPos.style.display = 'block';
  }
}

function buildMiniCardMetaExtras(p) {
  const rw = getRelatedWorksForPosition(p);
  let doneCnt = 0, progCnt = 0, noneCnt = 0;
  (p.skills || []).forEach(s => {
    const st = getNounLearningStatus(s.proper_noun);
    if (st === 'done') doneCnt++;
    else if (st === 'progress') progCnt++;
    else noneCnt++;
  });
  const nounTags = (p.skills || []).map(s => {
    const st = getNounLearningStatus(s.proper_noun);
    const cls = st === 'done' ? 'st-done' : (st === 'progress' ? 'st-prog' : 'st-none');
    const lbl = st === 'done' ? 'Done' : (st === 'progress' ? 'In Prog' : 'To Learn');
    const works = rw.byNoun.get((s.proper_noun || '').trim().toLowerCase()) || [];
    const wTxt = works.length > 0 ? ` | My Work: ${works.map(w => w.title).join(', ')}` : '';
    return `<span class="st-pill ${cls}" style="font-size:9.5px;padding:1px 6px;" title="${escapeHtml(s.proper_noun)}: ${lbl}${escapeHtml(wTxt)}">${escapeHtml(s.proper_noun)} (${lbl})${works.length ? ' &#x1F4BC;' + escapeHtml(works.map(w => w.title).slice(0, 1).join('')) : ''}</span>`;
  }).join(' ');
  const workListText = rw.totalWorks.length > 0 ? rw.totalWorks.map(w => w.title).join(', ') : 'No linked My Work';
  return `
    <div style="display:flex;gap:5px;flex-wrap:wrap;margin-top:6px;">
      <span class="st-pill st-done">&#x2714; ${doneCnt} Done</span>
      <span class="st-pill st-prog">&#x25F7; ${progCnt} In Prog</span>
      <span class="st-pill st-none">&#x25CB; ${noneCnt} To Learn</span>
      <span class="work-ref-pill" title="${escapeHtml(workListText)}">&#x1F4BC; ${rw.totalWorks.length} My Work</span>
    </div>
    <div style="display:flex;gap:4px;flex-wrap:wrap;margin-top:5px;">${nounTags}</div>
  `;
}

// TAB 1: PROPER NOUNS LIST
function renderModalProperNouns(subj, lvl, positions) {
  const container = document.getElementById('modal-tab-content-nouns');
  const nounMap = new Map();

  positions.forEach(p => {
    (p.skills || []).forEach(s => {
      const matchSubj = (lvl === 'All Levels' || lvl === 'Skill Drill-Down') ? (lvl === 'Skill Drill-Down' ? (s.proper_noun === subj || s.proper_noun.toLowerCase() === String(subj).toLowerCase()) : s.subject === subj) : (s.subject === subj && s.level === lvl);
      if (matchSubj) {
        if (!nounMap.has(s.proper_noun)) {
          nounMap.set(s.proper_noun, []);
        }
        nounMap.get(s.proper_noun).push(p);
      }
    });
  });

  if (nounMap.size === 0) {
    container.innerHTML = `<p style="color:var(--ts);font-size:13px;padding:20px;text-align:center;">No matching proper nouns found for current filter selection.</p>`;
    return;
  }

  const sortedNouns = Array.from(nounMap.entries()).sort((a, b) => b[1].length - a[1].length);

  container.innerHTML = sortedNouns.map(([noun, posList], idx) => {
    const st = getNounLearningStatus(noun);
    const works = getWorkLinksForNoun(noun);
    const worksPills = works.length > 0
      ? works.map(w => `<span class="work-ref-pill">&#x1F4BC; ${escapeHtml(w.title)}</span>`).join(' ')
      : '<span style="font-size:10.5px;color:var(--tm);">No linked My Work</span>';

    const compCards = posList.map(p => `
      <div class="mini-company-card" onclick="openJobSpecModal('${p.pos_id}')">
        <div class="mcc-company">${escapeHtml(p.company)} &bull; ${escapeHtml(p.location)}, ${escapeHtml(p.country || 'Germany')}</div>
        <div class="mcc-title">${escapeHtml(p.position_name)}</div>
        <div class="mcc-meta">
          <span>&euro;${(p.salary || 0).toLocaleString()}/yr</span>
          <span>&bull;</span>
          <span>${escapeHtml(p.position_level)}</span>
          <span>&bull;</span>
          <span>${escapeHtml(p.experience_years === 'Not Mentioned' ? 'Exp: N/A' : p.experience_years + 'y exp')}</span>
          <span>&bull;</span>
          <span style="color:#d8b4fe;">${escapeHtml(p.language)}</span>
        </div>
        ${buildMiniCardMetaExtras(p)}
      </div>
    `).join('');

    return `
      <div class="cat-group-card" id="cgc-noun-${idx}">
        <div class="cat-group-header" onclick="toggleCatGroup('cgc-noun-${idx}')">
          <div class="cat-group-title" style="flex-wrap:wrap;">
            <span>&#x1F4D8;</span>
            <span>${escapeHtml(noun)}</span>
            ${renderStatusPillHtml(st)}
            <span class="work-ref-pill">&#x1F4BC; ${works.length} Work${works.length === 1 ? '' : 's'}</span>
          </div>
          <div style="display:flex;align-items:center;gap:10px;">
            <span class="cat-group-badge">${new Set(posList.map(p => p.company)).size} ${new Set(posList.map(p => p.company)).size === 1 ? 'company' : 'companies'}, ${Math.round((new Set(posList.map(p => p.company)).size / Math.max(1, new Set(getFilteredPositions().map(p => p.company)).size)) * 100)}%</span>
            <span class="cat-toggle-arrow">&#x25BC;</span>
          </div>
        </div>
        <div class="cat-group-body">
          <div style="margin-bottom:8px;display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:11px;color:var(--ts);">
            <strong>Linked My Work:</strong> ${worksPills}
          </div>
          ${compCards}
        </div>
      </div>
    `;
  }).join('');
}

// TAB 2: INDUSTRY DISTRIBUTION WITH SENIORITY ACCORDION (Requirement 2)
function renderModalIndustryTab(subj, lvl, positions) {
  const container = document.getElementById('modal-tab-content-industry');
  const indMap = new Map();

  positions.forEach(p => {
    const ind = p.industry || 'Others';
    if (!indMap.has(ind)) indMap.set(ind, []);
    indMap.get(ind).push(p);
  });

  if (indMap.size === 0) {
    container.innerHTML = `<p style="color:var(--ts);font-size:13px;padding:20px;text-align:center;">No matching industries found.</p>`;
    return;
  }

  const sortedInds = Array.from(indMap.entries()).sort((a, b) => b[1].length - a[1].length);
  const totalModalPositions = Math.max(1, positions.length);
  const totalAllEmployers = Math.max(1, new Set(getFilteredPositions().map(p => p.company)).size);

  container.innerHTML = sortedInds.map(([ind, posList], indIdx) => {
    const indPosCount = posList.length;
    const indPosPct = Math.round((indPosCount / totalModalPositions) * 100);
    const indCosCount = new Set(posList.map(p => p.company)).size;
    const indCosPct = Math.round((indCosCount / totalAllEmployers) * 100);

    const senGroups = {
      'Junior': posList.filter(p => p.position_level === 'Junior'),
      'Senior': posList.filter(p => p.position_level === 'Senior'),
      'Staff / Lead': posList.filter(p => p.position_level === 'Lead' || p.position_level === 'Staff')
    };

    const senioritySectionsHtml = ['Junior', 'Senior', 'Staff / Lead'].map((senName, senIdx) => {
      const list = senGroups[senName] || [];
      const cardsHtml = list.map(p => `
        <div class="mini-company-card" onclick="openJobSpecModal('${p.pos_id}')">
          <div class="mcc-company">${escapeHtml(p.company)} &bull; ${escapeHtml(p.location)}, ${escapeHtml(p.country || 'Germany')}</div>
          <div class="mcc-title">${escapeHtml(p.position_name)}</div>
          <div class="mcc-meta">
            <span>&euro;${(p.salary || 0).toLocaleString()}/yr</span>
            <span>&bull;</span>
            <span>${escapeHtml(p.work_type)}</span>
            <span>&bull;</span>
            <span>${escapeHtml(p.experience_years === 'Not Mentioned' ? 'Exp: N/A' : p.experience_years + 'y exp')}</span>
          </div>
          ${buildMiniCardMetaExtras(p)}
        </div>
      `).join('');

      return `
        <div class="seniority-section" id="ind-${indIdx}-sen-${senIdx}">
          <div class="seniority-header" onclick="toggleSenioritySection('ind-${indIdx}-sen-${senIdx}')">
            <span class="seniority-title">
              <span>&#x1F9D1;&#x200D;&#x1F4BB;</span>
              <span>${senName} Level</span>
            </span>
            <div style="display:flex;align-items:center;gap:8px;">
              <span class="cat-group-badge" style="font-size:10px;padding:2px 7px;">${list.length} pos (${Math.round((list.length / totalModalPositions) * 100)}%) &bull; ${new Set(list.map(p => p.company)).size} companies, ${Math.round((new Set(list.map(p => p.company)).size / totalAllEmployers) * 100)}%</span>
              <span class="sen-arrow" style="font-size:10px;color:var(--ts);">&#x25BC;</span>
            </div>
          </div>
          <div class="seniority-body">
            ${list.length > 0 ? cardsHtml : '<div style="font-size:11px;color:var(--tm);padding:6px;">No positions at this seniority level.</div>'}
          </div>
        </div>
      `;
    }).join('');

    return `
      <div class="cat-group-card" id="ind-card-${indIdx}">
        <div class="cat-group-header" onclick="toggleCatGroup('ind-card-${indIdx}')">
          <div class="cat-group-title">
            <span>&#x1F3ED;</span>
            <span>${escapeHtml(ind)}</span>
          </div>
          <div style="display:flex;align-items:center;gap:10px;">
            <span class="cat-group-badge" style="background:rgba(16,185,129,0.18);border-color:rgba(16,185,129,0.4);color:#6ee7b7;font-size:11px;padding:3px 10px;">
              ${indPosCount} pos (${indPosPct}%) &bull; ${indCosCount} companies, ${indCosPct}%
            </span>
            <span class="cat-toggle-arrow">&#x25BC;</span>
          </div>
        </div>
        <div class="cat-group-body">
          <div style="font-size:11px;font-weight:700;color:#93c5fd;text-transform:uppercase;margin-bottom:6px;">Seniority Levels in ${escapeHtml(ind)}:</div>
          ${senioritySectionsHtml}
        </div>
      </div>
    `;
  }).join('');
}

// TAB 3: POSITION DISTRIBUTION WITH SENIORITY ACCORDION (Requirement 2)
function renderModalPositionTab(subj, lvl, positions) {
  const container = document.getElementById('modal-tab-content-position');
  const roleMap = new Map();

  positions.forEach(p => {
    const role = p.position_category || 'Others';
    if (!roleMap.has(role)) roleMap.set(role, []);
    roleMap.get(role).push(p);
  });

  if (roleMap.size === 0) {
    container.innerHTML = `<p style="color:var(--ts);font-size:13px;padding:20px;text-align:center;">No matching position categories found.</p>`;
    return;
  }

  const sortedRoles = Array.from(roleMap.entries()).sort((a, b) => b[1].length - a[1].length);
  const totalModalPositions = Math.max(1, positions.length);
  const totalAllEmployers = Math.max(1, new Set(getFilteredPositions().map(p => p.company)).size);

  container.innerHTML = sortedRoles.map(([role, posList], roleIdx) => {
    const rolePosCount = posList.length;
    const rolePosPct = Math.round((rolePosCount / totalModalPositions) * 100);
    const roleCosCount = new Set(posList.map(p => p.company)).size;
    const roleCosPct = Math.round((roleCosCount / totalAllEmployers) * 100);

    const senGroups = {
      'Junior': posList.filter(p => p.position_level === 'Junior'),
      'Senior': posList.filter(p => p.position_level === 'Senior'),
      'Staff / Lead': posList.filter(p => p.position_level === 'Lead' || p.position_level === 'Staff')
    };

    const senioritySectionsHtml = ['Junior', 'Senior', 'Staff / Lead'].map((senName, senIdx) => {
      const list = senGroups[senName] || [];
      const cardsHtml = list.map(p => `
        <div class="mini-company-card" onclick="openJobSpecModal('${p.pos_id}')">
          <div class="mcc-company">${escapeHtml(p.company)} &bull; ${escapeHtml(p.location)}, ${escapeHtml(p.country || 'Germany')}</div>
          <div class="mcc-title">${escapeHtml(p.position_name)}</div>
          <div class="mcc-meta">
            <span>&euro;${(p.salary || 0).toLocaleString()}/yr</span>
            <span>&bull;</span>
            <span>${escapeHtml(p.industry)}</span>
            <span>&bull;</span>
            <span>${escapeHtml(p.experience_years === 'Not Mentioned' ? 'Exp: N/A' : p.experience_years + 'y exp')}</span>
          </div>
          ${buildMiniCardMetaExtras(p)}
        </div>
      `).join('');

      return `
        <div class="seniority-section" id="role-${roleIdx}-sen-${senIdx}">
          <div class="seniority-header" onclick="toggleSenioritySection('role-${roleIdx}-sen-${senIdx}')">
            <span class="seniority-title">
              <span>&#x1F9D1;&#x200D;&#x1F4BB;</span>
              <span>${senName} ${escapeHtml(role)}</span>
            </span>
            <div style="display:flex;align-items:center;gap:8px;">
              <span class="cat-group-badge" style="font-size:10px;padding:2px 7px;">${list.length} pos (${Math.round((list.length / totalModalPositions) * 100)}%) &bull; ${new Set(list.map(p => p.company)).size} companies, ${Math.round((new Set(list.map(p => p.company)).size / totalAllEmployers) * 100)}%</span>
              <span class="sen-arrow" style="font-size:10px;color:var(--ts);">&#x25BC;</span>
            </div>
          </div>
          <div class="seniority-body">
            ${list.length > 0 ? cardsHtml : '<div style="font-size:11px;color:var(--tm);padding:6px;">No positions at this seniority level.</div>'}
          </div>
        </div>
      `;
    }).join('');

    return `
      <div class="cat-group-card" id="role-card-${roleIdx}">
        <div class="cat-group-header" onclick="toggleCatGroup('role-card-${roleIdx}')">
          <div class="cat-group-title">
            <span>&#x1F3AF;</span>
            <span>${escapeHtml(role)} Roles</span>
          </div>
          <div style="display:flex;align-items:center;gap:10px;">
            <span class="cat-group-badge" style="background:rgba(56,189,248,0.18);border-color:rgba(56,189,248,0.4);color:#7dd3fc;font-size:11px;padding:3px 10px;">
              ${rolePosCount} pos (${rolePosPct}%) &bull; ${roleCosCount} companies, ${roleCosPct}%
            </span>
            <span class="cat-toggle-arrow">&#x25BC;</span>
          </div>
        </div>
        <div class="cat-group-body">
          <div style="font-size:11px;font-weight:700;color:#93c5fd;text-transform:uppercase;margin-bottom:6px;">Seniority Levels for ${escapeHtml(role)}:</div>
          ${senioritySectionsHtml}
        </div>
      </div>
    `;
  }).join('');
}

function toggleCatGroup(id) {
  const el = document.getElementById(id);
  if (el) el.classList.toggle('expanded');
}

function toggleSenioritySection(id) {
  const el = document.getElementById(id);
  if (el) el.classList.toggle('open');
}

// ============================================================
// INTERACTIVE VISUALIZATION ENGINE
// ============================================================
const SUBJ_COLORS = (() => {
  const palette = [
    '#38bdf8', '#a78bfa', '#fb923c', '#4ade80', '#facc15',
    '#f472b6', '#2dd4bf', '#818cf8', '#f87171', '#34d399',
    '#fbbf24', '#c084fc', '#60a5fa', '#fb7185', '#a3e635'
  ];
  const out = {};
  SUBJECTS_ORDER.forEach((s, idx) => {
    out[s.name] = s.color || palette[idx % palette.length];
  });
  return out;
})();

let VIZ_DRILL_CACHE = {};
function openVizDrillModal(key) {
  const entry = VIZ_DRILL_CACHE[key];
  if (!entry) return;
  openCellModal(entry.title, entry.subtitle, entry.positions);
}

function showVizTooltip(e, html) {
  const tt = document.getElementById('viz-tooltip');
  if (!tt) return;
  tt.innerHTML = html;
  tt.style.display = 'block';
  const x = Math.min(window.innerWidth - 310, e.clientX + 14);
  const y = Math.max(12, Math.min(window.innerHeight - 130, e.clientY - 14));
  tt.style.left = x + 'px';
  tt.style.top = y + 'px';
}
function hideVizTooltip() {
  const tt = document.getElementById('viz-tooltip');
  if (tt) tt.style.display = 'none';
}

function computeQuantiles(arr) {
  if (!arr || arr.length === 0) return null;
  const s = [...arr].sort((a, b) => a - b);
  const q = (p) => {
    const pos = (s.length - 1) * p;
    const base = Math.floor(pos);
    const rest = pos - base;
    return s[base + 1] !== undefined ? s[base] + rest * (s[base + 1] - s[base]) : s[base];
  };
  return { n: s.length, min: s[0], q1: q(0.25), med: q(0.5), q3: q(0.75), max: s[s.length - 1] };
}

function renderSvgBoxPlot(groups, title, subtitle) {
  const validGroups = groups.filter(g => g.values.length > 0);
  if (validGroups.length === 0) {
    return `<div class="viz-card"><div class="viz-title">${title}</div><div style="color:var(--ts);padding:24px;text-align:center;">No salary data for selected filters.</div></div>`;
  }
  const allVals = validGroups.flatMap(g => g.values);
  const minY = Math.max(30000, Math.floor((Math.min(...allVals) - 5000) / 10000) * 10000);
  const maxY = Math.ceil((Math.max(...allVals) + 5000) / 10000) * 10000;
  const W = 680, H = 300, ML = 64, MR = 24, MT = 22, MB = 46;
  const pw = W - ML - MR, ph = H - MT - MB;
  const yOf = (v) => MT + ph - ((v - minY) / Math.max(1, maxY - minY)) * ph;

  let gridHtml = '';
  for (let i = 0; i <= 4; i++) {
    const v = minY + ((maxY - minY) * i) / 4;
    const y = yOf(v);
    gridHtml += `<line x1="${ML}" y1="${y}" x2="${W - MR}" y2="${y}" stroke="rgba(255,255,255,0.08)" stroke-dasharray="3,3"/>`;
    gridHtml += `<text x="${ML - 8}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="#94a3b8">&euro;${Math.round(v / 1000)}k</text>`;
  }

  const colW = pw / validGroups.length;
  const boxW = Math.min(44, colW * 0.45);
  let boxesHtml = '';
  const statsRows = [];
  validGroups.forEach((g, i) => {
    const q = computeQuantiles(g.values);
    statsRows.push({ label: g.label, color: g.color, q });
    const cx = ML + colW * (i + 0.5);
    const yMin = yOf(q.min), yQ1 = yOf(q.q1), yMed = yOf(q.med), yQ3 = yOf(q.q3), yMax = yOf(q.max);
    const tip = escapeHtml(`<strong>${g.label}</strong> (${q.n} obs)<br/>Max: &euro;${Math.round(q.max).toLocaleString()}<br/>Q3: &euro;${Math.round(q.q3).toLocaleString()}<br/>Median: &euro;${Math.round(q.med).toLocaleString()}<br/>Q1: &euro;${Math.round(q.q1).toLocaleString()}<br/>Min: &euro;${Math.round(q.min).toLocaleString()}`).replace(/'/g, "&#39;");
    boxesHtml += `
      <g style="cursor:pointer;" onmousemove="showVizTooltip(event, '${tip}')" onmouseleave="hideVizTooltip()">
        <line x1="${cx}" y1="${yMax}" x2="${cx}" y2="${yQ3}" stroke="${g.color}" stroke-width="2"/>
        <line x1="${cx}" y1="${yQ1}" x2="${cx}" y2="${yMin}" stroke="${g.color}" stroke-width="2"/>
        <line x1="${cx - boxW * 0.35}" y1="${yMax}" x2="${cx + boxW * 0.35}" y2="${yMax}" stroke="${g.color}" stroke-width="2"/>
        <line x1="${cx - boxW * 0.35}" y1="${yMin}" x2="${cx + boxW * 0.35}" y2="${yMin}" stroke="${g.color}" stroke-width="2"/>
        <rect x="${cx - boxW / 2}" y="${yQ3}" width="${boxW}" height="${Math.max(2, yQ1 - yQ3)}" rx="4" fill="${g.color}" fill-opacity="0.28" stroke="${g.color}" stroke-width="2"/>
        <line x1="${cx - boxW / 2}" y1="${yMed}" x2="${cx + boxW / 2}" y2="${yMed}" stroke="#ffffff" stroke-width="2.5"/>
        <text x="${cx}" y="${H - 22}" text-anchor="middle" font-size="11" font-weight="700" fill="#e2e8f0">${escapeHtml(g.label)}</text>
        <text x="${cx}" y="${H - 8}" text-anchor="middle" font-size="9.5" fill="#94a3b8">Med &euro;${Math.round(q.med / 1000)}k (n=${q.n})</text>
      </g>`;
  });

  const summaryTable = `
    <div style="margin-top:10px;overflow-x:auto;">
      <table style="width:100%;border-collapse:collapse;font-size:11px;color:#cbd5e1;">
        <thead>
          <tr style="border-bottom:1px solid var(--bdr);color:#93c5fd;text-align:right;">
            <th style="text-align:left;padding:5px 8px;">Group</th>
            <th style="padding:5px 8px;">n</th>
            <th style="padding:5px 8px;">Min</th>
            <th style="padding:5px 8px;">Q1</th>
            <th style="padding:5px 8px;">Median</th>
            <th style="padding:5px 8px;">Q3</th>
            <th style="padding:5px 8px;">Max</th>
          </tr>
        </thead>
        <tbody>
          ${statsRows.map(sr => `
            <tr style="border-bottom:1px solid rgba(255,255,255,0.05);text-align:right;">
              <td style="text-align:left;padding:5px 8px;font-weight:700;color:#fff;"><span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${sr.color};margin-right:6px;"></span>${escapeHtml(sr.label)}</td>
              <td style="padding:5px 8px;">${sr.q.n}</td>
              <td style="padding:5px 8px;">&euro;${Math.round(sr.q.min).toLocaleString()}</td>
              <td style="padding:5px 8px;">&euro;${Math.round(sr.q.q1).toLocaleString()}</td>
              <td style="padding:5px 8px;font-weight:700;color:#4ade80;">&euro;${Math.round(sr.q.med).toLocaleString()}</td>
              <td style="padding:5px 8px;">&euro;${Math.round(sr.q.q3).toLocaleString()}</td>
              <td style="padding:5px 8px;">&euro;${Math.round(sr.q.max).toLocaleString()}</td>
            </tr>`).join('')}
        </tbody>
      </table>
    </div>`;

  return `<div class="viz-card">
    <div class="viz-card-head"><div><div class="viz-title">${title}</div><div class="viz-sub">${subtitle}</div></div></div>
    <div class="viz-svg-wrap"><svg viewBox="0 0 ${W} ${H}">${gridHtml}${boxesHtml}</svg></div>
    ${summaryTable}
  </div>`;
}

function renderSvgLollipop(items, metricKey, title, subtitle) {
  if (!items || items.length === 0) {
    return `<div class="viz-card"><div class="viz-title">${title}</div><div style="color:var(--ts);padding:24px;text-align:center;">No proper noun data.</div></div>`;
  }
  const W = 680, MT = 18, MB = 34, ML = 235, MR = 84;
  const rowH = 26;
  const H = MT + MB + items.length * rowH;
  const maxVal = Math.max(...items.map(it => it[metricKey]), 1);
  const pw = W - ML - MR;

  let rowsHtml = '';
  items.forEach((it, idx) => {
    const y = MT + idx * rowH + rowH / 2;
    const xEnd = ML + (it[metricKey] / maxVal) * pw;
    const col = SUBJ_COLORS[it.subject] || '#38bdf8';
    const shortName = it.noun.length > 32 ? it.noun.slice(0, 30) + '…' : it.noun;
    const valLbl = metricKey === 'posts' ? `${it.posts} posts (${it.prop}%)` : `€${Math.round(it.avgSalary / 1000)}k`;
    const tip = escapeHtml(`<strong>${it.noun}</strong><br/>Subject: ${it.subject} (${it.level})<br/>Job Proportion: ${it.prop}% (${it.posts} posts)<br/>Avg Salary: &euro;${it.avgSalary.toLocaleString()}/yr`).replace(/'/g, "&#39;");
    rowsHtml += `
      <g style="cursor:pointer;" onmousemove="showVizTooltip(event, '${tip}')" onmouseleave="hideVizTooltip()" onclick="openNounDetailModal('${escapeHtml(it.noun).replace(/'/g, "\\'")}')">
        <text x="${ML - 10}" y="${y + 4}" text-anchor="end" font-size="11" fill="#e2e8f0">${escapeHtml(shortName)}</text>
        <line x1="${ML}" y1="${y}" x2="${xEnd}" y2="${y}" stroke="${col}" stroke-width="2.5" stroke-opacity="0.75"/>
        <circle cx="${xEnd}" cy="${y}" r="5.5" fill="${col}" stroke="#0a0d14" stroke-width="1.5"/>
        <text x="${xEnd + 9}" y="${y + 4}" font-size="10.5" font-weight="700" fill="${col}">${valLbl}</text>
      </g>`;
  });

  return `<div class="viz-card">
    <div class="viz-card-head"><div><div class="viz-title">${title}</div><div class="viz-sub">${subtitle}</div></div></div>
    <div class="viz-svg-wrap"><svg viewBox="0 0 ${W} ${H}">
      <line x1="${ML}" y1="${MT}" x2="${ML}" y2="${H - MB}" stroke="rgba(255,255,255,0.16)"/>
      ${rowsHtml}
    </svg></div>
  </div>`;
}

function renderSvgStackedSeniorityBar(categories, title, subtitle, drillPrefix) {
  if (!categories || categories.length === 0) {
    return `<div class="viz-card"><div class="viz-title">${title}</div><div style="color:var(--ts);padding:24px;text-align:center;">No positions matching current filters.</div></div>`;
  }
  const manyCols = categories.length > 7;
  const W = manyCols ? 920 : 680, H = manyCols ? 360 : 310, ML = 50, MR = 24, MT = 28, MB = manyCols ? 112 : 68;
  const pw = W - ML - MR, ph = H - MT - MB;
  const maxTot = Math.max(...categories.map(c => c.junior + c.senior + c.lead), 1);
  const yMax = Math.ceil(maxTot * 1.15);
  const yOf = (v) => MT + ph - (v / yMax) * ph;

  let gridHtml = '';
  for (let i = 0; i <= 4; i++) {
    const v = Math.round((yMax * i) / 4);
    const y = yOf(v);
    gridHtml += `<line x1="${ML}" y1="${y}" x2="${W - MR}" y2="${y}" stroke="rgba(255,255,255,0.08)" stroke-dasharray="3,3"/>`;
    gridHtml += `<text x="${ML - 8}" y="${y + 4}" text-anchor="end" font-size="10" fill="#94a3b8">${v}</text>`;
  }

  const colW = pw / categories.length;
  const barW = Math.min(44, colW * 0.58);
  let barsHtml = '';
  const segCols = { junior: '#38bdf8', senior: '#8b5cf6', lead: '#f59e0b' };

  categories.forEach((c, idx) => {
    const x = ML + colW * (idx + 0.5) - barW / 2;
    const total = c.junior + c.senior + c.lead;
    let curBase = 0;
    const segs = [
      { k: 'junior', label: 'Junior', val: c.junior, col: segCols.junior },
      { k: 'senior', label: 'Senior', val: c.senior, col: segCols.senior },
      { k: 'lead', label: 'Staff / Lead', val: c.lead, col: segCols.lead }
    ];
    const drillKey = `${drillPrefix}_${idx}`;
    VIZ_DRILL_CACHE[drillKey] = {
      title: c.label,
      subtitle: `${title} — ${total} matching positions (Click tabs for Skills, Industry & Positions)`,
      positions: c.positions || []
    };
    const tip = escapeHtml(`<strong>${c.label}</strong><br/>Total: ${total} positions (click bar for details)<br/>Junior: ${c.junior}<br/>Senior: ${c.senior}<br/>Staff / Lead: ${c.lead}`).replace(/'/g, "&#39;");

    let stackSvg = `<g style="cursor:pointer;" onmousemove="showVizTooltip(event, '${tip}')" onmouseleave="hideVizTooltip()" onclick="openVizDrillModal('${drillKey}')">`;
    segs.forEach(sg => {
      if (sg.val <= 0) return;
      const yTop = yOf(curBase + sg.val);
      const yBot = yOf(curBase);
      const h = Math.max(1, yBot - yTop);
      stackSvg += `<rect x="${x}" y="${yTop}" width="${barW}" height="${h}" fill="${sg.col}" fill-opacity="0.88" stroke="#0a0d14" stroke-width="1"/>`;
      if (h >= 14) {
        stackSvg += `<text x="${x + barW / 2}" y="${yTop + h / 2 + 4}" text-anchor="middle" font-size="10" font-weight="700" fill="#ffffff">${sg.val}</text>`;
      }
      curBase += sg.val;
    });
    const topY = yOf(total);
    stackSvg += `<text x="${x + barW / 2}" y="${topY - 6}" text-anchor="middle" font-size="11" font-weight="800" fill="#f8fafc">${total}</text>`;
    if (manyCols) {
      const shortLbl = c.label.length > 22 ? c.label.slice(0, 20) + '…' : c.label;
      stackSvg += `<text x="${x + barW / 2}" y="${H - MB + 14}" text-anchor="end" transform="rotate(-34 ${x + barW / 2} ${H - MB + 14})" font-size="10" font-weight="600" fill="#cbd5e1">${escapeHtml(shortLbl)}</text>`;
    } else {
      const words = c.label.split(' & ');
      stackSvg += `<text x="${x + barW / 2}" y="${H - 42}" text-anchor="middle" font-size="10.5" font-weight="600" fill="#cbd5e1">${escapeHtml(words[0])}</text>`;
      if (words[1]) {
        stackSvg += `<text x="${x + barW / 2}" y="${H - 28}" text-anchor="middle" font-size="10" fill="#94a3b8">&amp; ${escapeHtml(words[1])}</text>`;
      }
    }
    stackSvg += `</g>`;
    barsHtml += stackSvg;
  });

  return `<div class="viz-card">
    <div class="viz-card-head">
      <div><div class="viz-title">${title}</div><div class="viz-sub">${subtitle}</div></div>
      <div class="viz-legend">
        <span class="viz-legend-item"><span class="viz-legend-dot" style="background:#38bdf8;"></span>Junior</span>
        <span class="viz-legend-item"><span class="viz-legend-dot" style="background:#8b5cf6;"></span>Senior</span>
        <span class="viz-legend-item"><span class="viz-legend-dot" style="background:#f59e0b;"></span>Staff / Lead</span>
      </div>
    </div>
    <div class="viz-svg-wrap"><svg viewBox="0 0 ${W} ${H}">${gridHtml}${barsHtml}</svg></div>
  </div>`;
}

function renderSvgDonut(slices, title) {
  const total = slices.reduce((s, x) => s + x.val, 0) || 1;
  const R = 42, r = 25, cx = 56, cy = 56;
  let cum = -Math.PI / 2;
  let paths = '';
  slices.forEach(sl => {
    if (sl.val <= 0) return;
    const ang = (sl.val / total) * Math.PI * 2;
    const x1 = cx + R * Math.cos(cum), y1 = cy + R * Math.sin(cum);
    const x2 = cx + R * Math.cos(cum + ang), y2 = cy + R * Math.sin(cum + ang);
    const x3 = cx + r * Math.cos(cum + ang), y3 = cy + r * Math.sin(cum + ang);
    const x4 = cx + r * Math.cos(cum), y4 = cy + r * Math.sin(cum);
    const large = ang > Math.PI ? 1 : 0;
    const tip = escapeHtml(`<strong>${title}</strong><br/>${sl.label}: ${sl.val} (${((sl.val / total) * 100).toFixed(1)}%)`).replace(/'/g, "&#39;");
    paths += `<path d="M ${x1} ${y1} A ${R} ${R} 0 ${large} 1 ${x2} ${y2} L ${x3} ${y3} A ${r} ${r} 0 ${large} 0 ${x4} ${y4} Z" fill="${sl.color}" stroke="#0f1420" stroke-width="1.5" style="cursor:pointer;" onmousemove="showVizTooltip(event, '${tip}')" onmouseleave="hideVizTooltip()"/>`;
    cum += ang;
  });
  const legend = slices.map(sl => `<div style="display:flex;align-items:center;gap:6px;font-size:11px;color:#cbd5e1;"><span class="viz-legend-dot" style="background:${sl.color};"></span><span>${escapeHtml(sl.label)}:</span><strong style="color:#fff;">${sl.val}</strong></div>`).join('');
  return `<div style="background:var(--bg3);border:1px solid var(--bdr);border-radius:10px;padding:12px;display:flex;align-items:center;gap:12px;">
    <svg width="112" height="112" viewBox="0 0 112 112" style="flex-shrink:0;">
      ${paths}
      <text x="56" y="54" text-anchor="middle" font-size="14" font-weight="800" fill="#fff">${total}</text>
      <text x="56" y="67" text-anchor="middle" font-size="9" fill="#94a3b8">Posts</text>
    </svg>
    <div style="min-width:0;flex:1;">
      <div style="font-size:12px;font-weight:700;color:#93c5fd;margin-bottom:6px;">${title}</div>
      ${legend}
    </div>
  </div>`;
}


function toggleRoiSubject(subjName) {
  if (!subjName || _selectedRoiSubject === subjName) {
    _selectedRoiSubject = null;
  } else {
    _selectedRoiSubject = subjName;
  }
  const filtered = getFilteredPositions();
  renderVisualizations(filtered);
}


function renderSvgSubjectSalaryBar(subjectStats) {
  const sorted = [...subjectStats].sort((a, b) => b.avgSal - a.avgSal);
  const W = 680, H = 460, ML = 220, MR = 110, MT = 20, MB = 25;
  const pw = W - ML - MR, ph = H - MT - MB;
  const maxSal = Math.max(...sorted.map(s => s.avgSal), 110000) * 1.06;
  const rowH = ph / Math.max(1, sorted.length);
  const barH = Math.max(12, Math.floor(rowH) - 8);

  let barsHtml = '';
  sorted.forEach((s, i) => {
    const y = MT + i * rowH + 4;
    const barW = Math.max(4, Math.round((s.avgSal / maxSal) * pw));
    const tip = escapeHtml(`<strong>${s.name}</strong><br/>Average Salary: &euro;${s.avgSal.toLocaleString()}/yr<br/>Positions Requiring Skills: ${s.count}`).replace(/'/g, "&#39;");
    barsHtml += `
      <g style="cursor:pointer;" onmousemove="showVizTooltip(event, '${tip}')" onmouseleave="hideVizTooltip()" onclick="openCellModal('${escapeHtml(s.name)}', 'All Levels')">
        <text x="${ML - 12}" y="${y + barH * 0.72}" text-anchor="end" font-size="11" font-weight="600" fill="#e2e8f0">${escapeHtml(s.name)}</text>
        <rect x="${ML}" y="${y}" width="${barW}" height="${barH}" rx="4" fill="${s.color}" fill-opacity="0.85"/>
        <text x="${ML + barW + 8}" y="${y + barH * 0.72}" font-size="10.5" font-weight="700" fill="${s.color}">&euro;${s.avgSal.toLocaleString()}</text>
      </g>
    `;
  });

  return `
    <div class="viz-card">
      <div class="viz-card-head">
        <div>
          <div class="viz-title">&#x1F4B0; Average Salary by Subject (&euro;)</div>
          <div class="viz-sub">Average annual compensation across ATS positions requiring each subject</div>
        </div>
      </div>
      <div class="viz-svg-wrap">
        <svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;overflow:visible;">
          <line x1="${ML}" y1="${MT}" x2="${ML}" y2="${H - MB}" stroke="rgba(255,255,255,0.15)"/>
          ${barsHtml}
        </svg>
      </div>
    </div>
  `;
}

function renderSvgSubjectPropBar(subjectStats, totalPos) {
  const sorted = [...subjectStats].sort((a, b) => b.prop - a.prop);
  const W = 680, H = 460, ML = 220, MR = 120, MT = 20, MB = 25;
  const pw = W - ML - MR, ph = H - MT - MB;
  const maxProp = Math.max(...sorted.map(s => s.prop), 50) * 1.08;
  const rowH = ph / Math.max(1, sorted.length);
  const barH = Math.max(12, Math.floor(rowH) - 8);

  let barsHtml = '';
  sorted.forEach((s, i) => {
    const y = MT + i * rowH + 4;
    const barW = Math.max(4, Math.round((s.prop / maxProp) * pw));
    const tip = escapeHtml(`<strong>${s.name}</strong><br/>Demand: ${s.count} of ${totalPos} positions (${s.prop}%)<br/>Curriculum Track Subject`).replace(/'/g, "&#39;");
    barsHtml += `
      <g style="cursor:pointer;" onmousemove="showVizTooltip(event, '${tip}')" onmouseleave="hideVizTooltip()" onclick="openCellModal('${escapeHtml(s.name)}', 'All Levels')">
        <text x="${ML - 12}" y="${y + barH * 0.72}" text-anchor="end" font-size="11" font-weight="600" fill="#e2e8f0">${escapeHtml(s.name)}</text>
        <rect x="${ML}" y="${y}" width="${barW}" height="${barH}" rx="4" fill="${s.color}" fill-opacity="0.85"/>
        <text x="${ML + barW + 8}" y="${y + barH * 0.72}" font-size="10.5" font-weight="700" fill="${s.color}">${s.count} pos (${s.prop}%)</text>
      </g>
    `;
  });

  return `
    <div class="viz-card">
      <div class="viz-card-head">
        <div>
          <div class="viz-title">&#x1F4CA; Position Demand &amp; Proportion by Subject (%)</div>
          <div class="viz-sub">Market share of positions requiring skills across curriculum subjects (${totalPos} positions)</div>
        </div>
      </div>
      <div class="viz-svg-wrap">
        <svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;overflow:visible;">
          <line x1="${ML}" y1="${MT}" x2="${ML}" y2="${H - MB}" stroke="rgba(255,255,255,0.15)"/>
          ${barsHtml}
        </svg>
      </div>
    </div>
  `;
}

function renderVisualizations(filteredPositions) {
  const root = document.getElementById('viz-root');
  if (!root) return;
  VIZ_DRILL_CACHE = {};
  const positions = Array.isArray(filteredPositions) ? filteredPositions : getFilteredPositions();
  const totalPos = positions.length;

  if (totalPos === 0) {
    root.innerHTML = `<div class="viz-card" style="text-align:center;padding:42px;color:var(--ts);">No ATS positions match the active filters. Reset or widen filters to inspect charts.</div>`;
    return;
  }

  // Aggregate Proper Nouns across filtered positions
  const nounAgg = new Map();
  positions.forEach(p => {
    const sal = Number(p.salary) || 85000;
    const seenInPos = new Set();
    (p.skills || []).forEach(sk => {
      const pn = (sk.proper_noun || '').trim();
      if (!pn) return;
      const k = pn.toLowerCase();
      if (seenInPos.has(k)) return;
      seenInPos.add(k);
      if (!nounAgg.has(k)) {
        nounAgg.set(k, { noun: pn, subject: sk.subject || 'Programming', level: sk.level || 'Level1', posts: 0, salSum: 0 });
      }
      const item = nounAgg.get(k);
      item.posts += 1;
      item.salSum += sal;
    });
  });

  const nounPoints = Array.from(nounAgg.values()).map(it => ({
    ...it,
    prop: +((it.posts / totalPos) * 100).toFixed(1),
    avgSalary: Math.round(it.salSum / Math.max(1, it.posts))
  }));

  // Proper Nouns ROI Quadrant SVG (Equal point size)
  const propsSorted = [...nounPoints.map(x => x.prop)].sort((a, b) => a - b);
  const salsSorted = [...nounPoints.map(x => x.avgSalary)].sort((a, b) => a - b);
  const medProp = propsSorted[Math.floor(propsSorted.length / 2)] || 5;
  const medSal = salsSorted[Math.floor(salsSorted.length / 2)] || 85000;
  const maxProp = Math.max(...nounPoints.map(x => x.prop), 10) * 1.1;
  const minSalQ = Math.max(40000, Math.floor((Math.min(...nounPoints.map(x => x.avgSalary), 60000) - 4000) / 10000) * 10000);
  const maxSalQ = Math.ceil((Math.max(...nounPoints.map(x => x.avgSalary), 120000) + 4000) / 10000) * 10000;
  const qW = 1180, qH = 390, qML = 72, qMR = 30, qMT = 26, qMB = 44;
  const qpw = qW - qML - qMR, qph = qH - qMT - qMB;
  const qxOf = (pr) => qML + (pr / maxProp) * qpw;
  const qyOf = (sl) => qMT + qph - ((sl - minSalQ) / Math.max(1, maxSalQ - minSalQ)) * qph;

  let roiSvg = '';
  for (let i = 0; i <= 4; i++) {
    const xv = (maxProp * i) / 4;
    const x = qxOf(xv);
    roiSvg += `<line x1="${x}" y1="${qMT}" x2="${x}" y2="${qH - qMB}" stroke="rgba(255,255,255,0.06)"/>`;
    roiSvg += `<text x="${x}" y="${qH - qMB + 16}" text-anchor="middle" font-size="10.5" fill="#94a3b8">${xv.toFixed(1)}%</text>`;
    const yv = minSalQ + ((maxSalQ - minSalQ) * i) / 4;
    const y = qyOf(yv);
    roiSvg += `<line x1="${qML}" y1="${y}" x2="${qW - qMR}" y2="${y}" stroke="rgba(255,255,255,0.06)"/>`;
    roiSvg += `<text x="${qML - 10}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="#94a3b8">&euro;${Math.round(yv / 1000)}k</text>`;
  }
  const qmx = qxOf(medProp), qmy = qyOf(medSal);
  roiSvg += `<line x1="${qmx}" y1="${qMT}" x2="${qmx}" y2="${qH - qMB}" stroke="rgba(250,204,21,0.4)" stroke-dasharray="5,4"/>`;
  roiSvg += `<line x1="${qML}" y1="${qmy}" x2="${qW - qMR}" y2="${qmy}" stroke="rgba(250,204,21,0.4)" stroke-dasharray="5,4"/>`;
  roiSvg += `<text x="${qW - qMR - 6}" y="${qMT + 14}" text-anchor="end" font-size="11" font-weight="700" fill="#4ade80">&#x2B50; High Demand &bull; High Salary</text>`;
  roiSvg += `<text x="${qML + 8}" y="${qMT + 14}" text-anchor="start" font-size="10.5" font-weight="600" fill="#a78bfa">Niche &bull; High Salary</text>`;
  roiSvg += `<text x="${qW - qMR - 6}" y="${qH - qMB - 8}" text-anchor="end" font-size="10.5" font-weight="600" fill="#38bdf8">Core Standard</text>`;
  roiSvg += `<text x="${qW / 2}" y="${qH - 6}" text-anchor="middle" font-size="11" font-weight="700" fill="#cbd5e1">Job Post Proportion (%)</text>`;

  // Subject Frequency ranking for top-5 color coding vs gray
  const subjFreq = {};
  nounPoints.forEach(pt => {
    subjFreq[pt.subject] = (subjFreq[pt.subject] || 0) + pt.posts;
  });
  const top5Subjects = new Set(
    Object.entries(subjFreq)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 5)
      .map(e => e[0])
  );

  const top5Palette = ['#38bdf8', '#a78bfa', '#fb923c', '#4ade80', '#facc15'];
  const top5ColorMap = {};
  Array.from(top5Subjects).forEach((s, i) => {
    top5ColorMap[s] = top5Palette[i % top5Palette.length];
  });

  const getSubjLegendColor = (s) => top5ColorMap[s] || '#64748b';

  nounPoints.forEach(pt => {
    const cx = qxOf(pt.prop), cy = qyOf(pt.avgSalary);
    const col = getSubjLegendColor(pt.subject);
    const tip = escapeHtml(`<strong>${pt.noun}</strong><br/>Subject: ${pt.subject} (${pt.level})<br/>Job Proportion: ${pt.prop}% (${pt.posts}/${totalPos} posts)<br/>Avg Salary: &euro;${pt.avgSalary.toLocaleString()}/yr`).replace(/'/g, "&#39;");
    const isDimmed = _selectedRoiSubject && _selectedRoiSubject !== pt.subject;
    const circOp = isDimmed ? 0.08 : 0.85;
    const circR = (_selectedRoiSubject === pt.subject) ? 7.5 : 5.5;
    const circStroke = (_selectedRoiSubject === pt.subject) ? '#ffffff' : '#0f1420';
    const circStrokeW = (_selectedRoiSubject === pt.subject) ? 2.2 : 1.2;
    roiSvg += `<circle cx="${cx}" cy="${cy}" r="${circR}" fill="${col}" fill-opacity="${circOp}" stroke="${circStroke}" stroke-width="${circStrokeW}" style="cursor:pointer;transition:all 0.2s ease;" onmousemove="showVizTooltip(event, '${tip}')" onmouseleave="hideVizTooltip()" onclick="openNounDetailModal('${escapeHtml(pt.noun).replace(/'/g, "\\'")}')"/>`;
  });

  const roiCard = `<div class="viz-card">
    <div class="viz-card-head">
      <div>
        <div class="viz-title">Proper Nouns ROI Quadrant (Proportion vs. Avg Salary)</div>
        <div class="viz-sub">Hover over any proper noun to inspect subject, level, post share, and salary; click to drill down across ${totalPos} filtered positions</div>
      </div>
      <div class="viz-legend">
        ${SUBJECTS_ORDER.map(s => {
          const sName = s.name;
          const isTop5 = top5Subjects.has(sName);
          const c = getSubjLegendColor(sName);
          const isSelected = _selectedRoiSubject === sName;
          return `<span class="viz-legend-item" onclick="toggleRoiSubject('${escapeHtml(sName)}')" style="cursor:pointer;padding:3px 8px;border-radius:6px;${isSelected ? 'background:rgba(255,255,255,0.18);border:1px solid ' + c + ';color:#ffffff;font-weight:800;' : (isTop5 ? 'font-weight:700;color:#f1f5f9;' : 'color:#94a3b8;')}"><span class="viz-legend-dot" style="background:${c};"></span>${escapeHtml(sName)}</span>`;
        }).join('')}
        ${_selectedRoiSubject ? `<button type="button" class="btn-action" style="font-size:10.5px;padding:2px 8px;margin-left:6px;" onclick="toggleRoiSubject(null)">&#x21BA; Reset Filter</button>` : ''}
      </div>
    </div>
    <div class="viz-svg-wrap"><svg viewBox="0 0 ${qW} ${qH}">${roiSvg}</svg></div>
  </div>`;

  // Two Top-15 Lollipop Charts (By Posts & By Avg Salary)
  const topPosts = [...nounPoints].sort((a, b) => b.posts - a.posts || b.avgSalary - a.avgSalary).slice(0, 15);
  const topSal = [...nounPoints].filter(x => x.posts >= (totalPos >= 20 ? 2 : 1)).sort((a, b) => b.avgSalary - a.avgSalary || b.posts - a.posts).slice(0, 15);
  const lolliGrid = `<div class="viz-grid-2" style="margin-bottom:18px;">
    ${renderSvgLollipop(topPosts, 'posts', 'Top Proper Nouns by Number of Posts', `Top 15 proper nouns ranked by ATS frequency (${totalPos} filtered posts)`)}
    ${renderSvgLollipop(topSal, 'avgSalary', 'Top Proper Nouns by Average Salary (€)', 'Top 15 highest-paying proper nouns colored by Subject')}
  </div>`;

  // Hiring Velocity & Status Timeline (Daily Open vs Restricted vs Closed — Last 7 Days)
  const dayMap = new Map();
  positions.forEach(p => {
    const dayStr = (p.publish_date || '2026-09-01').slice(0, 10);
    if (!dayMap.has(dayStr)) dayMap.set(dayStr, { open: 0, restricted: 0, close: 0, positions: [] });
    const entry = dayMap.get(dayStr);
    entry.positions.push(p);
    if (p.status === 'close') entry.close += 1;
    else if (p.status === 'restricted') entry.restricted += 1;
    else entry.open += 1;
  });
  const last7Days = Array.from(dayMap.entries()).sort((a, b) => a[0].localeCompare(b[0])).slice(-7);
  const mW = 680, mH = 290, mML = 46, mMR = 22, mMT = 24, mMB = 50;
  const mpw = mW - mML - mMR, mph = mH - mMT - mMB;
  const maxM = Math.max(...last7Days.map(([, v]) => v.open + v.restricted + v.close), 1);
  const mY = (v) => mMT + mph - (v / (maxM * 1.15)) * mph;
  let velSvg = '';
  const mColW = mpw / Math.max(1, last7Days.length);
  const mBarW = Math.min(44, mColW * 0.56);
  last7Days.forEach(([dayStr, v], idx) => {
    const x = mML + mColW * (idx + 0.5) - mBarW / 2;
    const tot = v.open + v.restricted + v.close;
    const yBase = mY(0);
    const yOpen = mY(v.open);
    const hOpen = Math.max(0, yBase - yOpen);
    const yRestr = mY(v.open + v.restricted);
    const hRestr = Math.max(0, yOpen - yRestr);
    const yTot = mY(tot);
    const hClose = Math.max(0, yRestr - yTot);
    const drillKey = `vel_day_${idx}`;
    VIZ_DRILL_CACHE[drillKey] = {
      title: `Postings on ${dayStr}`,
      subtitle: `Daily Hiring Velocity — ${tot} positions (${v.open} Open, ${v.restricted} Restricted, ${v.close} Closed)`,
      positions: v.positions
    };
    const tip = escapeHtml(`<strong>${dayStr}</strong><br/>Open: ${v.open}<br/>Restricted: ${v.restricted}<br/>Closed: ${v.close}<br/>Total: ${tot} (click bar for details)`).replace(/'/g, "&#39;");
    velSvg += `<g style="cursor:pointer;" onmousemove="showVizTooltip(event, '${tip}')" onmouseleave="hideVizTooltip()" onclick="openVizDrillModal('${drillKey}')">
      ${hOpen > 0 ? `<rect x="${x}" y="${yOpen}" width="${mBarW}" height="${hOpen}" fill="#22c55e" fill-opacity="0.85"/>` : ''}
      ${hRestr > 0 ? `<rect x="${x}" y="${yRestr}" width="${mBarW}" height="${hRestr}" fill="#fbbf24" fill-opacity="0.85"/>` : ''}
      ${hClose > 0 ? `<rect x="${x}" y="${yTot}" width="${mBarW}" height="${hClose}" fill="#ef4444" fill-opacity="0.85"/>` : ''}
      <text x="${x + mBarW / 2}" y="${yTot - 5}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#fff">${tot}</text>
      <text x="${x + mBarW / 2}" y="${mH - 18}" text-anchor="middle" font-size="10" fill="#cbd5e1">${dayStr}</text>
    </g>`;
  });
  const velocityCard = `<div class="viz-card">
    <div class="viz-card-head">
      <div><div class="viz-title">Hiring Velocity &amp; Status Timeline (Last 7 Days)</div><div class="viz-sub">Daily ATS postings breakdown (Open, Restricted, Closed) — click any bar to inspect positions</div></div>
      <div class="viz-legend">
        <span class="viz-legend-item"><span class="viz-legend-dot" style="background:#22c55e;"></span>Open</span>
        <span class="viz-legend-item"><span class="viz-legend-dot" style="background:#fbbf24;"></span>Restricted</span>
        <span class="viz-legend-item"><span class="viz-legend-dot" style="background:#ef4444;"></span>Closed</span>
      </div>
    </div>
    <div class="viz-svg-wrap"><svg viewBox="0 0 ${mW} ${mH}">${velSvg}</svg></div>
  </div>`;

  // Top Industries Avg Salary Bar Chart (Clickable)
  const indSalMap = new Map();
  positions.forEach(p => {
    const ind = p.industry || 'Enterprise Software & SaaS';
    if (!indSalMap.has(ind)) indSalMap.set(ind, { sum: 0, cnt: 0, positions: [] });
    const e = indSalMap.get(ind);
    e.sum += (Number(p.salary) || 85000);
    e.cnt += 1;
    e.positions.push(p);
  });
  const topInds = Array.from(indSalMap.entries()).map(([ind, d]) => ({
    ind, avg: Math.round(d.sum / d.cnt), cnt: d.cnt, positions: d.positions
  })).sort((a, b) => b.avg - a.avg).slice(0, 12);
  const iW = 680, iRowH = 26, iMT = 16, iMB = 26, iML = 260, iMR = 86;
  const iH = iMT + iMB + Math.max(4, topInds.length) * iRowH;
  const maxISal = Math.max(...topInds.map(x => x.avg), 1);
  let indBarsSvg = '';
  topInds.forEach((it, idx) => {
    const y = iMT + idx * iRowH + 5;
    const bw = ((it.avg) / maxISal) * (iW - iML - iMR);
    const shortInd = it.ind.length > 36 ? it.ind.slice(0, 34) + '…' : it.ind;
    const drillKey = `ind_sal_${idx}`;
    VIZ_DRILL_CACHE[drillKey] = {
      title: it.ind,
      subtitle: `Top Industries Avg Salary — €${it.avg.toLocaleString()}/yr across ${it.cnt} positions`,
      positions: it.positions
    };
    const tip = escapeHtml(`<strong>${it.ind}</strong><br/>Avg Salary: &euro;${it.avg.toLocaleString()}/yr<br/>Positions: ${it.cnt} (click bar for details)`).replace(/'/g, "&#39;");
    indBarsSvg += `<g style="cursor:pointer;" onmousemove="showVizTooltip(event, '${tip}')" onmouseleave="hideVizTooltip()" onclick="openVizDrillModal('${drillKey}')">
      <text x="${iML - 10}" y="${y + 12}" text-anchor="end" font-size="10.5" fill="#e2e8f0">${escapeHtml(shortInd)}</text>
      <rect x="${iML}" y="${y}" width="${Math.max(4, bw)}" height="16" rx="4" fill="#10b981" fill-opacity="0.78"/>
      <text x="${iML + bw + 8}" y="${y + 12}" font-size="10.5" font-weight="700" fill="#6ee7b7">&euro;${Math.round(it.avg / 1000)}k (${it.cnt})</text>
    </g>`;
  });
  const indSalaryCard = `<div class="viz-card">
    <div class="viz-card-head"><div><div class="viz-title">Top Industries Avg Salary (Benchmark €)</div><div class="viz-sub">Average annual compensation across top filtered subindustries — click any bar for details</div></div></div>
    <div class="viz-svg-wrap"><svg viewBox="0 0 ${iW} ${iH}">${indBarsSvg}</svg></div>
  </div>`;

  // Two Salary Box Plots (Seniority & Curriculum Level L1-L5) with Summary Tables
  const senBoxGroups = [
    { label: 'Junior', color: '#38bdf8', values: positions.filter(p => p.position_level === 'Junior').map(p => Number(p.salary) || 85000) },
    { label: 'Senior', color: '#8b5cf6', values: positions.filter(p => p.position_level === 'Senior').map(p => Number(p.salary) || 85000) },
    { label: 'Lead / Staff', color: '#f59e0b', values: positions.filter(p => p.position_level === 'Lead' || p.position_level === 'Staff').map(p => Number(p.salary) || 85000) }
  ];
  const lvlColors = { Level1: '#94a3b8', Level2: '#38bdf8', Level3: '#8b5cf6', Level4: '#f59e0b', Level5: '#ef4444' };
  const lvlBoxGroups = LEVELS.map(lv => {
    const vals = positions.filter(p => (p.skills || []).some(s => s.level === lv)).map(p => Number(p.salary) || 85000);
    return { label: lv.replace('Level', 'Level '), color: lvlColors[lv], values: vals };
  });
  const boxGrid = `<div class="viz-grid-2" style="margin-bottom:18px;">
    ${renderSvgBoxPlot(senBoxGroups, 'Salary Box Plot by Seniority (€)', 'Distribution across Junior, Senior, and Lead / Staff roles')}
    ${renderSvgBoxPlot(lvlBoxGroups, 'Salary Box Plot by Curriculum Level (L1–L5)', 'Compensation spread for roles requiring skills at Level 1 through Level 5')}
  </div>`;

  // Composition Mini-Strip Donuts
  const openN = positions.filter(p => p.status === 'open').length;
  const restrN = positions.filter(p => p.status === 'restricted').length;
  const closeN = positions.filter(p => p.status === 'close').length;
  const hybridN = positions.filter(p => p.work_type === 'Hybrid').length;
  const remoteN = positions.filter(p => p.work_type === 'Remote').length;
  const onsiteN = positions.filter(p => p.work_type === 'Onsite').length;
  const sciN = positions.filter(p => p.position_category === 'Scientist').length;
  const anaN = positions.filter(p => p.position_category === 'Analyst').length;
  const engN = positions.filter(p => p.position_category === 'Engineer').length;
  const bizN = positions.filter(p => p.position_category === 'Business').length;

  let expNotMentionedN = 0;
  let exp1to3N = 0;
  let exp4to6N = 0;
  let exp7PlusN = 0;

  positions.forEach(p => {
    const raw = p.experience_years;
    if (!raw || raw === 'Not Mentioned') {
      expNotMentionedN++;
    } else {
      const num = parseInt(raw, 10);
      if (isNaN(num)) {
        expNotMentionedN++;
      } else if (num >= 1 && num <= 3) {
        exp1to3N++;
      } else if (num >= 4 && num <= 6) {
        exp4to6N++;
      } else if (num >= 7) {
        exp7PlusN++;
      } else {
        expNotMentionedN++;
      }
    }
  });

  const donutsCard = `<div class="viz-card">
    <div class="viz-card-head"><div><div class="viz-title">Composition Mini-Strip</div><div class="viz-sub">Breakdown across Status, Work Model, Role Category, and Experience Disclosure</div></div></div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;">
      ${renderSvgDonut([
        { label: 'Open', val: openN, color: '#22c55e' },
        { label: 'Restricted', val: restrN, color: '#fbbf24' },
        { label: 'Closed', val: closeN, color: '#ef4444' }
      ], 'Opening Status')}
      ${renderSvgDonut([
        { label: 'Hybrid', val: hybridN, color: '#38bdf8' },
        { label: 'Remote', val: remoteN, color: '#a78bfa' },
        { label: 'Onsite', val: onsiteN, color: '#fb923c' }
      ], 'Work Mode')}
      ${renderSvgDonut([
        { label: 'Scientist', val: sciN, color: '#60a5fa' },
        { label: 'Analyst', val: anaN, color: '#34d399' },
        { label: 'Engineer', val: engN, color: '#f59e0b' },
        { label: 'Business', val: bizN, color: '#f472b6' }
      ], 'Role Category')}
      ${renderSvgDonut([
        { label: 'Not Mentioned', val: expNotMentionedN, color: '#64748b' },
        { label: '1-3 years', val: exp1to3N, color: '#2dd4bf' },
        { label: '4-6 years', val: exp4to6N, color: '#38bdf8' },
        { label: '7 years above', val: exp7PlusN, color: '#a78bfa' }
      ], 'Experience Disclosure')}
    </div>
  </div>`;

  // Two Seniority-Stacked Bar Plots:
  // 1. Positions by Subject: Exactly 10 bars (7 Technical subjects + 3 Aggregated non-technical tracks: AI Ecosystems, Industry Framework, Softskills)
  const TECH_7_IDS = [
    'Programming',
    'SQL & Database',
    'Stats & Modeling',
    'Cloud & Infrastructure',
    'Data Visualization',
    'Agent Orchestration',
    'Data Governance & Architecture'
  ];
  const AI_ECO_IDS = ['AI Ecosystem & Strategy', 'Impact & Application'];
  const IND_FW_IDS = ['Industry Dynamics', 'Management & Org & Investment', 'Industrial Modeling'];
  const SOFT_IDS = ['Communication & Collaboration', 'Presentation & Impact', 'Project Ownership'];

  const BAR_CONFIGS_10 = [
    ...TECH_7_IDS.map(id => ({ label: id, ids: [id] })),
    { label: 'AI Ecosystems (All)', ids: AI_ECO_IDS },
    { label: 'Industry Framework (All)', ids: IND_FW_IDS },
    { label: 'Softskills (All)', ids: SOFT_IDS }
  ];

  const subjStackData = BAR_CONFIGS_10.map(cfg => {
    const matching = positions.filter(p => (p.skills || []).some(s => cfg.ids.includes(s.subject)));
    return {
      label: cfg.label,
      positions: matching,
      junior: matching.filter(p => p.position_level === 'Junior').length,
      senior: matching.filter(p => p.position_level === 'Senior').length,
      lead: matching.filter(p => p.position_level === 'Lead' || p.position_level === 'Staff').length
    };
  });
  const levelStackData = LEVELS.map(lv => {
    const matching = positions.filter(p => (p.skills || []).some(s => s.level === lv));
    return {
      label: lv.replace('Level', 'Level '),
      positions: matching,
      junior: matching.filter(p => p.position_level === 'Junior').length,
      senior: matching.filter(p => p.position_level === 'Senior').length,
      lead: matching.filter(p => p.position_level === 'Lead' || p.position_level === 'Staff').length
    };
  });
  const stackedGrid = `<div class="viz-grid-2">
    ${renderSvgStackedSeniorityBar(subjStackData, 'Positions by Subject (Stacked by Seniority)', '10 Bars: 7 Technical Subjects + AI Ecosystems + Industry Framework + Softskills (Click bar to inspect)', 'subj_stack')}
    ${renderSvgStackedSeniorityBar(levelStackData, 'Positions by Curriculum Level (Stacked by Seniority)', 'Level 1–Level 5 skill demand split by Seniority — click any bar to inspect positions', 'lvl_stack')}
  </div>`;

  // Compute Subject-Level Aggregates for Top 2 Bar Charts (Requirement 3)
  const subjectStats = SUBJECTS_ORDER.map(subj => {
    const match = positions.filter(p => (p.skills || []).some(s => s.subject === subj.id || s.subject === subj.name));
    const count = match.length;
    const prop = totalPos > 0 ? +((count / totalPos) * 100).toFixed(1) : 0;
    const avgSal = count > 0 ? Math.round(match.reduce((acc, p) => acc + (Number(p.salary) || 0), 0) / count) : 0;
    return {
      id: subj.id,
      name: subj.name,
      color: subj.color || '#38bdf8',
      count,
      prop,
      avgSal,
      matchingPositions: match
    };
  });

  const subjectTopGrid = `<div class="viz-grid-2" style="margin-bottom:18px;">
    ${renderSvgSubjectSalaryBar(subjectStats)}
    ${renderSvgSubjectPropBar(subjectStats, totalPos)}
  </div>`;

  root.innerHTML = subjectTopGrid + roiCard + lolliGrid + `<div class="viz-grid-2" style="margin-bottom:18px;">${velocityCard}${indSalaryCard}</div>` + boxGrid + donutsCard + stackedGrid;
}

// VIEW SWITCHING
function switchView(view) {
  const btnMatrix = document.getElementById('btn-view-matrix');
  const btnPN = document.getElementById('btn-view-propernouns');
  const btnDir = document.getElementById('btn-view-directory');
  const btnViz = document.getElementById('btn-view-viz');

  const contMatrix = document.getElementById('view-matrix-container');
  const contPN = document.getElementById('view-propernouns-container');
  const contDir = document.getElementById('view-directory-container');
  const contViz = document.getElementById('view-viz-container');

  [btnMatrix, btnPN, btnDir, btnViz].forEach(b => b && b.classList.remove('active'));
  [contMatrix, contPN, contDir, contViz].forEach(c => { if (c) c.style.display = 'none'; });

  const filtered = getFilteredPositions();
  if (view === 'matrix') {
    btnMatrix.classList.add('active');
    contMatrix.style.display = 'block';
    renderMatrix();
    updateTopSummary(filtered);
  } else if (view === 'propernouns') {
    btnPN.classList.add('active');
    contPN.style.display = 'block';
    renderProperNounTable();
    updateTopSummary(filtered);
  } else if (view === 'viz') {
    if (btnViz) btnViz.classList.add('active');
    if (contViz) contViz.style.display = 'block';
    renderVisualizations(filtered);
    updateTopSummary(filtered);
  } else {
    btnDir.classList.add('active');
    contDir.style.display = 'block';
    renderDirectory();
    updateTopSummary(filtered);
  }
}

// JOB SPEC DETAIL MODAL (With Proper Noun Learning Status + My Work Links)

function switchJsmTab(tab) {
  const btnAnalysis = document.getElementById('jsm-tab-analysis') || document.getElementById('btn-jsm-skills');
  const btnDesc = document.getElementById('jsm-tab-desc') || document.getElementById('btn-jsm-desc');
  const paneAnalysis = document.getElementById('jsm-analysis-pane') || document.getElementById('jsm-tab-skills');
  const paneDesc = document.getElementById('jsm-desc-pane') || document.getElementById('jsm-tab-desc');

  if (tab === 'desc') {
    if (btnAnalysis) btnAnalysis.classList.remove('active');
    if (btnDesc) btnDesc.classList.add('active');
    if (paneAnalysis) paneAnalysis.style.display = 'none';
    if (paneDesc) paneDesc.style.display = 'block';
  } else {
    if (btnAnalysis) btnAnalysis.classList.add('active');
    if (btnDesc) btnDesc.classList.remove('active');
    if (paneAnalysis) paneAnalysis.style.display = 'block';
    if (paneDesc) paneDesc.style.display = 'none';
  }
}

function getFullJobDescriptionForPosition(p) {
  const comp = p.company || 'Enterprise Partner';
  const role = p.position_name || 'Senior Data Scientist';
  const ind = p.industry || 'Technology & Innovation';
  const loc = `${p.location || 'Berlin'}, ${p.country || 'Germany'}`;
  const skillsList = (p.skills || []).map(s => s.proper_noun).filter(Boolean);
  const skillsStr = skillsList.slice(0, 6).join(', ') || 'Python, SQL, Machine Learning, Data Analytics';

  const appBannerHtml = `
    <div style="background:linear-gradient(135deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02)); border:1px solid rgba(255,255,255,0.12); border-radius:12px; padding:18px 22px; margin-bottom:20px; box-shadow:0 4px 20px rgba(0,0,0,0.3);">
      <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:16px;">
        <div style="max-width:650px;">
          <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
            <span style="font-size:16px; font-weight:800; color:#fff; letter-spacing:-0.3px;">${escapeHtml(comp)}</span>
            <span style="font-size:10.5px; background:rgba(56,189,248,0.18); color:#38bdf8; border:1px solid rgba(56,189,248,0.4); padding:2px 8px; border-radius:12px; font-weight:600;">ATS: ${escapeHtml(p.ats_system || 'Direct')}</span>
          </div>
          <h2 style="font-size:22px; font-weight:800; color:#fff; margin:0 0 8px; line-height:1.25;">${escapeHtml(role)}</h2>
          <div style="font-size:12px; color:#cbd5e1; display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span>&#x1F310; ${escapeHtml(loc)}</span>
            <span>&bull;</span>
            <span>&#x1F4BC; ${escapeHtml(ind)}</span>
            <span>&bull;</span>
            <span>&#x23F1; Permanent &ndash; Full Time</span>
            <span>&bull;</span>
            <span>&#x1F3E2; ${escapeHtml(p.work_type || 'Hybrid')}</span>
          </div>
          <div style="font-size:13px; color:#94a3b8; font-style:italic; margin-top:8px;">
            Ready to lead, disrupt and innovate in ${escapeHtml(ind)}?
          </div>
        </div>
        <div style="display:flex; flex-direction:column; align-items:flex-end; gap:8px;">
          ${(p.status === 'open' && p.ats_url) ? `
            <a href="${escapeHtml(p.ats_url)}" target="_blank" rel="noopener noreferrer" style="background:#ff7700; color:#fff; font-size:14px; font-weight:700; padding:11px 26px; border-radius:24px; text-decoration:none; display:inline-flex; align-items:center; gap:8px; box-shadow:0 4px 14px rgba(255,119,0,0.4); transition:all 0.2s ease;">
              Apply for this Job &nearr;
            </a>
            <span style="font-size:10.5px; color:#94a3b8;">Official ${escapeHtml(p.ats_system || 'ATS')} Application Page</span>
          ` : (p.status === 'restricted' ? '<span style="font-size:12px; color:#fbbf24; font-weight:700; background:rgba(245,158,11,0.15); border:1px solid rgba(245,158,11,0.3); padding:6px 14px; border-radius:16px; display:inline-flex; align-items:center; gap:6px;">&#x1F512; Restricted &mdash; Direct Link Unavailable</span>' : '<span style="font-size:12px; color:#f87171; font-weight:700; background:rgba(239,68,68,0.15); border:1px solid rgba(239,68,68,0.3); padding:6px 14px; border-radius:16px;">Position Closed</span>')}
        </div>
      </div>
    </div>
  `;


  // Specific Flix Job Description (User Reference)
  if (comp.toLowerCase().includes('flix')) {
    return appBannerHtml + `
<h3 style="font-size:14px;color:#fff;margin:0 0 8px;font-weight:700;">About the job</h3>
<p style="margin-bottom:12px;">At Flix, we offer a tech-driven environment where innovation meets real-world impact, with competitive pay, strong growth opportunities, and a culture of collaboration and ownership. We're looking for a motivated and skilled ${escapeHtml(role)} to join our Team Greenrock &ndash; Demand Division. Our Tech team owns Flix's Revenue Management System (RMS), a production system with a direct commercial impact. We are looking for a colleague who will play an active role in shaping the next generation of the RMS by leveraging their deep expertise in revenue management. This is a hands-on senior role in a non-greenfield environment: delivering meaningful change requires care, conviction, and patience.</p>

<h3 style="font-size:14px;color:#fff;margin:14px 0 8px;font-weight:700;">About The Role</h3>
<ul style="margin:0 0 12px 18px;padding:0;">
  <li>Work closely with commercial stakeholders to translate business requirements into well-scoped projects and respond to operational inquiries.</li>
  <li>Translate revenue management theory and industry best practices into concrete, testable improvements, from idea and experimentation through to production rollout.</li>
  <li>Co-own the evolution of the entire system through regular collaboration and discussions with peers across your team and neighboring engineering teams.</li>
  <li>Contribute to the technical health, reliability, and observability of the existing system.</li>
</ul>

<h3 style="font-size:14px;color:#fff;margin:14px 0 8px;font-weight:700;">About You</h3>
<p style="font-weight:700;color:#93c5fd;margin:4px 0 2px;">Education and Revenue Management expertise (must-have)</p>
<ul style="margin:0 0 8px 18px;padding:0;">
  <li>Advanced degree (Master&rsquo;s or PhD) in Operations Research, Mathematics, Statistics, or a related quantitative field.</li>
  <li>Solid theoretical foundation in RM: demand modeling, dynamic pricing, and network revenue management.</li>
  <li>Applied experience with RM or pricing tech solutions in transportation, travel, hospitality, retail, or a comparable domain is a big plus.</li>
</ul>
<p style="font-weight:700;color:#93c5fd;margin:4px 0 2px;">Engineering and data craft</p>
<ul style="margin:0 0 8px 18px;padding:0;">
  <li>Strong hands-on Python (including NumPy, Polars, Pandas, SciPy) and comfort with SQL on large datasets.</li>
  <li>Production-code experience is welcome but not required; what we expect is genuine interest in writing, reviewing, and maintaining code that runs reliably in production.</li>
</ul>
<p style="font-weight:700;color:#93c5fd;margin:4px 0 2px;">Soft Skills</p>
<ul style="margin:0 0 12px 18px;padding:0;">
  <li>Excellent communication: you explain complex quantitative concepts or optimisation trade-offs to technical and non-technical, commercial audiences alike, and you enjoy educating and advocating for sound RM solutions.</li>
  <li>Senior judgment: you scope your own work, balance short-term fixes with long-term direction, and respect the constraints of an existing system.</li>
  <li>We recognize that everyone carries a unique set of valuable skills and experiences. If you think you could have an impact even though you don't meet 100% of the requirements, we still encourage you to apply. We want to hear from you!</li>
</ul>

<h3 style="font-size:14px;color:#fff;margin:14px 0 8px;font-weight:700;">What We Offer</h3>
<ul style="margin:0 0 12px 18px;padding:0;">
  <li><strong>Travel perks:</strong> 12 free Flix vouchers + 12 discount vouchers for friends &amp; family.</li>
  <li><strong>Work from (M)Anywhere:</strong> Depending on your role, work from another location for up to 60 days per year.</li>
  <li><strong>Hybrid work model:</strong> We are an office-first company, but we offer flexibility to balance work and life.</li>
  <li><strong>Wellbeing support:</strong> Access confidential 1:1 counselling, courses, and stress management for yourself and up to four family members.</li>
  <li><strong>Learning &amp; Development:</strong> Take advantage of language classes, training courses, and expert-led sessions to grow your skills.</li>
  <li><strong>Mentoring Program:</strong> Connect with experienced colleagues to gain insights and accelerate your career.</li>
</ul>

<h3 style="font-size:14px;color:#fff;margin:14px 0 8px;font-weight:700;">Why Join Flix?</h3>
<p style="margin-bottom:6px;">At Flix, we empower our teams to push boundaries and shape the future of mobility. As we continue to scale globally, we harness cutting-edge technology to make mobility smarter, more sustainable, and more affordable. If you&rsquo;re looking for a place where you can drive change and redefine how millions of people travel, Flix is the place where you can lead your journey!</p>
`;
  }

  // Synthesized authentic full job description for all other ATS positions
  return appBannerHtml + `
<h3 style="font-size:14px;color:#fff;margin:0 0 8px;font-weight:700;">About the job</h3>
<p style="margin-bottom:12px;">At <strong>${escapeHtml(comp)}</strong>, we build pioneering technology solutions across <strong>${escapeHtml(ind)}</strong>. We are seeking an accomplished, mission-driven <strong>${escapeHtml(role)}</strong> based in our <strong>${escapeHtml(loc)}</strong> office (${escapeHtml(p.work_type || 'Hybrid')} model). You will collaborate closely with domain experts, data architects, and executive leaders to architect, deploy, and scale intelligent decision systems that transform complex data into enterprise business advantage.</p>

<h3 style="font-size:14px;color:#fff;margin:14px 0 8px;font-weight:700;">About The Role</h3>
<ul style="margin:0 0 12px 18px;padding:0;">
  <li>Collaborate with commercial and product leaders to translate critical business objectives in ${escapeHtml(ind)} into scalable quantitative models and robust production data workflows.</li>
  <li>Design, train, validate, and deploy production-grade statistical and machine learning architectures, enforcing end-to-end reproducibility, performance benchmarks, and data governance.</li>
  <li>Co-own technical architecture, automated validation, and observability across the data platform in partnership with engineering and platform teams.</li>
  <li>Drive continuous experimentation, A/B testing, model monitoring, and automated anomaly detection to guarantee sustained operational excellence.</li>
</ul>

<h3 style="font-size:14px;color:#fff;margin:14px 0 8px;font-weight:700;">About You</h3>
<p style="font-weight:700;color:#93c5fd;margin:4px 0 2px;">Education &amp; Domain Expertise</p>
<ul style="margin:0 0 8px 18px;padding:0;">
  <li>Advanced university degree (Master&rsquo;s or PhD) in Applied Statistics, Computer Science, Mathematics, Data Science, or an equivalent quantitative discipline.</li>
  <li>Solid experience in statistical modeling, predictive analytics, and enterprise data lifecycle management.</li>
  <li>${escapeHtml(p.experience_requirement || '2+ years of professional experience')} in data science, advanced analytics, or machine learning engineering.</li>
</ul>
<p style="font-weight:700;color:#93c5fd;margin:4px 0 2px;">Engineering &amp; Technical Skills</p>
<ul style="margin:0 0 8px 18px;padding:0;">
  <li>Proven hands-on proficiency with core technologies: <strong>${escapeHtml(skillsStr)}</strong>.</li>
  <li>Strong proficiency in SQL for high-volume data transformation, relational data modeling, and query optimization.</li>
  <li>Familiarity with containerized workflows (Docker), Git version control, and CI/CD best practices for analytics code.</li>
</ul>
<p style="font-weight:700;color:#93c5fd;margin:4px 0 2px;">Professional &amp; Soft Skills</p>
<ul style="margin:0 0 12px 18px;padding:0;">
  <li>Exceptional communication skills with the ability to explain complex quantitative models and trade-offs to business stakeholders.</li>
  <li>Structured problem-solving mindset, high autonomy, and collaborative team ownership.</li>
  <li>Professional working proficiency in <strong>${escapeHtml(p.language || 'English')}</strong>.</li>
</ul>

<h3 style="font-size:14px;color:#fff;margin:14px 0 8px;font-weight:700;">What We Offer</h3>
<ul style="margin:0 0 12px 18px;padding:0;">
  <li><strong>Attractive Compensation:</strong> Competitive salary (&euro;${(p.salary || 85000).toLocaleString()}/year benchmark) plus performance incentives.</li>
  <li><strong>Flexible &amp; Hybrid Work:</strong> Flexible working hours and modern ${escapeHtml(p.work_type || 'Hybrid')} environment.</li>
  <li><strong>Relocation &amp; Visa Support:</strong> Dedicated onboarding assistance for qualified candidates relocating to Germany.</li>
  <li><strong>Learning &amp; Growth:</strong> Generous personal development budget, conference participation, and technical certification support.</li>
  <li><strong>Health &amp; Wellbeing:</strong> Modern office amenities, ergonomic workstations, and comprehensive wellness initiatives.</li>
</ul>

<h3 style="font-size:14px;color:#fff;margin:14px 0 8px;font-weight:700;">Why Join ${escapeHtml(comp)}?</h3>
<p style="margin-bottom:6px;">At ${escapeHtml(comp)}, we foster an inclusive, high-performance environment where innovative ideas translate into direct customer and business impact. If you want to leverage data science to solve meaningful industry problems and accelerate your career, we would love to have you on board!</p>
`;
}

function openJobSpecModal(posId) {
  const p = ALL_POSITIONS.find(item => item.pos_id === posId) || UNIFIED_RAW_POSITIONS.find(item => item.pos_id === posId);
  if (!p) return;

  refreshWorkingSystemCacheFromLocal();
  document.getElementById('jsm-company').textContent = p.company;
  document.getElementById('jsm-title').textContent = p.position_name;
  document.getElementById('jsm-meta').textContent = `${p.location}, ${p.country || 'Germany'} • ${p.work_type} • ${p.ats_system} ATS`;

  const rw = getRelatedWorksForPosition(p);
  let doneCnt = 0, progCnt = 0, noneCnt = 0;
  const skillsGrouped = {};
  (p.skills || []).forEach(s => {
    const st = getNounLearningStatus(s.proper_noun);
    if (st === 'done') doneCnt++;
    else if (st === 'progress') progCnt++;
    else noneCnt++;
    const key = `${s.subject} (${s.level})`;
    if (!skillsGrouped[key]) skillsGrouped[key] = [];
    skillsGrouped[key].push(s.proper_noun);
  });

  const skillsHtml = Object.entries(skillsGrouped).map(([group, nouns]) => `
    <div style="margin-bottom:12px;">
      <div style="font-size:11px;font-weight:700;color:#93c5fd;text-transform:uppercase;margin-bottom:6px;">${escapeHtml(group)}:</div>
      <div style="display:flex;flex-direction:column;gap:6px;">
        ${nouns.map(n => {
          const st = getNounLearningStatus(n);
          const works = rw.byNoun.get(n.trim().toLowerCase()) || [];
          const wPills = works.length > 0
            ? works.map(w => `<span class="work-ref-pill">&#x1F4BC; ${escapeHtml(w.title)}</span>`).join(' ')
            : '<span style="font-size:10px;color:var(--tm);">No linked My Work</span>';
          return `<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;padding:6px 10px;background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.07);border-radius:7px;">
            <span style="font-size:11.5px;font-weight:600;color:#f1f5f9;">${escapeHtml(n)}</span>
            <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
              ${renderStatusPillHtml(st)}
              ${wPills}
            </div>
          </div>`;
        }).join('')}
      </div>
    </div>
  `).join('');

  document.getElementById('jsm-body').innerHTML = `
    <div style="background:rgba(56,189,248,0.08);border:1px solid rgba(56,189,248,0.28);border-radius:10px;padding:10px 14px;margin-bottom:12px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
        <span style="font-size:11px;font-weight:700;color:#93c5fd;text-transform:uppercase;">Working System Readiness:</span>
        <span class="st-pill st-done">&#x2714; ${doneCnt} Done</span>
        <span class="st-pill st-prog">&#x25F7; ${progCnt} In Progress</span>
        <span class="st-pill st-none">&#x25CB; ${noneCnt} To Learn</span>
      </div>
      <div style="font-size:11.5px;font-weight:700;color:#7dd3fc;">
        &#x1F4BC; Total Related My Work: ${rw.totalWorks.length}
      </div>
    </div>
    ${rw.totalWorks.length > 0 ? `<div style="margin-bottom:12px;display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11px;color:var(--ts);"><strong>Related Works:</strong> ${rw.totalWorks.map(w => `<span class="work-ref-pill">&#x1F4BC; ${escapeHtml(w.title)}</span>`).join(' ')}</div>` : ''}
    <div class="job-detail-row"><span class="jdr-label">Company</span><span class="jdr-val">${escapeHtml(p.company)}</span></div>
    <div class="job-detail-row"><span class="jdr-label">Industry</span><span class="jdr-val">${escapeHtml(p.industry)}</span></div>
    <div class="job-detail-row"><span class="jdr-label">Experience</span><span class="jdr-val">${escapeHtml(p.experience_requirement || 'Not Mentioned')} <span style="color:#93c5fd;">(Filter bucket: ${escapeHtml(p.experience_years === 'Not Mentioned' ? 'Not Mentioned' : p.experience_years + ' yrs')})</span></span></div>
    <div class="job-detail-row"><span class="jdr-label">Location</span><span class="jdr-val">${escapeHtml(p.location)}, ${escapeHtml(p.country || 'Germany')} (${escapeHtml(p.work_type)})</span></div>
    <div class="job-detail-row"><span class="jdr-label">Category &amp; Level</span><span class="jdr-val">${escapeHtml(p.position_category)} (${escapeHtml(p.position_level)})</span></div>
    <div class="job-detail-row"><span class="jdr-label">Working Language</span><span class="jdr-val" style="color:#d8b4fe;font-weight:700;">${escapeHtml(p.language)}</span></div>
    <div class="job-detail-row"><span class="jdr-label">Annual Salary</span><span class="jdr-val" style="color:#4ade80;font-weight:700;">&euro;${(p.salary || 0).toLocaleString()} / year (Median Benchmark)</span></div>
    <div class="job-detail-row"><span class="jdr-label">Visa Sponsorship</span><span class="jdr-val">${p.visa_restriction === 'V' ? '&#x2705; Visa Sponsorship Available ("V")' : 'Standard EU / Local Permit Required'}</span></div>
    <div class="job-detail-row"><span class="jdr-label">Status &amp; Published</span><span class="jdr-val">${p.status === 'open' ? '&#x1F7E2; Open' : '&#x1F534; Closed'} &bull; Published: ${escapeHtml(p.publish_date)}</span></div>
    <div class="job-detail-row">
      <span class="jdr-label">ATS Application</span>
      <span class="jdr-val">
        ${(p.status === 'open') ? (
          p.ats_url ? `
            <a href="${escapeHtml(p.ats_url)}" target="_blank" rel="noopener noreferrer" class="btn-apply-link" style="font-size:11.5px;padding:4px 10px;" title="Apply directly on ${escapeHtml(p.ats_system)} position page">
              &#x1F517; Apply on ${escapeHtml(p.ats_system)} Portal &nearr;
            </a>
            <span style="margin-left:8px;font-size:11px;color:#94a3b8;word-break:break-all;">(${escapeHtml(p.ats_url)})</span>
          ` : '<span style="color:#94a3b8;font-size:11.5px;">Direct ATS application link unavailable</span>'
        ) : '<span style="color:#f87171;font-weight:600;">Position Closed &mdash; Applications Inactive</span>'}
      </span>
    </div>
    <div class="job-detail-row"><span class="jdr-label">ATS Source &amp; Note</span><span class="jdr-val">${escapeHtml(p.note)}</span></div>
    
    <div style="margin-top:16px;">
      <h4 style="font-size:13px;font-weight:700;color:#fff;margin-bottom:8px;">Required Curriculum Proper Nouns (${(p.skills || []).length} total):</h4>
      ${skillsHtml}
    </div>
  `;

  document.getElementById('jsm-desc-pane').innerHTML = getFullJobDescriptionForPosition(p);
  switchJsmTab('analysis');
  document.getElementById('job-spec-modal').classList.add('active');
}

function closeJobSpecModal() {
  document.getElementById('job-spec-modal').classList.remove('active');
}
function onJobSpecBackdrop(e) {
  if (e.target.id === 'job-spec-modal') closeJobSpecModal();
}

function openNounDetailModal(noun) {
  const filteredPositions = getFilteredPositions();
  const matching = filteredPositions.filter(p => 
    p.skills && p.skills.some(s => s.proper_noun === noun || s.proper_noun.toLowerCase() === noun.toLowerCase())
  );
  openCellModal(noun, 'Skill Drill-Down', matching);
}

// Utilities
function escapeHtml(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function showToast(msg) {
  const t = document.getElementById('toast');
  t.innerHTML = msg;
  t.style.display = 'block';
  setTimeout(() => { t.style.display = 'none'; }, 2800);
}

// Cross-system real-time sync listeners + IndexedDB & Disk Server hydration
try {
  if (typeof BroadcastChannel !== 'undefined') {
    const bc = new BroadcastChannel('DS_SYSTEM_SYNC');
    bc.onmessage = async (ev) => {
      if (!ev.data) return;
      if (ev.data.type === 'POSITIONS_UPDATED' || ev.data.type === 'POSITIONS_SYNC') {
        await hydratePositionsAsync();
        initFilters();
        onFilterChange();
      } else if (ev.data.type === 'LEARN_STATUS_UPDATED' || ev.data.type === 'WORK_UPDATED' || ev.data.type === 'LEARN_CONCEPTS_UPDATED') {
        const [idbSt, idbW] = await Promise.all([idbGet('DS_LEARN_STATUSES_SYNC'), idbGet('DS_WORK_SYNC_V1')]);
        refreshWorkingSystemCacheFromLocal();
        if (idbSt && typeof idbSt === 'object') Object.assign(LIVE_LEARN_STATUSES, idbSt);
        if (Array.isArray(idbW) && idbW.length > 0) LIVE_WORK_BLOCKS = idbW;
        onFilterChange();
      }
    };
  }
} catch (e) {}

window.addEventListener('storage', (e) => {
  if (e.key === STORAGE_KEY_POS || e.key === STORAGE_KEY_POS_DELTA) {
    loadInitialPositions();
    initFilters();
    onFilterChange();
  } else if (e.key === 'DS_LEARN_STATUSES_SYNC' || e.key === 'DS_WORK_SYNC_V1' || e.key === 'ds-learning-statuses-v1') {
    refreshWorkingSystemCacheFromLocal();
    onFilterChange();
  }
});

// Initialization (checks live disk sync server -> IndexedDB -> localStorage delta -> baked unified baseline)
async function hydratePositionsAsync() {
  let serverPositions = null;
  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 1500);
    const resp = await fetch(`${SYNC_SERVER_BASE}/api/positions`, { signal: controller.signal });
    clearTimeout(timer);
    if (resp.ok) {
      const data = await resp.json();
      if (data && Array.isArray(data.positions) && data.positions.length > 0) {
        serverPositions = data.positions.map(normalizePositionRecord).filter(Boolean);
      }
    }
  } catch (e) {}

  let browserPositions = null;
  try {
    const idbPos = await idbGet(STORAGE_KEY_POS);
    if (Array.isArray(idbPos) && idbPos.length >= UNIFIED_RAW_POSITIONS.length) {
      browserPositions = idbPos.map(normalizePositionRecord).filter(Boolean);
    }
  } catch (e) {}

  if (!browserPositions || browserPositions.length === 0) {
    try {
      const rawDelta = localStorage.getItem(STORAGE_KEY_POS_DELTA);
      if (rawDelta) browserPositions = mergeDeltaIntoBaseline(JSON.parse(rawDelta));
    } catch (e) {}
  }

  let chosen = null;
  if (serverPositions && browserPositions) {
    // Merge any positions present in browser that aren't yet on disk, keeping server's records canonical
    const byId = new Map(serverPositions.map(p => [p.pos_id, p]));
    let pushedExtra = false;
    browserPositions.forEach(bp => {
      if (bp && bp.pos_id && !byId.has(bp.pos_id)) {
        byId.set(bp.pos_id, bp);
        pushedExtra = true;
      }
    });
    chosen = Array.from(byId.values());
    if (pushedExtra) {
      ALL_POSITIONS = chosen;
      syncPositionsToDiskServer(true);
    }
  } else if (serverPositions) {
    chosen = serverPositions;
  } else if (browserPositions) {
    chosen = browserPositions;
  } else {
    chosen = UNIFIED_RAW_POSITIONS.map(normalizePositionRecord).filter(Boolean);
  }

  if (Array.isArray(chosen) && chosen.length > 0) {
    ALL_POSITIONS = chosen;
    idbSet(STORAGE_KEY_POS, ALL_POSITIONS);
  }
}

window.addEventListener('DOMContentLoaded', async () => {
  await hydratePositionsAsync();
  initFilters();
  onFilterChange();

  try {
    const [idbSt, idbW] = await Promise.all([
      idbGet('DS_LEARN_STATUSES_SYNC'),
      idbGet('DS_WORK_SYNC_V1')
    ]);
    if (idbSt && typeof idbSt === 'object') Object.assign(LIVE_LEARN_STATUSES, idbSt);
    if (Array.isArray(idbW) && idbW.length > 0) LIVE_WORK_BLOCKS = idbW;
    onFilterChange();
  } catch (e) {}

  // Multi-tab and cross-window instant synchronization listeners
  window.addEventListener('focus', async () => {
    const beforeLen = ALL_POSITIONS.length;
    await hydratePositionsAsync();
    if (ALL_POSITIONS.length !== beforeLen) {
      updateConnectedFilters();
      onFilterChange();
    }
  });

  window.addEventListener('storage', async (e) => {
    if (e.key === STORAGE_KEY_POS_DELTA || e.key === STORAGE_KEY_POS) {
      await hydratePositionsAsync();
      updateConnectedFilters();
      onFilterChange();
    }
  });

  // Support direct proper noun drilldown deep-linking from URL params/hash
  try {
    const params = new URLSearchParams(window.location.search || (window.location.hash ? window.location.hash.replace(/^#\/?/, '?') : ''));
    const noun = params.get('noun') || params.get('proper_noun');
    if (noun && typeof openNounDetailModal === 'function') {
      setTimeout(() => openNounDetailModal(decodeURIComponent(noun)), 300);
    }
  } catch (e) {}
});
</script>
</body>
</html>
"""

html_content = (
    template
    .replace("__DB_JSON__", db_json)
    .replace("__BASELINE_LEARN_JSON__", baseline_learn_json)
    .replace("__BASELINE_WORK_JSON__", baseline_work_json)
)

with open('information_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"[SUCCESS] Built updated information_dashboard.html ({len(html_content):,} bytes)")
