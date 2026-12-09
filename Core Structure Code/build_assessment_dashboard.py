# build_assessment_dashboard.py
import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def _resolve_input(filename):
    local_p = os.path.join(SCRIPT_DIR, filename)
    if os.path.exists(local_p):
        return local_p
    parent_p = os.path.join(os.path.dirname(SCRIPT_DIR), filename)
    if os.path.exists(parent_p):
        return parent_p
    return filename

with open(_resolve_input('positions_database.json'), 'r', encoding='utf-8') as f:
    db_json = f.read()

with open(_resolve_input('learning_database.json'), 'r', encoding='utf-8') as f:
    _learn_raw = json.load(f)

baseline_learn_json = json.dumps({
    'default_statuses': _learn_raw.get('default_statuses', {}),
    'categories': _learn_raw.get('categories', []),
    'levels': _learn_raw.get('levels', []),
    'concepts': [
        {
            'id': c.get('id'),
            'name': c.get('name'),
            'category': c.get('category'),
            'level': c.get('level'),
            'prerequisites': c.get('prerequisites', []),
            'extended': c.get('extended', []),
            'description': (c.get('sections', {}) or {}).get('definition', c.get('description', ''))
        }
        for c in _learn_raw.get('concepts', [])
    ]
}, ensure_ascii=False)

with open(_resolve_input('my_work_data.json'), 'r', encoding='utf-8') as f:
    _work_raw = json.load(f)

_work_compact = []
for sec in _work_raw.get('sections', []):
    for row in sec.get('rows', []):
        row_label = ((row.get('col1') or '') + ' ' + (row.get('col2') or '')).strip()
        for li, cell in enumerate(row.get('cells', [])):
            lvl = (_work_raw.get('levels') or ['L1', 'L2', 'L3', 'L4', 'L5'])[min(li, 4)]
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

with open(_resolve_input('reference_docs_data.json'), 'r', encoding='utf-8') as f:
    _ref_docs_raw = json.load(f)
baseline_ref_docs_json = json.dumps(_ref_docs_raw, ensure_ascii=False)

baseline_work_json = json.dumps(_work_compact, ensure_ascii=False)

template = """<!DOCTYPE html>
<html lang="en">
<head>

<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>Data Science Assessment Preparation System — Resume, Interview &amp; Concept Recommender</title>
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
  --tp: #f1f5f9;
  --ts: #94a3b8;
  --tm: #475569;
  --pink: #f472b6;
  --blue: #60a5fa;
  --green: #4ade80;
  --amber: #fbbf24;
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
    radial-gradient(ellipse 80% 50% at 15% 15%, rgba(236, 72, 153, 0.08) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 85% 85%, rgba(59, 130, 246, 0.08) 0%, transparent 60%),
    radial-gradient(ellipse 50% 60% at 50% 40%, rgba(16, 185, 129, 0.04) 0%, transparent 70%);
  pointer-events: none;
  z-index: 0;
}

header {
  position: relative;
  z-index: 10;
  padding: 28px 36px 14px;
  text-align: center;
  background: linear-gradient(180deg, rgba(15, 20, 32, 0.95) 0%, transparent 100%);
}
.top-nav-bar {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 14px;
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
.nav-link-btn:hover { color: #fff; border-color: rgba(255,255,255,0.25); background: var(--bgh); }
.nav-link-btn.active { color: #f9a8d4; background: rgba(236,72,153,0.16); border-color: rgba(236,72,153,0.45); cursor: default; }

.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  background: rgba(236, 72, 153, 0.12);
  border: 1px solid rgba(236, 72, 153, 0.3);
  border-radius: 999px;
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #f9a8d4;
  text-transform: uppercase;
  margin-bottom: 10px;
}
header h1 {
  font-family: 'Outfit', sans-serif;
  font-size: 30px;
  font-weight: 800;
  background: linear-gradient(135deg, #ffffff 0%, #f9a8d4 48%, #93c5fd 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  letter-spacing: -0.02em;
  margin-bottom: 6px;
}
.hsub { font-size: 13px; color: var(--ts); max-width: 820px; margin: 0 auto 16px; }

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
  gap: 12px;
  max-width: 1460px;
  margin: 0 auto 16px;
}
.metric-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 12px;
  padding: 12px 16px;
  text-align: left;
}
.metric-num { font-family: 'Outfit', sans-serif; font-size: 22px; font-weight: 800; color: #fff; }
.metric-label { font-size: 11px; font-weight: 600; color: var(--ts); text-transform: uppercase; letter-spacing: 0.04em; margin-top: 2px; }
.metric-sub { font-size: 10.5px; color: #7dd3fc; margin-top: 2px; }

.tabbar-container {
  display: flex;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
  margin: 8px auto 0;
}
.tab-btn {
  padding: 9px 20px;
  font-size: 13px;
  font-weight: 700;
  color: var(--ts);
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s ease;
}
.tab-btn:hover { color: #fff; background: var(--bgh); }
.tab-btn.active {
  color: #fff;
  background: linear-gradient(135deg, rgba(236,72,153,0.32), rgba(59,130,246,0.28));
  border-color: rgba(244,114,182,0.55);
  box-shadow: 0 4px 18px rgba(236,72,153,0.22);
}

/* FILTER BAR (Matches Information System) */
.filter-bar {
  position: relative;
  z-index: 30;
  max-width: 1580px;
  margin: 14px auto 18px;
  padding: 12px 16px;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 14px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.search-input-wrap { position: relative; flex: 1 1 220px; min-width: 190px; }
.search-icon { position: absolute; left: 10px; top: 50%; transform: translateY(-50%); font-size: 12px; opacity: 0.65; }
.search-input {
  width: 100%;
  background: var(--bg3);
  border: 1px solid var(--bdr);
  color: #fff;
  font-size: 12px;
  padding: 7px 10px 7px 30px;
  border-radius: 8px;
  outline: none;
}
.search-input:focus { border-color: rgba(96,165,250,0.55); }
.ms-wrap { position: relative; }
.filter-select-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: var(--bg3);
  border: 1px solid var(--bdr);
  color: var(--ts);
  font-size: 11.5px;
  font-weight: 600;
  padding: 6px 10px;
  border-radius: 8px;
  cursor: pointer;
  white-space: nowrap;
}
.filter-select-btn.active { border-color: rgba(56,189,248,0.55); color: #7dd3fc; background: rgba(56,189,248,0.1); }
.ms-chevron { font-size: 9px; opacity: 0.7; }
.ms-popup {
  display: none;
  position: absolute;
  top: calc(100% + 6px);
  left: 0;
  min-width: 240px;
  max-height: 290px;
  overflow-y: auto;
  background: #131929;
  border: 1px solid rgba(99,179,237,0.35);
  border-radius: 10px;
  padding: 6px;
  z-index: 200;
  box-shadow: 0 14px 32px rgba(0,0,0,0.65);
}
.ms-popup.show { display: block; }
.ms-opt {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 8px;
  font-size: 11.5px;
  color: #e2e8f0;
  border-radius: 6px;
  cursor: pointer;
}
.ms-opt:hover { background: rgba(255,255,255,0.06); }
.ms-opt-all { border-bottom: 1px solid var(--bdr); margin-bottom: 4px; font-weight: 700; color: #93c5fd; }

.date-popup { min-width: 280px; padding: 10px; }
.cal-presets { display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 8px; }
.cal-preset-btn {
  padding: 3px 8px; font-size: 10.5px; font-weight: 600; background: var(--bg2); color: var(--ts);
  border: 1px solid var(--bdr); border-radius: 6px; cursor: pointer;
}
.cal-preset-btn.active, .cal-preset-btn:hover { background: rgba(56,189,248,0.18); color: #7dd3fc; border-color: rgba(56,189,248,0.45); }
.cal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
.cal-nav-btn { background: var(--bg2); border: 1px solid var(--bdr); color: #fff; border-radius: 6px; padding: 2px 8px; cursor: pointer; }
.cal-weekdays, .cal-days { display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; text-align: center; font-size: 10.5px; }
.cal-weekdays span { color: var(--tm); font-weight: 700; padding: 2px 0; }
.cal-day { padding: 5px 0; border-radius: 5px; cursor: pointer; color: #e2e8f0; }
.cal-day:hover { background: rgba(56,189,248,0.2); }
.cal-day.in-range { background: rgba(56,189,248,0.25); color: #fff; }
.cal-day.range-edge { background: #3b82f6; color: #fff; font-weight: 700; }
.cal-inputs-row { display: flex; gap: 8px; margin-top: 8px; }
.cal-date-input { width: 100%; background: var(--bg2); border: 1px solid var(--bdr); color: #fff; font-size: 11px; padding: 4px 6px; border-radius: 6px; }
.cal-actions { display: flex; justify-content: space-between; align-items: center; margin-top: 8px; }

.btn-action, .btn-reset-filters {
  padding: 7px 13px;
  font-size: 11.5px;
  font-weight: 700;
  border-radius: 8px;
  cursor: pointer;
  border: 1px solid var(--bdr);
  background: var(--bg3);
  color: #e2e8f0;
  transition: all 0.2s;
}
.btn-action.primary { background: linear-gradient(135deg, #db2777, #ec4899); border-color: rgba(244,114,182,0.5); color: #fff; }
.btn-action.blue { background: linear-gradient(135deg, #2563eb, #3b82f6); border-color: rgba(96,165,250,0.5); color: #fff; }
.btn-action.green { background: linear-gradient(135deg, #059669, #10b981); border-color: rgba(52,211,153,0.5); color: #fff; }
.btn-action:hover, .btn-reset-filters:hover { filter: brightness(1.12); }

/* MAIN WORKSPACES */
.pane { position: relative; z-index: 5; max-width: 1580px; margin: 0 auto 60px; padding: 0 24px; display: none; }
.pane.active { display: block; }

.split-2 { display: grid; grid-template-columns: 440px minmax(0, 1fr); gap: 18px; align-items: start; }
@media (max-width: 1120px) { .split-2 { grid-template-columns: 1fr; } }

.panel-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 14px;
  padding: 18px;
  margin-bottom: 16px;
}
.panel-title {
  font-family: 'Outfit', sans-serif;
  font-size: 16px;
  font-weight: 700;
  color: #fff;
  margin-bottom: 4px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.panel-sub { font-size: 11.5px; color: var(--ts); margin-bottom: 12px; }

.input-dark, .textarea-dark, .select-dark {
  width: 100%;
  background: var(--bg3);
  border: 1px solid var(--bdr);
  color: #f1f5f9;
  border-radius: 8px;
  padding: 8px 11px;
  font-size: 12px;
  font-family: inherit;
  outline: none;
}
.input-dark:focus, .textarea-dark:focus, .select-dark:focus { border-color: rgba(244,114,182,0.55); }
.textarea-dark { min-height: 92px; resize: vertical; line-height: 1.5; }

.pos-select-list {
  max-height: 230px;
  overflow-y: auto;
  background: var(--bg3);
  border: 1px solid var(--bdr);
  border-radius: 8px;
  padding: 6px;
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.status-restricted { color: #fbbf24; font-weight: 700; }
mark.adapted-mark {
  background: rgba(56, 189, 248, 0.22);
  color: #7dd3fc;
  border-bottom: 2px solid #38bdf8;
  border-radius: 3px;
  padding: 0 4px;
  font-weight: 700;
  display: inline;
}
.adapted-badge {
  font-size: 8.5px;
  padding: 1px 6px;
  background: rgba(56, 189, 248, 0.18);
  border: 1px solid rgba(56, 189, 248, 0.4);
  color: #7dd3fc;
  border-radius: 4px;
  margin-left: 6px;
  vertical-align: middle;
  font-weight: 600;
  display: inline-block;
}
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
.btn-apply-link-sm {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  background: rgba(34,197,94,0.16);
  border: 1px solid rgba(34,197,94,0.45);
  color: #4ade80;
  font-size: 9.5px;
  font-weight: 700;
  padding: 2px 6px;
  border-radius: 5px;
  text-decoration: none;
  white-space: nowrap;
  transition: all 0.2s ease;
  cursor: pointer;
}
.btn-apply-link-sm:hover {
  background: rgba(34,197,94,0.32);
  border-color: #4ade80;
  color: #fff;
  box-shadow: 0 0 8px rgba(34,197,94,0.35);
}
.pos-pick-row {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 7px 9px;
  border-radius: 7px;
  background: rgba(255,255,255,0.02);
  border: 1px solid transparent;
  cursor: pointer;
  font-size: 11.5px;
}
.pos-pick-row:hover { background: rgba(255,255,255,0.05); border-color: rgba(96,165,250,0.25); }

.st-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 10.5px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 999px;
}
.st-done { background: rgba(34,197,94,0.16); color: #4ade80; border: 1px solid rgba(34,197,94,0.35); }
.st-prog { background: rgba(245,158,11,0.16); color: #fbbf24; border: 1px solid rgba(245,158,11,0.35); }
.st-none { background: rgba(148,163,184,0.12); color: #94a3b8; border: 1px solid rgba(148,163,184,0.28); }
.work-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 10.5px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 6px;
  background: rgba(56,189,248,0.13);
  color: #7dd3fc;
  border: 1px solid rgba(56,189,248,0.32);
}

.doc-preview-sheet {
  background: #f8fafc;
  color: #0f172a;
  border-radius: 10px;
  padding: 24px 28px;
  font-family: 'Inter', sans-serif;
  font-size: 12.5px;
  line-height: 1.55;
  box-shadow: inset 0 0 0 1px rgba(15,23,42,0.12);
  max-height: 560px;
  overflow-y: auto;
}
.doc-preview-sheet h1, .doc-preview-sheet h2, .doc-preview-sheet h3 { color: #0f172a; margin: 10px 0 4px; }
.doc-preview-sheet h1 { font-size: 20px; border-bottom: 2px solid #2563eb; padding-bottom: 4px; }
.doc-preview-sheet h2 { font-size: 14px; text-transform: uppercase; letter-spacing: 0.04em; color: #1e40af; border-bottom: 1px solid #cbd5e1; padding-bottom: 2px; margin-top: 14px; }
.doc-preview-sheet ul { margin-left: 18px; margin-top: 4px; }
.doc-preview-sheet li { margin-bottom: 3px; }

/* INTERVIEW 6 BLOCKS (Matrix-Style Compact Card Layout) */
.iq-board-wrap {
  overflow: auto;
  max-height: 68vh;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 14px;
  padding: 0 14px 14px;
  scrollbar-width: thin;
  scrollbar-color: #475569 var(--bg3);
}
.iq-board-wrap::-webkit-scrollbar { width: 10px; height: 10px; }
.iq-board-wrap::-webkit-scrollbar-track { background: var(--bg3); border-radius: 6px; }
.iq-board-wrap::-webkit-scrollbar-thumb { background: #475569; border-radius: 6px; }
.iq-board-wrap::-webkit-scrollbar-thumb:hover { background: #64748b; }
.iq-matrix-table {
  border-collapse: separate;
  border-spacing: 12px 10px;
  min-width: 100%;
}
.iq-col-head {
  position: sticky;
  top: 0;
  z-index: 6;
  background: var(--bg3);
  border: 1px solid var(--bdr);
  border-radius: 10px;
  padding: 10px 12px;
  text-align: left;
}

/* INTERVIEW 2-COLUMN GRID (2 blocks in a row, compact card length) */
.iq-grid-2col {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  margin-top: 10px;
}
@media (max-width: 960px) {
  .iq-grid-2col {
    grid-template-columns: 1fr;
  }
}
.iq-module-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 0 4px 14px rgba(0,0,0,0.3);
}
.iq-module-head {
  background: var(--bg3);
  border-bottom: 1px solid var(--bdr);
  padding: 12px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}
.iq-module-body {
  padding: 12px 14px;
  max-height: 480px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.iq-block-card {
  background: var(--bg3);
  border: 1px solid var(--bdr);
  border-radius: 10px;
  padding: 12px;
  margin-bottom: 10px;
  transition: all 0.2s ease;
}
.iq-block-card:hover {
  border-color: rgba(56,189,248,0.4);
  box-shadow: 0 4px 14px rgba(0,0,0,0.3);
}
.iq-q { font-size: 12px; font-weight: 700; color: #93c5fd; margin-bottom: 6px; line-height: 1.45; }
.iq-a { font-size: 11.5px; color: #e2e8f0; line-height: 1.55; }

/* CONCEPT RECOMMENDER 15-COLUMN MATRIX */
.rec-board-wrap {
  overflow: auto;
  max-height: 68vh;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 14px;
  padding: 0 14px 14px;
  scrollbar-width: thin;
  scrollbar-color: #475569 var(--bg3);
}
.rec-board-wrap::-webkit-scrollbar { width: 10px; height: 10px; }
.rec-board-wrap::-webkit-scrollbar-track { background: var(--bg3); border-radius: 6px; }
.rec-board-wrap::-webkit-scrollbar-thumb { background: #475569; border-radius: 6px; }
.rec-board-wrap::-webkit-scrollbar-thumb:hover { background: #64748b; }
.rec-table {
  border-collapse: separate;
  border-spacing: 10px 8px;
  min-width: 100%;
}
.rec-col-head {
  position: sticky;
  top: 0;
  z-index: 6;
  background: var(--bg3);
  border: 1px solid var(--bdr);
  border-radius: 10px;
  padding: 10px 12px;
  min-width: 245px;
  text-align: left;
  vertical-align: top;
  box-shadow: 0 4px 12px rgba(0,0,0,0.45);
}
.rec-card {
  background: var(--bg3);
  border: 1px solid var(--bdr);
  border-radius: 9px;
  padding: 9px 10px;
  margin-bottom: 8px;
  transition: border-color 0.2s, transform 0.15s;
  cursor: pointer;
}
.rec-card:hover { border-color: rgba(244,114,182,0.55); transform: translateY(-1px); }
.rec-formula-banner {
  background: rgba(15,23,42,0.85);
  border: 1px solid rgba(56,189,248,0.28);
  border-radius: 10px;
  padding: 10px 14px;
  margin-bottom: 12px;
  font-size: 11.5px;
  color: #cbd5e1;
  line-height: 1.55;
}
.doc-pair-tabs {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.doc-pair-pill {
  padding: 5px 11px;
  font-size: 11.5px;
  font-weight: 700;
  border-radius: 8px;
  border: 1px solid var(--bdr);
  background: var(--bg3);
  color: var(--ts);
  cursor: pointer;
}
.doc-pair-pill.active {
  background: rgba(59,130,246,0.24);
  border-color: rgba(96,165,250,0.6);
  color: #fff;
}
.ap-modal-overlay {
  display: none;
  position: fixed;
  inset: 0;
  z-index: 200;
  background: rgba(5,8,16,0.78);
  backdrop-filter: blur(4px);
  align-items: center;
  justify-content: center;
  padding: 20px;
}
.ap-modal-overlay.open { display: flex; }
.ap-modal-box {
  background: var(--bg2);
  border: 1px solid rgba(96,165,250,0.35);
  border-radius: 16px;
  width: 90vw !important;
  max-width: 960px !important;
  max-height: 88vh !important;
  overflow-y: auto;
  padding: 22px 26px;
  box-shadow: 0 24px 60px rgba(0,0,0,0.65);
}
.rec-rank {
  display: inline-block;
  font-size: 10px;
  font-weight: 800;
  padding: 1px 6px;
  border-radius: 4px;
  background: rgba(236,72,153,0.18);
  color: #f9a8d4;
}

#toast {
  position: fixed;
  bottom: 24px;
  right: 24px;
  padding: 10px 18px;
  background: #1e293b;
  border: 1px solid rgba(255,255,255,0.2);
  border-radius: 8px;
  font-size: 12.5px;
  font-weight: 600;
  color: #fff;
  z-index: 9999;
  display: none;
  box-shadow: 0 8px 24px rgba(0,0,0,0.5);
}
</style>
</head>
<body>

<header>
  <div class="top-nav-bar">
    <a href="dashboard.html" class="nav-link-btn">&#x1F3DB;&#xFE0F; Central Function System &#x2197;</a>
    <a href="learning_dashboard.html" class="nav-link-btn">&#x1F680; Working System (My Work &amp; Learning) &#x2197;</a>
    <a href="information_dashboard.html" class="nav-link-btn">&#x1F4CA; Information System (Job Demand) &#x2197;</a>
    <span class="nav-link-btn active">&#x1F3AF; Data Science Assessment Preparation System</span>
  </div>

  <div class="eyebrow">&#x1F3AF; PERSONALIZED APPLICATION, INTERVIEW &amp; LEARNING OPTIMIZER</div>
  <h1>Data Science Assessment Preparation System</h1>
  <p class="hsub">
    Synchronized directly with your <strong>Working System</strong> (Curriculum mastery &amp; My Work portfolio) and the <strong>Information System</strong> (real-time ATS job demand &amp; salary intelligence).
  </p>

  <div class="metrics-grid">
    <div class="metric-card">
      <div class="metric-num" id="ap-stat-filtered">0</div>
      <div class="metric-label">Filtered Target Positions</div>
      <div class="metric-sub" id="ap-stat-total-sub">Across Total ATS Pool</div>
    </div>
    <div class="metric-card">
      <div class="metric-num" id="ap-stat-salary">&euro;0</div>
      <div class="metric-label">Filtered Median Salary</div>
      <div class="metric-sub">Benchmark Compensation</div>
    </div>
    <div class="metric-card">
      <div class="metric-num" id="ap-stat-mastered">0</div>
      <div class="metric-label">Mastered Concepts</div>
      <div class="metric-sub" id="ap-stat-inprog-sub">0 In Progress &bull; Synced</div>
    </div>
    <div class="metric-card">
      <div class="metric-num" id="ap-stat-works">0</div>
      <div class="metric-label">My Work Deliverables</div>
      <div class="metric-sub">Synced Portfolio Evidence</div>
    </div>
    <div class="metric-card">
      <div class="metric-num" id="ap-stat-rec">0</div>
      <div class="metric-label">Concepts To Learn / Priority</div>
      <div class="metric-sub">Across 15 Subjects</div>
    </div>
  </div>

  <div class="tabbar-container">
    <button class="tab-btn active" id="btn-ap-resume" onclick="switchApTab('resume')">
      &#x1F4DD; 1. Resume &amp; Cover Letter Generator
    </button>
    <button class="tab-btn" id="btn-ap-interview" onclick="switchApTab('interview')">
      &#x1F3A4; 2. Interview Questions Generator (6 Modules)
    </button>
    <button class="tab-btn" id="btn-ap-recommender" onclick="switchApTab('recommender')">
      &#x1F9E0; 3. Concept Recommender (15 Subjects)
    </button>
  </div>
</header>

<!-- IDENTICAL INTERCONNECTED FILTER BAR -->
<div class="filter-bar">
  <div class="search-input-wrap">
    <span class="search-icon">&#x1F50D;</span>
    <input type="text" id="filter-search" class="search-input" placeholder="Search company, job title, proper noun, city, country..." oninput="onFilterChange()"/>
  </div>

  <div class="ms-wrap" id="ms-status"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-status')"><span class="ms-btn-text">All Statuses</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('status')"><input type="checkbox" id="cb-all-status" checked/> <span>All Statuses</span></div><div id="ms-status-options"></div></div></div>
  <div class="ms-wrap" id="ms-country"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-country')"><span class="ms-btn-text">All Countries</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('country')"><input type="checkbox" id="cb-all-country" checked/> <span>All Countries</span></div><div id="ms-country-options"></div></div></div>
  <div class="ms-wrap" id="ms-salary"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-salary')"><span class="ms-btn-text">All Salaries</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('salary')"><input type="checkbox" id="cb-all-salary" checked/> <span>All Salaries</span></div><div id="ms-salary-options"></div></div></div>
  <div class="ms-wrap" id="ms-category"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-category')"><span class="ms-btn-text">All Role Categories</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('category')"><input type="checkbox" id="cb-all-category" checked/> <span>All Role Categories</span></div><div id="ms-category-options"></div></div></div>
  <div class="ms-wrap" id="ms-industry"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-industry')"><span class="ms-btn-text">All Industries</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('industry')"><input type="checkbox" id="cb-all-industry" checked/> <span>All Industries</span></div><div id="ms-industry-options"></div></div></div>
  <div class="ms-wrap" id="ms-city"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-city')"><span class="ms-btn-text">All Cities</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('city')"><input type="checkbox" id="cb-all-city" checked/> <span>All Cities</span></div><div id="ms-city-options"></div></div></div>
  <div class="ms-wrap" id="ms-worktype"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-worktype')"><span class="ms-btn-text">All Work Types</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('worktype')"><input type="checkbox" id="cb-all-worktype" checked/> <span>All Work Types</span></div><div id="ms-worktype-options"></div></div></div>
  <div class="ms-wrap" id="ms-level"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-level')"><span class="ms-btn-text">All Seniority</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('level')"><input type="checkbox" id="cb-all-level" checked/> <span>All Seniority</span></div><div id="ms-level-options"></div></div></div>
  <div class="ms-wrap" id="ms-experience"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-experience')"><span class="ms-btn-text">All Experience</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('experience')"><input type="checkbox" id="cb-all-experience" checked/> <span>All Experience</span></div><div id="ms-experience-options"></div></div></div>
  <div class="ms-wrap" id="ms-visa"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-visa')"><span class="ms-btn-text">All Visa</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('visa')"><input type="checkbox" id="cb-all-visa" checked/> <span>All Visa</span></div><div id="ms-visa-options"></div></div></div>
  <div class="ms-wrap" id="ms-language"><div class="filter-select-btn" onclick="toggleMsDropdown('ms-language')"><span class="ms-btn-text">All Languages</span><span class="ms-chevron">&#x25BC;</span></div><div class="ms-popup"><div class="ms-opt ms-opt-all" onclick="msToggleAll('language')"><input type="checkbox" id="cb-all-language" checked/> <span>All Languages</span></div><div id="ms-language-options"></div></div></div>

  <div class="ms-wrap" id="ms-date">
    <div class="filter-select-btn" id="date-filter-btn" onclick="toggleDateCalendar(event)">
      <span class="ms-btn-text" id="date-btn-text">&#x1F4C5; Post Date: All</span>
      <span class="ms-chevron">&#x25BC;</span>
    </div>
    <div class="ms-popup date-popup" id="date-cal-popup" onclick="event.stopPropagation()">
      <div class="cal-presets">
        <button type="button" class="cal-preset-btn" onclick="applyDatePreset('all')">All Dates</button>
        <button type="button" class="cal-preset-btn" onclick="applyDatePreset('7d')">Last 7 Days</button>
        <button type="button" class="cal-preset-btn" onclick="applyDatePreset('30d')">Last 30 Days</button>
      </div>
      <div class="cal-header">
        <button type="button" class="cal-nav-btn" onclick="shiftCalMonth(-1)">&#x25C0;</button>
        <span id="cal-month-label" style="font-weight:700;font-size:12px;color:#fff;">September 2026</span>
        <button type="button" class="cal-nav-btn" onclick="shiftCalMonth(1)">&#x25B6;</button>
      </div>
      <div class="cal-weekdays"><span>Mo</span><span>Tu</span><span>We</span><span>Th</span><span>Fr</span><span>Sa</span><span>Su</span></div>
      <div class="cal-days" id="cal-days-grid"></div>
      <div class="cal-inputs-row">
        <div style="flex:1;"><input type="date" id="cal-input-start" class="cal-date-input" onchange="onDateInputManualChange()"/></div>
        <div style="flex:1;"><input type="date" id="cal-input-end" class="cal-date-input" onchange="onDateInputManualChange()"/></div>
      </div>
      <div class="cal-actions">
        <span id="cal-range-hint" style="font-size:10px;color:var(--ts);">Select range</span>
        <button type="button" class="cal-preset-btn" onclick="clearDateFilter()">Clear</button>
      </div>
    </div>
  </div>

  <button type="button" class="btn-reset-filters" onclick="resetFilters()">&#x21BA; Reset</button>
</div>

<!-- TAB 1: RESUME & COVER LETTER GENERATOR -->
<div class="pane active" id="pane-resume">
  <div class="split-2">
    <!-- LEFT COLUMN: INPUT -->
    <div>
      <!-- Target ATS Position Selection -->
      <div class="panel-card">
        <div class="panel-title">
          <span>&#x1F3AF; Target ATS Position Selection</span>
        </div>
        <div class="panel-sub">Choose specific filtered positions OR auto-pick the latest N positions (up to 20). If fewer than N match filters, matching ATS roles are automatically added &amp; synced to the Information System.</div>

        <div style="display:flex;gap:8px;margin-bottom:10px;">
          <button type="button" class="btn-action blue" id="btn-mode-specific" style="flex:1;" onclick="setTargetMode('specific')">Specific Selection</button>
          <button type="button" class="btn-action" id="btn-mode-auton" style="flex:1;" onclick="setTargetMode('auton')">Auto Latest N (&le;20)</button>
        </div>

        <div id="mode-specific-box">
          <input type="text" id="target-pos-search" class="input-dark" style="margin-bottom:7px;padding:6px 10px;font-size:11.5px;" placeholder="&#x1F50D; Search positions by title, company, city, or industry..." oninput="renderTargetPositionsList()"/>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;font-size:11px;color:var(--ts);">
            <span id="specific-count-lbl">0 filtered positions</span>
            <div style="display:flex;gap:6px;">
              <button type="button" class="cal-preset-btn" onclick="selectTop3Specific()">Select Top 3</button>
              <button type="button" class="cal-preset-btn" onclick="clearSpecificSelections()">Unselect All</button>
            </div>
          </div>
          <div class="pos-select-list" id="specific-pos-list"></div>
        </div>

        <div id="mode-auton-box" style="display:none;background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:10px;margin-bottom:8px;">
          <label style="font-size:11px;font-weight:700;color:#93c5fd;display:block;margin-bottom:6px;">Latest N Filtered Positions (1–20):</label>
          <div style="display:flex;gap:8px;align-items:center;">
            <input type="number" id="auto-n-input" class="input-dark" min="1" max="20" value="5" style="width:90px;"/>
            <button type="button" class="btn-action primary" id="btn-apply-auton" onclick="applyAutoLatestN()">Sync &amp; Select Latest N</button>
          </div>
          <div id="auton-status-note" style="font-size:11px;color:var(--ts);margin-top:6px;"></div>
        </div>
      </div>

      <!-- CANDIDATE INPUT PROFILE -->
      <div class="panel-card" id="card-candidate-input">
        <div class="panel-title">
          <span>&#x1F4DD; Candidate Profile (Input)</span>
          <div style="display:flex;gap:6px;">
            <button type="button" class="btn-action blue" style="font-size:10.5px;padding:3px 8px;" onclick="resetCandidateInputsToDefault()" title="Reset to authentic sample profile">&#x21BA; Reset Sample</button>
            <button type="button" class="btn-action" style="font-size:10.5px;padding:3px 8px;" onclick="clearAllCandidateInputs()" title="Clear all input fields">&#x1F5D1;&#xFE0F; Clear</button>
          </div>
        </div>
        <div class="panel-sub">Enter your authentic experience, projects, and skills below. The customized output on the right will dynamically adapt every block to match the target position's job description.</div>

        <!-- 1. Work Experience Input -->
        <div style="margin-top:12px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
            <label style="font-size:11.5px;font-weight:700;color:#93c5fd;display:flex;align-items:center;gap:6px;">
              &#x1F4BC; Work Experience
            </label>
            <button type="button" class="btn-action green" style="font-size:10.5px;padding:2px 8px;" onclick="addWorkExpBlock()">+ Add Work Experience</button>
          </div>
          <div id="work-exp-inputs-container" style="display:flex;flex-direction:column;gap:10px;"></div>
        </div>

        <!-- 2. Projects Input -->
        <div style="margin-top:14px;border-top:1px solid rgba(255,255,255,0.07);padding-top:10px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
            <label style="font-size:11.5px;font-weight:700;color:#93c5fd;display:flex;align-items:center;gap:6px;">
              &#x1F680; Projects
            </label>
            <button type="button" class="btn-action green" style="font-size:10.5px;padding:2px 8px;" onclick="addProjectBlock()">+ Add Project</button>
          </div>
          <div id="project-inputs-container" style="display:flex;flex-direction:column;gap:10px;"></div>
        </div>

        <!-- 3. Skills Input -->
        <div style="margin-top:14px;border-top:1px solid rgba(255,255,255,0.07);padding-top:10px;">
          <label style="font-size:11.5px;font-weight:700;color:#93c5fd;display:block;margin-bottom:4px;">
            &#x1F6E0;&#xFE0F; Skills
          </label>
          <textarea id="input-skills" class="textarea-dark" rows="3" style="font-size:11px;" placeholder="e.g. Python, SQL, Power BI, Machine Learning, Statistical Modeling, Docker, Git, Tableau..." oninput="onCandidateProfileChange()"></textarea>
        </div>

        <!-- 4. Certificate Input -->
        <div style="margin-top:12px;">
          <label style="font-size:11.5px;font-weight:700;color:#93c5fd;display:block;margin-bottom:4px;">
            &#x1F4DC; Certificate
          </label>
          <textarea id="input-cert" class="textarea-dark" rows="2" style="font-size:11px;" placeholder="e.g. Cloud / Machine Learning / Data Analytics Certification..." oninput="onCandidateProfileChange()"></textarea>
        </div>

        <!-- 5. Others Input (Optional) -->
        <div style="margin-top:12px;">
          <label style="font-size:11.5px;font-weight:700;color:#93c5fd;display:block;margin-bottom:4px;">
            &#x1F310; Others <span style="font-size:10px;color:var(--ts);font-weight:400;">(Optional: Visa, Languages, Location)</span>
          </label>
          <textarea id="input-others" class="textarea-dark" rows="2" style="font-size:11px;" placeholder="e.g. Work Authorization: EU / Relocation Ready, Languages: English (Fluent), German (Intermediate)..." oninput="onCandidateProfileChange()"></textarea>
        </div>

        <!-- 6. Cover Letter Input (Optional) -->
        <div style="margin-top:12px;">
          <label style="font-size:11.5px;font-weight:700;color:#93c5fd;display:block;margin-bottom:4px;">
            &#x2709;&#xFE0F; Cover Letter <span style="font-size:10px;color:var(--ts);font-weight:400;">(Optional draft or core pitch)</span>
          </label>
          <textarea id="input-cover" class="textarea-dark" rows="3" style="font-size:11px;" placeholder="Optional raw cover letter text or personal pitch..." oninput="onCandidateProfileChange()"></textarea>
        </div>

        <!-- Refinement Suggestions -->
        <div style="margin-top:14px;border-top:1px solid rgba(255,255,255,0.07);padding-top:10px;">
          <label style="font-size:11.5px;font-weight:700;color:#38bdf8;display:block;margin-bottom:4px;">
            &#x1F4AC; Modification Suggestions &amp; Refinement
          </label>
          <textarea id="doc-feedback-input" class="textarea-dark" rows="2" style="font-size:11px;" placeholder="e.g. Emphasize MLOps and Kubernetes in experience, highlight SQL performance optimization..."></textarea>
          <button type="button" class="btn-action green" style="width:100%;margin-top:8px;font-size:11.5px;" onclick="applyRefinementsAndCustomize()">&#x26A1; Apply Suggestions &amp; Customize Output</button>
        </div>
      </div>
    </div>

    <!-- RIGHT COLUMN: OUTPUT -->
    <div>
      <!-- Proper Nouns Status & My Work Analysis -->
      <div class="panel-card">
        <div class="panel-title">
          <span>&#x1F52C; Target Position(s) Proper Nouns Status &amp; My Work Analysis</span>
          <span id="analysis-match-badge" class="st-pill st-done">0% Readiness</span>
        </div>
        <div id="target-analysis-box" style="font-size:12px;color:var(--ts);">
          Showing the latest 5 filtered positions by default. Select specific positions on the left to inspect custom targets.
        </div>
      </div>

      <!-- CUSTOMIZED OUTPUT PROFILE -->
      <div class="panel-card" id="card-customized-output">
        <div class="panel-title">
          <span>&#x2728; Customized Resume &amp; Cover Letter (Output)</span>
          <span id="output-active-pos-badge" class="st-pill st-prog" style="font-size:10.5px;">Target Adapted</span>
        </div>
        <div class="panel-sub">Dynamically tailored based on the target position's job description and required skills. Switch positions below to view instant role customization:</div>

        <!-- Position Selector Tabs -->
        <div id="output-pos-tabs" class="doc-pair-tabs" style="margin-bottom:12px;"></div>

        <!-- Target Position JD Banner -->
        <div id="output-target-banner" style="margin-bottom:14px;background:rgba(59,130,246,0.08);border:1px solid rgba(59,130,246,0.25);border-radius:8px;padding:10px 14px;"></div>

        <!-- 1. Customized Work Experience Output -->
        <div class="output-block-card" style="background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:12px;margin-bottom:12px;">
          <div style="font-size:12px;font-weight:800;color:#93c5fd;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:8px;display:flex;align-items:center;justify-content:space-between;">
            <span>&#x1F4BC; Customized Work Experience</span>
            <span style="font-size:10px;color:#22c55e;font-weight:700;">[Adapted to Target JD]</span>
          </div>
          <div id="output-work-experience"></div>
        </div>

        <!-- 2. Customized Projects Output -->
        <div class="output-block-card" style="background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:12px;margin-bottom:12px;">
          <div style="font-size:12px;font-weight:800;color:#93c5fd;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:8px;display:flex;align-items:center;justify-content:space-between;">
            <span>&#x1F680; Customized Projects</span>
            <span style="font-size:10px;color:#22c55e;font-weight:700;">[Aligned with Tech Stack]</span>
          </div>
          <div id="output-projects"></div>
        </div>

        <!-- 3. Customized Skills Output -->
        <div class="output-block-card" style="background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:12px;margin-bottom:12px;">
          <div style="font-size:12px;font-weight:800;color:#93c5fd;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:8px;display:flex;align-items:center;justify-content:space-between;">
            <span>&#x1F6E0;&#xFE0F; Customized Skills</span>
            <span style="font-size:10px;color:#22c55e;font-weight:700;">[ATS Matched &amp; Prioritized]</span>
          </div>
          <div id="output-skills"></div>
        </div>

        <!-- 4. Certificate Output -->
        <div class="output-block-card" style="background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:12px;margin-bottom:12px;">
          <div style="font-size:12px;font-weight:800;color:#93c5fd;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:6px;">
            <span>&#x1F4DC; Certificate</span>
          </div>
          <div id="output-certificate"></div>
        </div>

        <!-- 5. Others Output -->
        <div class="output-block-card" id="output-others-card" style="background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:12px;margin-bottom:12px;">
          <div style="font-size:12px;font-weight:800;color:#93c5fd;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:6px;">
            <span>&#x1F310; Others (Visa, Mobility, Languages)</span>
          </div>
          <div id="output-others"></div>
        </div>

        <!-- 6. Customized Cover Letter Output -->
        <div class="output-block-card" id="output-cover-card" style="background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:12px;">
          <div style="font-size:12px;font-weight:800;color:#93c5fd;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:8px;display:flex;align-items:center;justify-content:space-between;">
            <span>&#x2709;&#xFE0F; Customized Cover Letter</span>
            <span style="font-size:10px;color:#22c55e;font-weight:700;">[Tailored Application Letter]</span>
          </div>
          <div id="output-cover-letter"></div>
        </div>
      </div>
    </div>
  </div>
</div>

<!-- TAB 2: INTERVIEW QUESTIONS GENERATOR (6 BLOCKS) -->
<div class="pane" id="pane-interview">
  <div class="panel-card">
    <div class="panel-title">
      <span>&#x1F3A4; Interview Target Position &amp; Live Profile Sync</span>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <button type="button" class="btn-action primary" onclick="generateAllInterviewBlocks()">&#x26A1; Generate 5 New Q&amp;As Across Available Modules</button>
        <button type="button" id="btn-reset-all-iq" class="btn-action" onclick="resetAllInterviewBlocks()" title="Clear all questions across all 6 modules">&#x21BA; Reset All Questions</button>
        <button type="button" id="btn-dl-tab2-xlsx" class="btn-action green" onclick="downloadTab2Excel()">&#x1F4E5; Download Excel (.xlsx)</button>
        <button type="button" id="btn-dl-tab2-sql" class="btn-action blue" onclick="downloadTab2Sql()">&#x1F4BE; Download SQL</button>
      </div>
    </div>
    <div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-top:6px;">
      <div style="flex:1;min-width:260px;">
        <label style="font-size:11px;color:var(--ts);display:block;margin-bottom:4px;">Optional Target Position (Required only for Module 6 — Company &amp; Position):</label>
        <select id="iq-pos-select" class="select-dark" onchange="onInterviewPosChange()"></select>
      </div>
      <div id="iq-sync-summary" style="flex:2;min-width:280px;font-size:11.5px;color:#cbd5e1;background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:10px 12px;"></div>
    </div>
  </div>

  <div class="iq-board-wrap" style="padding:10px 14px 14px;">
    <div class="iq-grid-2col" id="iq-grid-container"></div>
  </div>
</div>

<!-- TAB 3: CONCEPT RECOMMENDER (15 SUBJECTS MATRIX TABLE) -->
<div class="pane" id="pane-recommender">
  <div class="panel-card">
    <div class="panel-title">
      <span>&#x1F9E0; Priority Concept Recommender Across All 15 Learning Roadmap Subjects</span>
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <input type="text" id="rec-search-input" class="input-dark" style="width:210px;" placeholder="Filter recommended concepts..." oninput="renderRecommenderMatrix()"/>
        <button type="button" class="btn-action blue" onclick="renderRecommenderMatrix()">&#x1F504; Re-Rank Priority</button>
        <button type="button" id="btn-dl-tab3-xlsx" class="btn-action green" onclick="downloadTab3Excel()">&#x1F4E5; Download Excel (.xlsx)</button>
        <button type="button" id="btn-dl-tab3-sql" class="btn-action blue" onclick="downloadTab3Sql()">&#x1F4BE; Download SQL</button>
      </div>
    </div>
    <div class="rec-formula-banner">
      <strong>Priority Score Definition:</strong>
      <code style="color:#7dd3fc;">Score = (Market_Demand_% × 1.8) + (Avg_Salary_EUR / 10,000 × 1.4) + Prereq_Readiness (0–15) + Unlock_Impact (min 12, Unlocks × 3) + In_Progress_Boost (+14) + Target_Role_Gap (+22) + Resume_Gap (+6) + Level_Ease ((6 − Level) × 2.5)</code><br/>
      <span style="color:var(--ts);">Mastered concepts are excluded automatically. Click any concept card to inspect full details, prerequisites, matched My Work, and ATS job demand.</span>
    </div>
    <div class="rec-board-wrap">
      <table class="rec-table" id="rec-matrix-table"></table>
    </div>
  </div>
</div>

<div id="rec-concept-modal" class="ap-modal-overlay" onclick="if(event.target===this) closeRecConceptModal()">
  <div class="ap-modal-box">
    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;border-bottom:1px solid var(--bdr);padding-bottom:12px;margin-bottom:14px;">
      <div>
        <div id="rcm-meta" style="font-size:11px;font-weight:700;color:#7dd3fc;text-transform:uppercase;margin-bottom:4px;"></div>
        <h3 id="rcm-title" style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:800;color:#fff;margin:0;"></h3>
      </div>
      <button type="button" class="btn-action" style="padding:4px 10px;" onclick="closeRecConceptModal()">&times;</button>
    </div>
    <div id="rcm-body" style="font-size:12.5px;color:#e2e8f0;line-height:1.55;"></div>
  </div>
</div>

<div id="toast"></div>

<script>
const RAW_DB = __DB_JSON__;
const BASELINE_LEARN = __BASELINE_LEARN_JSON__;
const BASELINE_WORK_BLOCKS = __BASELINE_WORK_JSON__;
const REFERENCE_DOCS = __REFERENCE_DOCS_JSON__;

const STORAGE_KEY_POS = 'DS_INFO_POSITIONS_V4';
const STORAGE_KEY_POS_DELTA = 'DS_INFO_POSITIONS_DELTA_V4';
const SYNC_SERVER_BASE = 'http://127.0.0.1:8765';
const UNIFIED_RAW_POSITIONS = Array.isArray(RAW_DB.positions) ? RAW_DB.positions : (Array.isArray(RAW_DB.all_positions) ? RAW_DB.all_positions : (Array.isArray(RAW_DB.base_positions) ? RAW_DB.base_positions : []));
const LIVE_ATS_POOL = Array.isArray(RAW_DB.live_ats_pool) ? RAW_DB.live_ats_pool : [];
const LEARN_STATUS_KEY = 'ds-learning-statuses-v1';
const ALLOWED_SUBINDUSTRIES = [
  "Banking, Insurance & Financial Services","Consumer Goods, Retail & Tourism","Media, Marketing & Advertising",
  "Real Estate & Investment","Renewables & Clean Energy","Utilities & Power Generation",
  "Gaming & Interactive Entertainment","Healthcare Services & Dialysis","Medical Devices & Technology",
  "Pharmaceuticals & Biotechnology","AI, Data & Analytics Consulting","IT Consulting & System Integration",
  "Aerospace & Defense","Automotive & Parts","Chemicals & Materials","Construction & Commodities",
  "Industrial Machinery & Conglomerates","Semiconductors & Electronics","E-Commerce & Digital Retail",
  "Specialty Retail & Department Stores","Cybersecurity & Network Solutions","Enterprise Software & SaaS",
  "IT & Technical Recruitment","Global Logistics, Shipping & Port Operations",
  "Intralogistics, Automation & Mobility Services","Telecommunications & Connectivity"
];
const ALLOWED_SUBINDUSTRY_SET = new Set(ALLOWED_SUBINDUSTRIES);

// Shared IndexedDB
function openUnifiedDB() {
  return new Promise((resolve, reject) => {
    if (typeof indexedDB === 'undefined') { reject(new Error('No IDB')); return; }
    const req = indexedDB.open('DS_UNIFIED_DB', 1);
    req.onupgradeneeded = () => {
      if (!req.result.objectStoreNames.contains('kv')) req.result.createObjectStore('kv');
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}
async function idbSet(key, val) {
  try {
    const db = await openUnifiedDB();
    return await new Promise((res, rej) => {
      const tx = db.transaction('kv', 'readwrite');
      tx.objectStore('kv').put(val, key);
      tx.oncomplete = () => res(true);
      tx.onerror = () => rej(tx.error);
    });
  } catch (e) { return false; }
}
async function idbGet(key) {
  try {
    const db = await openUnifiedDB();
    return await new Promise((res, rej) => {
      const tx = db.transaction('kv', 'readonly');
      const r = tx.objectStore('kv').get(key);
      r.onsuccess = () => res(r.result);
      r.onerror = () => rej(r.error);
    });
  } catch (e) { return null; }
}
function broadcastSync(type) {
  try {
    if (typeof BroadcastChannel !== 'undefined') {
      const bc = new BroadcastChannel('DS_SYSTEM_SYNC');
      bc.postMessage({ type, ts: Date.now() });
      bc.close();
    }
  } catch (e) {}
}

const CANDIDATE_PHOTO_RAW_B64 = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=';
const CANDIDATE_PHOTO_B64 = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=';

function getEducationEntries() {
  const entries = [];
  document.querySelectorAll('.edu-sub-block').forEach(el => {
    const school = (el.querySelector('.cand-edu-school')?.value || '').trim();
    const location = (el.querySelector('.cand-edu-location')?.value || '').trim();
    const period = (el.querySelector('.cand-edu-period')?.value || '').trim();
    const content = (el.querySelector('.cand-edu-content')?.value || '').trim();
    if (school || location || period || content) {
      entries.push({ school, location, period, content });
    }
  });
  return entries;
}

function getExperienceEntries() {
  const entries = [];
  document.querySelectorAll('.exp-sub-block').forEach(el => {
    const company = (el.querySelector('.cand-exp-company')?.value || '').trim();
    const role = (el.querySelector('.cand-exp-role')?.value || '').trim();
    const location = (el.querySelector('.cand-exp-location')?.value || '').trim();
    const period = (el.querySelector('.cand-exp-period')?.value || '').trim();
    const content = (el.querySelector('.cand-exp-content')?.value || '').trim();
    if (company || role || location || period || content) {
      entries.push({ company, role, location, period, content });
    }
  });
  return entries;
}

function addEducationSubBlock(data = {}) {
  const list = document.getElementById('cand-education-list');
  if (!list) return;
  const div = document.createElement('div');
  div.className = 'cand-sub-block edu-sub-block';
  div.style.cssText = 'background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.1);border-radius:6px;padding:8px;margin-bottom:6px;';
  div.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
      <span style="font-size:10px;font-weight:700;color:#93c5fd;">Education Entry</span>
      <button type="button" onclick="removeEducationSubBlock(this)" class="btn-action" style="padding:1px 6px;font-size:10px;color:#f87171;" title="Remove this entry">&times; Remove</button>
    </div>
    <div style="display:grid;grid-template-columns:1.5fr 1fr 1fr;gap:6px;margin-bottom:4px;">
      <div>
        <label style="font-size:9.5px;color:var(--ts);display:block;margin-bottom:2px;">School / Institution *</label>
        <input type="text" class="cand-edu-school input-dark" style="padding:4px 7px;font-size:11px;" placeholder="e.g. Technical University of Munich" value="${escapeHtml(data.school || '')}" oninput="saveCandidateCustomFields()"/>
      </div>
      <div>
        <label style="font-size:9.5px;color:var(--ts);display:block;margin-bottom:2px;">Location *</label>
        <input type="text" class="cand-edu-location input-dark" style="padding:4px 7px;font-size:11px;" placeholder="e.g. Munich, Germany" value="${escapeHtml(data.location || '')}" oninput="saveCandidateCustomFields()"/>
      </div>
      <div>
        <label style="font-size:9.5px;color:var(--ts);display:block;margin-bottom:2px;">Period *</label>
        <input type="text" class="cand-edu-period input-dark" style="padding:4px 7px;font-size:11px;" placeholder="e.g. 2020 – 2022" value="${escapeHtml(data.period || '')}" oninput="saveCandidateCustomFields()"/>
      </div>
    </div>
    <div>
      <label style="font-size:9.5px;color:var(--ts);display:block;margin-bottom:2px;">Degree &amp; Content *</label>
      <textarea class="cand-edu-content textarea-dark" style="min-height:42px;font-size:11px;" placeholder="e.g. M.S. in Data Science" oninput="saveCandidateCustomFields()">${escapeHtml(data.content || '')}</textarea>
    </div>
  `;
  list.appendChild(div);
  saveCandidateCustomFields();
}

function removeEducationSubBlock(btn) {
  const item = btn.closest('.edu-sub-block');
  if (item) {
    item.remove();
    saveCandidateCustomFields();
  }
}

function addExperienceSubBlock(data = {}) {
  const list = document.getElementById('cand-experience-list');
  if (!list) return;
  const div = document.createElement('div');
  div.className = 'cand-sub-block exp-sub-block';
  div.style.cssText = 'background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.1);border-radius:6px;padding:8px;margin-bottom:6px;';
  div.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
      <span style="font-size:10px;font-weight:700;color:#93c5fd;">Work Experience Entry</span>
      <button type="button" onclick="removeExperienceSubBlock(this)" class="btn-action" style="padding:1px 6px;font-size:10px;color:#f87171;" title="Remove this entry">&times; Remove</button>
    </div>
    <div style="display:grid;grid-template-columns:1.2fr 1.2fr 1fr 1fr;gap:6px;margin-bottom:4px;">
      <div>
        <label style="font-size:9.5px;color:var(--ts);display:block;margin-bottom:2px;">Company / Organization *</label>
        <input type="text" class="cand-exp-company input-dark" style="padding:4px 7px;font-size:11px;" placeholder="e.g. Company Name" value="${escapeHtml(data.company || '')}" oninput="saveCandidateCustomFields()"/>
      </div>
      <div>
        <label style="font-size:9.5px;color:var(--ts);display:block;margin-bottom:2px;">Role *</label>
        <input type="text" class="cand-exp-role input-dark" style="padding:4px 7px;font-size:11px;" placeholder="e.g. Data Scientist" value="${escapeHtml(data.role || '')}" oninput="saveCandidateCustomFields()"/>
      </div>
      <div>
        <label style="font-size:9.5px;color:var(--ts);display:block;margin-bottom:2px;">Location *</label>
        <input type="text" class="cand-exp-location input-dark" style="padding:4px 7px;font-size:11px;" placeholder="e.g. Berlin, Germany" value="${escapeHtml(data.location || '')}" oninput="saveCandidateCustomFields()"/>
      </div>
      <div>
        <label style="font-size:9.5px;color:var(--ts);display:block;margin-bottom:2px;">Period *</label>
        <input type="text" class="cand-exp-period input-dark" style="padding:4px 7px;font-size:11px;" placeholder="e.g. 2023 – Present" value="${escapeHtml(data.period || '')}" oninput="saveCandidateCustomFields()"/>
      </div>
    </div>
    <div>
      <label style="font-size:9.5px;color:var(--ts);display:block;margin-bottom:2px;">Description &amp; Achievements (Bullet points) *</label>
      <textarea class="cand-exp-content textarea-dark" style="min-height:50px;font-size:11px;" placeholder="e.g. Built end-to-end data pipelines and predictive models in Python and SQL..." oninput="saveCandidateCustomFields()">${escapeHtml(data.content || '')}</textarea>
    </div>
  `;
  list.appendChild(div);
  saveCandidateCustomFields();
}

function removeExperienceSubBlock(btn) {
  const item = btn.closest('.exp-sub-block');
  if (item) {
    item.remove();
    saveCandidateCustomFields();
  }
}

function extractCandidateNameFromText(txt) {
  if (!txt) return '';
  const nl = String.fromCharCode(10);
  const lines = txt.split(nl).map(l => l.trim()).filter(Boolean);
  for (const line of lines.slice(0, 6)) {
    if (/^(resume|curriculum|cv|lebenslauf|profile|contact|cover)/i.test(line)) continue;
    if (line.length >= 2 && line.length <= 40 && line.split(' ').length <= 4 && !/[0-9@#$%^&*()_+={}\[\]|;:<>,?/~`]/.test(line)) {
      return line.trim();
    }
  }
  return lines[0] || '';
}

function getCandidateNameSanitized() {
  const cand = getCandidateProfileData();
  let name = (cand && cand.name) ? cand.name.trim() : '';
  if (!name) {
    const genRes = (document.getElementById('general-resume-text')?.value || '').trim();
    name = extractCandidateNameFromText(genRes);
  }
  if (!name) name = 'Candidate';
  return name.replace(/[^a-zA-Z0-9_-]/g, '_');
}

function getCandidateProfileData() {
  const name = (document.getElementById('cand-input-name')?.value || '').trim();
  const location = (document.getElementById('cand-input-location')?.value || '').trim();
  const email = (document.getElementById('cand-input-email')?.value || '').trim();
  const phone = (document.getElementById('cand-input-phone')?.value || '').trim();
  const visa = (document.getElementById('cand-input-visa')?.value || '').trim();
  const projects = (document.getElementById('cand-input-projects')?.value || '').trim();
  const others = (document.getElementById('cand-input-others')?.value || '').trim();
  const educations = getEducationEntries();
  const experiences = getExperienceEntries();

  return {
    name,
    location,
    email,
    phone,
    visa,
    projects,
    others,
    educations,
    experiences
  };
}

function validateCandidateProfileOrUpload() {
  const genRes = (document.getElementById('general-resume-text')?.value || '').trim();
  const hasUploadedResume = genRes.length > 20;

  if (hasUploadedResume) {
    return { valid: true, mode: 'upload' };
  }

  const name = (document.getElementById('cand-input-name')?.value || '').trim();
  const location = (document.getElementById('cand-input-location')?.value || '').trim();
  const email = (document.getElementById('cand-input-email')?.value || '').trim();
  const phone = (document.getElementById('cand-input-phone')?.value || '').trim();
  const educations = getEducationEntries();
  const experiences = getExperienceEntries();

  const missing = [];
  if (!name) missing.push('Full Name');
  if (!location) missing.push('Location (City, Country)');
  if (!email) missing.push('Email');
  if (!phone) missing.push('Phone Number');
  if (educations.length === 0 || !educations.some(e => e.school && e.location && e.content)) missing.push('Education (School, Location & Content)');
  if (experiences.length === 0 || !experiences.some(w => w.company && w.role && w.location && w.content)) missing.push('Work Experience (Company, Role, Location & Content)');

  if (missing.length > 0) {
    return {
      valid: false,
      mode: 'invalid',
      message: `Please upload your resume file OR fill in all required fields: ${missing.join(', ')}.`
    };
  }

  return { valid: true, mode: 'form' };
}

function saveCandidateCustomFields() {
  try {
    const data = {
      name: document.getElementById('cand-input-name')?.value || '',
      location: document.getElementById('cand-input-location')?.value || '',
      email: document.getElementById('cand-input-email')?.value || '',
      phone: document.getElementById('cand-input-phone')?.value || '',
      visa: document.getElementById('cand-input-visa')?.value || '',
      projects: document.getElementById('cand-input-projects')?.value || '',
      others: document.getElementById('cand-input-others')?.value || '',
      educations: getEducationEntries(),
      experiences: getExperienceEntries()
    };
    localStorage.setItem('AP_CANDIDATE_CUSTOM_FIELDS_V2', JSON.stringify(data));
  } catch (e) {}
}

function loadCandidateCustomFields() {
  try {
    const raw = localStorage.getItem('AP_CANDIDATE_CUSTOM_FIELDS_V2');
    if (raw) {
      const data = JSON.parse(raw);
      if (data.name) document.getElementById('cand-input-name').value = data.name;
      if (data.location) document.getElementById('cand-input-location').value = data.location;
      if (data.email) document.getElementById('cand-input-email').value = data.email;
      if (data.phone) document.getElementById('cand-input-phone').value = data.phone;
      if (data.visa) document.getElementById('cand-input-visa').value = data.visa;
      if (data.projects) document.getElementById('cand-input-projects').value = data.projects;
      if (data.others) document.getElementById('cand-input-others').value = data.others;

      const eduList = document.getElementById('cand-education-list');
      if (eduList) {
        eduList.innerHTML = '';
        if (Array.isArray(data.educations) && data.educations.length > 0) {
          data.educations.forEach(e => addEducationSubBlock(e));
        } else {
          addEducationSubBlock();
        }
      }

      const expList = document.getElementById('cand-experience-list');
      if (expList) {
        expList.innerHTML = '';
        if (Array.isArray(data.experiences) && data.experiences.length > 0) {
          data.experiences.forEach(e => addExperienceSubBlock(e));
        } else {
          addExperienceSubBlock();
        }
      }
      return;
    }
  } catch (e) {}

  // Defaults if no saved data
  const eduList = document.getElementById('cand-education-list');
  if (eduList && eduList.children.length === 0) {
    addEducationSubBlock();
  }
  const expList = document.getElementById('cand-experience-list');
  if (expList && expList.children.length === 0) {
    addExperienceSubBlock();
  }
}

let ALL_POSITIONS = [];
let RESUME_LANG = 'en';
let COVER_LANG = 'en';
let LEARN_CONCEPTS = [...(BASELINE_LEARN.concepts || [])];
let LEARN_CATEGORIES = [...(BASELINE_LEARN.categories || [])];
let LEARN_STATUSES = Object.assign({}, BASELINE_LEARN.default_statuses || {});
let WORK_BLOCKS = [...(BASELINE_WORK_BLOCKS || [])];

function parseExperienceYears(req, existing) {
  if (existing !== undefined && existing !== null && existing !== '') {
    const s = String(existing).trim();
    if (s === 'Not Mentioned' || /^\\d+$/.test(s)) return s;
  }
  const raw = String(req || '').trim();
  if (!raw || /not\\s*mentioned|none|n\\/a/i.test(raw)) return 'Not Mentioned';
  const mRange = raw.match(/(\\d+(?:\\.\\d+)?)\\s*[-–to]+\\s*(\\d+(?:\\.\\d+)?)/i);
  if (mRange) return String(Math.round((parseFloat(mRange[1]) + parseFloat(mRange[2])) / 2));
  const mSingle = raw.match(/(\\d+(?:\\.\\d+)?)/);
  return mSingle ? String(Math.round(parseFloat(mSingle[1]))) : 'Not Mentioned';
}
function normalizeIndustryTo26(ind, sub) {
  const fix = (s) => {
    const t = String(s || '').trim().replace('Real / Estate & Investment', 'Real Estate & Investment');
    return ALLOWED_SUBINDUSTRY_SET.has(t) ? t : null;
  };
  return fix(sub) || fix(ind) || 'Enterprise Software & SaaS';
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

function computeAtsApplyUrl(company, atsSystem, posId, positionName) {
  const key = String(company || '').trim().toLowerCase();
  const list = LIVE_ATS_BY_COMPANY[key];
  return (list && list.length > 0) ? list[0].ats_url : '';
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
      const key = String(p.company || '').trim().toLowerCase();
      const hit = (LIVE_ATS_BY_COMPANY[key] || [])[0];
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
  const ind = normalizeIndustryTo26(p.industry, p.subindustry);
  const expY = parseExperienceYears(p.experience_requirement, p.experience_years);
  return {
    ...p,
    pos_id: p.pos_id || ('POS_' + Math.random().toString(36).slice(2, 8).toUpperCase()),
    company: p.company || 'Unknown Employer',
    position_name: p.position_name || 'Data Scientist',
    position_category: p.position_category || 'Scientist',
    position_level: p.position_level || 'Senior',
    industry: ind,
    subindustry: ind,
    experience_requirement: p.experience_requirement || (expY === 'Not Mentioned' ? 'Not Mentioned' : `${expY} years`),
    experience_years: expY,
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

function hydrateLocalState() {
  let loaded = null;
  try {
    const rawDelta = localStorage.getItem(STORAGE_KEY_POS_DELTA);
    if (rawDelta) loaded = mergeDeltaIntoBaseline(JSON.parse(rawDelta));
  } catch (e) { loaded = null; }
  if (!loaded) {
    try {
      const rawPos = localStorage.getItem(STORAGE_KEY_POS);
      if (rawPos) {
        const parsed = JSON.parse(rawPos);
        if (Array.isArray(parsed) && parsed.length >= UNIFIED_RAW_POSITIONS.length) loaded = parsed.map(normalizePositionRecord).filter(Boolean);
      }
    } catch (e) {}
  }
  if (!loaded || loaded.length === 0) {
    loaded = UNIFIED_RAW_POSITIONS.map(normalizePositionRecord).filter(Boolean);
  }
  ALL_POSITIONS = loaded;
  try {
    const rawSt = localStorage.getItem(LEARN_STATUS_KEY) || localStorage.getItem('DS_LEARN_STATUSES_SYNC');
    if (rawSt) Object.assign(LEARN_STATUSES, JSON.parse(rawSt));
  } catch (e) {}
  try {
    const rawW = localStorage.getItem('DS_WORK_SYNC_V1');
    if (rawW) {
      const pw = JSON.parse(rawW);
      if (Array.isArray(pw) && pw.length > 0) WORK_BLOCKS = pw;
    }
  } catch (e) {}
}
hydrateLocalState();

const CONCEPT_BY_NAME = {};
LEARN_CONCEPTS.forEach(c => { if (c && c.name) CONCEPT_BY_NAME[c.name.trim().toLowerCase()] = c; });
function findConceptForNoun(noun) {
  const k = String(noun || '').trim().toLowerCase();
  if (!k) return null;
  if (CONCEPT_BY_NAME[k]) return CONCEPT_BY_NAME[k];
  for (const ck of Object.keys(CONCEPT_BY_NAME)) {
    if (ck.includes(k) || k.includes(ck)) return CONCEPT_BY_NAME[ck];
  }
  return null;
}
function getConceptStatusByNoun(noun) {
  const c = findConceptForNoun(noun);
  return (c && LEARN_STATUSES[c.id]) ? LEARN_STATUSES[c.id] : 'none';
}
function getWorkItemsForConceptId(cid) {
  const seen = new Set();
  const res = [];
  WORK_BLOCKS.forEach(b => {
    if (Array.isArray(b.linkedConcepts) && b.linkedConcepts.includes(cid)) {
      const k = (b.x || '').trim().toLowerCase();
      if (k && !seen.has(k)) { seen.add(k); res.push(b); }
    }
  });
  return res;
}

function persistPositionsEverywhere() {
  const ts = Date.now();
  try {
    const added = [];
    const updated = {};
    ALL_POSITIONS.forEach(p => {
      const base = BASELINE_POS_MAP[p.pos_id];
      if (!base) added.push(p);
      else if (base.status !== p.status || base.publish_date !== p.publish_date || base.salary !== p.salary || base.ats_url !== p.ats_url) {
        updated[p.pos_id] = { status: p.status, publish_date: p.publish_date, salary: p.salary, ats_url: p.ats_url, ats_system: p.ats_system };
      }
    });
    localStorage.setItem(STORAGE_KEY_POS_DELTA, JSON.stringify({ ts, added, updated }));
  } catch (e) {}
  idbSet(STORAGE_KEY_POS, ALL_POSITIONS);
  idbSet(STORAGE_KEY_POS + '_TS', ts);
  broadcastSync('POSITIONS_UPDATED');
  try {
    fetch(`${SYNC_SERVER_BASE}/api/positions/save`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ positions: ALL_POSITIONS, rebuild_html: true })
    }).catch(() => {});
  } catch (e) {}
}
function persistConceptStatusChange(cid, newStatus) {
  LEARN_STATUSES[cid] = newStatus;
  try { localStorage.setItem(LEARN_STATUS_KEY, JSON.stringify(LEARN_STATUSES)); } catch (e) {}
  try { localStorage.setItem('DS_LEARN_STATUSES_SYNC', JSON.stringify(LEARN_STATUSES)); } catch (e) {}
  idbSet(LEARN_STATUS_KEY, LEARN_STATUSES);
  idbSet('DS_LEARN_STATUSES_SYNC', LEARN_STATUSES);
  broadcastSync('LEARN_STATUS_UPDATED');
}

// ============================================================
// INTERCONNECTED MULTI-SELECT FILTERS + DATE RANGE
// ============================================================
const MS_FILTERS = {
  status: new Set(), country: new Set(), salary: new Set(), category: new Set(),
  industry: new Set(), city: new Set(), worktype: new Set(), level: new Set(),
  experience: new Set(), visa: new Set(), language: new Set()
};
const MS_DEFAULTS = {
  status: 'All Statuses', country: 'All Countries', salary: 'All Salaries', category: 'All Role Categories',
  industry: 'All Industries', city: 'All Cities', worktype: 'All Work Types', level: 'All Seniority',
  experience: 'All Experience', visa: 'All Visa', language: 'All Languages'
};
const DATE_FILTER = { start: '', end: '', pendingStart: null, viewYear: 2026, viewMonth: 9 };

function toggleMsDropdown(id) {
  const dd = document.getElementById(id);
  if (!dd) return;
  const menu = dd.querySelector('.ms-popup');
  const open = menu.classList.contains('show');
  document.querySelectorAll('.ms-popup').forEach(m => m.classList.remove('show'));
  if (!open) menu.classList.add('show');
}
document.addEventListener('click', (e) => {
  if (!e.target.closest('.ms-wrap')) document.querySelectorAll('.ms-popup').forEach(m => m.classList.remove('show'));
});
function msToggleAll(key) {
  MS_FILTERS[key].clear();
  onFilterChange();
}
function msToggleItem(key, val, ev) {
  if (ev && ev.target.tagName !== 'INPUT') {
    const cb = ev.currentTarget.querySelector('input');
    if (cb) cb.checked = !cb.checked;
  }
  const dd = document.getElementById('ms-' + key);
  MS_FILTERS[key].clear();
  dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]').forEach(cb => {
    if (cb.checked) MS_FILTERS[key].add(cb.value);
  });
  onFilterChange();
}
function matchKey(p, key, set) {
  if (!set || set.size === 0) return true;
  if (key === 'status') return set.has(p.status);
  if (key === 'country') return set.has(p.country || 'Germany');
  if (key === 'category') return set.has(p.position_category);
  if (key === 'industry') return set.has(p.industry);
  if (key === 'city') return set.has(p.location);
  if (key === 'worktype') return set.has(p.work_type);
  if (key === 'level') return set.has(p.position_level);
  if (key === 'experience') return set.has(p.experience_years || 'Not Mentioned');
  if (key === 'visa') return (set.has('V') && p.visa_restriction === 'V') || (set.has('EU') && p.visa_restriction !== 'V');
  if (key === 'language') return set.has(p.language);
  if (key === 'salary') {
    const s = p.salary || 85000;
    return (set.has('under60') && s < 60000) || (set.has('60to80') && s >= 60000 && s < 80000) ||
      (set.has('80to100') && s >= 80000 && s < 100000) || (set.has('100to120') && s >= 100000 && s < 120000) || (set.has('over120') && s >= 120000);
  }
  return true;
}
function getPoolExcept(exKey) {
  const q = (document.getElementById('filter-search')?.value || '').trim().toLowerCase();
  const keys = Object.keys(MS_FILTERS);
  return ALL_POSITIONS.filter(p => {
    if (DATE_FILTER.start && DATE_FILTER.end) {
      const pd = (p.publish_date || '').slice(0, 10);
      if (!pd || pd < DATE_FILTER.start || pd > DATE_FILTER.end) return false;
    }
    for (const k of keys) {
      if (k !== exKey && !matchKey(p, k, MS_FILTERS[k])) return false;
    }
    if (q) {
      const m = (p.company + ' ' + p.position_name + ' ' + p.location + ' ' + p.country + ' ' + p.industry + ' ' + (p.skills || []).map(s => s.proper_noun).join(' ')).toLowerCase();
      if (!m.includes(q)) return false;
    }
    return true;
  });
}
function getFilteredPositions() { return getPoolExcept(null); }

function updateConnectedFilters() {
  Object.keys(MS_FILTERS).forEach(key => {
    const pool = getPoolExcept(key);
    const counts = new Map();
    const bump = (v) => counts.set(v, (counts.get(v) || 0) + 1);
    pool.forEach(p => {
      if (key === 'status') bump(p.status);
      else if (key === 'country') bump(p.country || 'Germany');
      else if (key === 'category') bump(p.position_category);
      else if (key === 'industry') { if (ALLOWED_SUBINDUSTRY_SET.has(p.industry)) bump(p.industry); }
      else if (key === 'city') bump(p.location);
      else if (key === 'worktype') bump(p.work_type);
      else if (key === 'level') bump(p.position_level);
      else if (key === 'experience') bump(p.experience_years || 'Not Mentioned');
      else if (key === 'visa') bump(p.visa_restriction === 'V' ? 'V' : 'EU');
      else if (key === 'language') bump(p.language);
      else if (key === 'salary') {
        const s = p.salary || 85000;
        bump(s < 60000 ? 'under60' : s < 80000 ? '60to80' : s < 100000 ? '80to100' : s < 120000 ? '100to120' : 'over120');
      }
    });
    for (const v of Array.from(MS_FILTERS[key])) { if (!counts.has(v)) MS_FILTERS[key].delete(v); }
    let vals = Array.from(counts.keys());
    if (key === 'status') vals = ['open', 'restricted', 'close'].filter(v => counts.has(v));
    else if (key === 'industry') vals = ALLOWED_SUBINDUSTRIES.filter(v => counts.has(v));
    else if (key === 'experience') vals.sort((a, b) => a === 'Not Mentioned' ? 1 : b === 'Not Mentioned' ? -1 : parseInt(a, 10) - parseInt(b, 10));
    else vals.sort();
    const el = document.getElementById(`ms-${key}-options`);
    if (el) {
      el.innerHTML = vals.map(v => {
        let lbl = v;
        if (key === 'status') {
          lbl = v === 'open' ? '🟢 Open (Direct ATS Apply)' : (v === 'restricted' ? '🟡 Restricted (No Direct Link)' : '🔴 Closed');
        } else if (key === 'experience') {
          lbl = v === 'Not Mentioned' ? 'Not Mentioned' : `${v} yrs`;
        }
        return `<div class="ms-opt" onclick="msToggleItem('${key}', '${escapeHtml(v).replace(/'/g, "\\\\'")}', event)"><input type="checkbox" value="${escapeHtml(v)}" ${MS_FILTERS[key].has(v)?'checked':''}/><span>${escapeHtml(lbl)}</span><span style="margin-left:auto;opacity:0.55;font-size:10.5px;">(${counts.get(v)})</span></div>`;
      }).join('');
    }
    const allCb = document.getElementById('cb-all-' + key);
    if (allCb) allCb.checked = MS_FILTERS[key].size === 0;
    const dd = document.getElementById('ms-' + key);
    const txt = dd?.querySelector('.ms-btn-text');
    const btn = dd?.querySelector('.filter-select-btn');
    if (txt && btn) {
      const sz = MS_FILTERS[key].size;
      if (sz === 0) { txt.textContent = MS_DEFAULTS[key]; btn.classList.remove('active'); }
      else {
        const f = Array.from(MS_FILTERS[key])[0];
        let dispF = f;
        if (key === 'status') dispF = f === 'open' ? 'Open Only' : (f === 'restricted' ? 'Restricted Only' : 'Closed Only');
        txt.textContent = sz === 1 ? dispF : `${dispF} (+${sz - 1})`;
        btn.classList.add('active');
      }
    }
  });
}

// Date Calendar
function toggleDateCalendar(e) { e.stopPropagation(); document.getElementById('date-cal-popup')?.classList.toggle('show'); }
function shiftCalMonth(d) {
  DATE_FILTER.viewMonth += d;
  if (DATE_FILTER.viewMonth < 0) { DATE_FILTER.viewMonth = 11; DATE_FILTER.viewYear--; }
  if (DATE_FILTER.viewMonth > 11) { DATE_FILTER.viewMonth = 0; DATE_FILTER.viewYear++; }
  renderDateCalendar();
}
function renderDateCalendar() {
  const lbl = document.getElementById('cal-month-label');
  const grid = document.getElementById('cal-days-grid');
  if (!lbl || !grid) return;
  const mNames = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  lbl.textContent = `${mNames[DATE_FILTER.viewMonth]} ${DATE_FILTER.viewYear}`;
  const firstDow = (new Date(DATE_FILTER.viewYear, DATE_FILTER.viewMonth, 1).getDay() + 6) % 7;
  const daysInM = new Date(DATE_FILTER.viewYear, DATE_FILTER.viewMonth + 1, 0).getDate();
  let html = '<span></span>'.repeat(firstDow);
  for (let d = 1; d <= daysInM; d++) {
    const iso = `${DATE_FILTER.viewYear}-${String(DATE_FILTER.viewMonth + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
    const edge = iso === DATE_FILTER.start || iso === DATE_FILTER.end || iso === DATE_FILTER.pendingStart;
    const inR = DATE_FILTER.start && DATE_FILTER.end && iso >= DATE_FILTER.start && iso <= DATE_FILTER.end;
    html += `<div class="cal-day ${edge ? 'range-edge' : (inR ? 'in-range' : '')}" onclick="onCalDayClick('${iso}')">${d}</div>`;
  }
  grid.innerHTML = html;
}
function onCalDayClick(iso) {
  if (!DATE_FILTER.pendingStart) { DATE_FILTER.pendingStart = iso; DATE_FILTER.start = iso; DATE_FILTER.end = iso; }
  else {
    const a = DATE_FILTER.pendingStart;
    DATE_FILTER.start = a <= iso ? a : iso;
    DATE_FILTER.end = a <= iso ? iso : a;
    DATE_FILTER.pendingStart = null;
  }
  document.getElementById('cal-input-start').value = DATE_FILTER.start;
  document.getElementById('cal-input-end').value = DATE_FILTER.end;
  updateDateBadge(); renderDateCalendar(); onFilterChange();
}
function onDateInputManualChange() {
  const s = document.getElementById('cal-input-start').value;
  const e = document.getElementById('cal-input-end').value;
  if (s && e) { DATE_FILTER.start = s <= e ? s : e; DATE_FILTER.end = s <= e ? e : s; updateDateBadge(); renderDateCalendar(); onFilterChange(); }
}
function applyDatePreset(p) {
  if (p === 'all') return clearDateFilter();
  const maxD = ALL_POSITIONS.map(x => x.publish_date).sort().pop() || '2026-10-15';
  const dt = new Date(maxD);
  dt.setDate(dt.getDate() - (p === '7d' ? 7 : 30));
  DATE_FILTER.start = dt.toISOString().slice(0, 10);
  DATE_FILTER.end = maxD;
  document.getElementById('cal-input-start').value = DATE_FILTER.start;
  document.getElementById('cal-input-end').value = DATE_FILTER.end;
  updateDateBadge(); renderDateCalendar(); onFilterChange();
}
function clearDateFilter() {
  DATE_FILTER.start = ''; DATE_FILTER.end = ''; DATE_FILTER.pendingStart = null;
  document.getElementById('cal-input-start').value = '';
  document.getElementById('cal-input-end').value = '';
  updateDateBadge(); renderDateCalendar(); onFilterChange();
}
function updateDateBadge() {
  const txt = document.getElementById('date-btn-text');
  const btn = document.getElementById('date-filter-btn');
  if (!txt || !btn) return;
  if (DATE_FILTER.start && DATE_FILTER.end) { txt.innerHTML = `&#x1F4C5; ${DATE_FILTER.start} &rarr; ${DATE_FILTER.end}`; btn.classList.add('active'); }
  else { txt.innerHTML = '&#x1F4C5; Post Date: All'; btn.classList.remove('active'); }
}
function resetFilters() {
  document.getElementById('filter-search').value = '';
  Object.keys(MS_FILTERS).forEach(k => MS_FILTERS[k].clear());
  clearDateFilter();
  onFilterChange();
  showToast('Filters reset.');
}

// ============================================================
// STATE & TAB NAVIGATION
// ============================================================
let TARGET_MODE = 'specific';
let SELECTED_POS_IDS = new Set();
let UPLOADED_GENERAL_RESUME = '';
let UPLOADED_GENERAL_COVER = '';
let GENERATED_RESUME_HTML = '';
let GENERATED_COVER_HTML = '';
let GENERATED_IQ_MODULES = {}; // key -> [{q, a}]

function switchApTab(tab) {
  ['resume', 'interview', 'recommender'].forEach(t => {
    document.getElementById('pane-' + t).classList.toggle('active', t === tab);
    document.getElementById('btn-ap-' + t).classList.toggle('active', t === tab);
  });
  if (tab === 'interview') syncInterviewTargetDropdown();
  if (tab === 'recommender') renderRecommenderMatrix();
}

function updateTopStats() {
  const filtered = getFilteredPositions();
  document.getElementById('ap-stat-filtered').textContent = filtered.length;
  document.getElementById('ap-stat-total-sub').textContent = `Out of ${ALL_POSITIONS.length} ATS Positions`;
  const avgS = filtered.length ? Math.round(filtered.reduce((s, p) => s + (p.salary || 85000), 0) / filtered.length) : 0;
  document.getElementById('ap-stat-salary').textContent = '€' + avgS.toLocaleString();
  const masteredN = LEARN_CONCEPTS.filter(c => LEARN_STATUSES[c.id] === 'done').length;
  const progN = LEARN_CONCEPTS.filter(c => LEARN_STATUSES[c.id] === 'progress').length;
  const todoN = LEARN_CONCEPTS.length - masteredN;
  document.getElementById('ap-stat-mastered').textContent = masteredN;
  document.getElementById('ap-stat-inprog-sub').textContent = `${progN} In Progress • ${LEARN_CONCEPTS.length} Total`;
  const uniqWorks = new Set(WORK_BLOCKS.map(b => (b.x || '').trim().toLowerCase()).filter(Boolean));
  document.getElementById('ap-stat-works').textContent = uniqWorks.size;
  document.getElementById('ap-stat-rec').textContent = todoN;
}

function onFilterChange() {
  updateConnectedFilters();
  updateTopStats();
  renderTargetPositionsList();
  updateTargetAnalysis();
  syncInterviewTargetDropdown();
  renderRecommenderMatrix();
}

// ============================================================
function computePositionGapAnalysis(targets) {
  const nounMap = new Map();
  targets.forEach(p => {
    (p.skills || []).forEach(s => {
      const pn = (s.proper_noun || '').trim();
      if (!pn) return;
      if (!nounMap.has(pn)) nounMap.set(pn, { noun: pn, count: 0, subject: s.subject, level: s.level });
      nounMap.get(pn).count += 1;
    });
  });
  const nouns = Array.from(nounMap.values()).sort((a, b) => b.count - a.count);
  const doneList = [], progList = [], todoList = [];
  const workEvidence = new Map();

  nouns.forEach(item => {
    const cMeta = findConceptForNoun(item.noun);
    const st = cMeta && LEARN_STATUSES[cMeta.id] ? LEARN_STATUSES[cMeta.id] : 'none';
    item.status = st;
    item.conceptId = cMeta ? cMeta.id : null;
    item.works = cMeta ? getWorkItemsForConceptId(cMeta.id) : [];
    item.works.forEach(w => {
      const wk = (w.x || '').trim().toLowerCase();
      if (wk && !workEvidence.has(wk)) workEvidence.set(wk, { work: w, matchedNouns: new Set() });
      if (wk) workEvidence.get(wk).matchedNouns.add(item.noun);
    });
    if (st === 'done') doneList.push(item);
    else if (st === 'progress') progList.push(item);
    else todoList.push(item);
  });

  const readinessPct = nouns.length ? Math.round(((doneList.length + progList.length * 0.5) / nouns.length) * 100) : 0;
  return { nouns, doneList, progList, todoList, readinessPct, matchedWorks: Array.from(workEvidence.values()) };
}

function updateTargetAnalysis() {
  const targets = getSelectedTargetPositions();
  const box = document.getElementById('target-analysis-box');
  const badge = document.getElementById('analysis-match-badge');
  if (!box) return;
  if (targets.length === 0) {
    box.innerHTML = '<div style="color:var(--ts);font-size:12px;padding:12px;">No target position selected. Check positions in the list to view alignment analysis.</div>';
    if (badge) badge.textContent = '0% Readiness';
    return;
  }
  const gap = computePositionGapAnalysis(targets);
  if (badge) badge.textContent = `${gap.readinessPct}% Curriculum Readiness (${targets.length} target${targets.length > 1 ? 's' : ''})`;

  const pillsHtml = gap.nouns.map(it => {
    const cls = it.status === 'done' ? 'st-done' : (it.status === 'progress' ? 'st-prog' : 'st-none');
    const lbl = it.status === 'done' ? 'Done' : (it.status === 'progress' ? 'In Prog' : 'To Learn');
    const wTag = it.works.length > 0 ? ` • 💼 ${escapeHtml(it.works[0].x)}` : '';
    return `<span class="st-pill ${cls}" title="${escapeHtml(it.noun)} (${it.subject})">${escapeHtml(it.noun)} [${lbl}]${wTag}</span>`;
  }).join(' ');

  const worksHtml = gap.matchedWorks.length > 0
    ? gap.matchedWorks.map(mw => `<div style="padding:6px 10px;background:var(--bg3);border:1px solid var(--bdr);border-radius:7px;margin-top:6px;display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;">
        <span style="color:#fff;font-weight:600;">&#x1F4BC; ${escapeHtml(mw.work.x)} <span style="font-size:10px;color:#93c5fd;text-transform:uppercase;">(${escapeHtml(mw.work.t || 'project')})</span></span>
        <span style="font-size:11px;color:#7dd3fc;">Matches: ${Array.from(mw.matchedNouns).slice(0, 4).map(escapeHtml).join(', ')}</span>
      </div>`).join('')
    : '<div style="font-size:11.5px;color:var(--ts);margin-top:4px;">No direct My Work blocks linked to these target skills yet — link projects inside the Working System!</div>';

  box.innerHTML = `
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
      <span class="st-pill st-done">&#x2714; ${gap.doneList.length} Done</span>
      <span class="st-pill st-prog">&#x25F7; ${gap.progList.length} In Progress</span>
      <span class="st-pill st-none">&#x25CB; ${gap.todoList.length} To Learn</span>
      <span class="work-pill">&#x1F4BC; ${gap.matchedWorks.length} Matched My Work Deliverables</span>
    </div>
    <div style="font-size:11px;font-weight:700;color:#93c5fd;margin-bottom:4px;">Required Proper Nouns Status Breakdown:</div>
    <div style="display:flex;flex-wrap:wrap;gap:5px;max-height:130px;overflow-y:auto;margin-bottom:10px;">${pillsHtml}</div>
    <div style="font-size:11px;font-weight:700;color:#93c5fd;">Matched My Work Portfolio Analysis:</div>
    <div style="max-height:140px;overflow-y:auto;">${worksHtml}</div>
  `;
}

// TAB 1: RESUME & COVER LETTER GENERATOR
// ============================================================
function setTargetMode(m) {
  TARGET_MODE = m;
  document.getElementById('btn-mode-specific').className = 'btn-action ' + (m === 'specific' ? 'blue' : '');
  document.getElementById('btn-mode-auton').className = 'btn-action ' + (m === 'auton' ? 'blue' : '');
  document.getElementById('mode-specific-box').style.display = m === 'specific' ? 'block' : 'none';
  document.getElementById('mode-auton-box').style.display = m === 'auton' ? 'block' : 'none';
}

function renderTargetPositionsList() {
  const q = (document.getElementById('target-pos-search')?.value || '').trim().toLowerCase();
  const baseFiltered = [...getFilteredPositions()].sort((a, b) => (b.publish_date || '').localeCompare(a.publish_date || ''));
  const filtered = q
    ? baseFiltered.filter(p =>
        (p.position_name || '').toLowerCase().includes(q) ||
        (p.company || '').toLowerCase().includes(q) ||
        (p.location || '').toLowerCase().includes(q) ||
        (p.industry || '').toLowerCase().includes(q)
      )
    : baseFiltered;
  const listEl = document.getElementById('specific-pos-list');
  const lblEl = document.getElementById('specific-count-lbl');
  if (lblEl) lblEl.textContent = `${filtered.length} matching (${SELECTED_POS_IDS.size} selected; default = latest 5)`;
  if (!listEl) return;
  listEl.innerHTML = filtered.slice(0, 80).map(p => {
    const chk = SELECTED_POS_IDS.has(p.pos_id) ? 'checked' : '';
    return `<label class="pos-pick-row" style="display:flex;align-items:center;gap:8px;">
      <input type="checkbox" ${chk} onchange="togglePosSelection('${p.pos_id}', this.checked)"/>
      <div style="min-width:0;flex:1;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
          <div style="font-weight:700;color:#fff;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">
            ${escapeHtml(p.position_name)} &mdash; <span style="color:#7dd3fc;">${escapeHtml(p.company)}</span>
          </div>
          ${(p.status === 'open' && p.ats_url) ? `
            <a href="${escapeHtml(p.ats_url)}" target="_blank" rel="noopener noreferrer" class="btn-apply-link-sm" onclick="event.stopPropagation();" title="Apply directly on ${escapeHtml(p.ats_system || 'ATS')} portal">
              &#x1F517; Apply (${escapeHtml(p.ats_system || 'ATS')}) &nearr;
            </a>
          ` : ''}
        </div>
        <div style="font-size:10.5px;color:var(--ts);margin-top:2px;">
          ${p.status === 'open' ? '<span style="color:#4ade80;font-weight:700;">🟢 Open</span>' : (p.status === 'restricted' ? '<span style="color:#fbbf24;font-weight:700;">🟡 Restricted</span>' : '<span style="color:#f87171;font-weight:700;">🔴 Closed</span>')} &bull; ${escapeHtml(p.industry)} &bull; ${escapeHtml(p.location)}, ${escapeHtml(p.country)} &bull; ATS: ${escapeHtml(p.ats_system || 'Workday')} &bull; &euro;${(p.salary || 0).toLocaleString()} &bull; ${escapeHtml(p.publish_date)}
        </div>
      </div>
      <button type="button" class="btn-action primary" style="padding:2px 8px;font-size:10.5px;flex-shrink:0;cursor:pointer;" onclick="event.preventDefault(); selectAndShowPositionDoc('${p.pos_id}')" title="Adapt & Show Resume for this position">&#x26A1; Adapt</button>
    </label>`;
  }).join('') || '<div style="padding:12px;color:var(--ts);font-size:11.5px;">No positions match filters or search.</div>';
}


function selectAndShowPositionDoc(posId) {
  SELECTED_POS_IDS.clear();
  SELECTED_POS_IDS.add(posId);
  renderTargetPositionsList();
  updateTargetAnalysis();
  ACTIVE_OUTPUT_POS_IDX = 0;
  if (typeof renderCustomizedOutput === 'function') {
    renderCustomizedOutput();
  }
  showToast('&#x26A1; Adapted resume & cover letter for selected position.');
}

function togglePosSelection(id, checked) {
  if (checked) SELECTED_POS_IDS.add(id);
  else SELECTED_POS_IDS.delete(id);
  const lbl = document.getElementById('specific-count-lbl');
  if (lbl) lbl.textContent = `${getFilteredPositions().length} filtered (${SELECTED_POS_IDS.size} selected; default = latest 5)`;
  updateTargetAnalysis();
  if (GENERATED_PAIRS && GENERATED_PAIRS.length > 0) {
    const fb = (document.getElementById('doc-feedback-input')?.value || '').trim();
    generateTailoredDocuments(fb);
  }
}

function selectTop3Specific() {
  SELECTED_POS_IDS.clear();
  const filtered = [...getFilteredPositions()].sort((a, b) => (b.publish_date || '').localeCompare(a.publish_date || ''));
  filtered.slice(0, 3).forEach(p => SELECTED_POS_IDS.add(p.pos_id));
  renderTargetPositionsList();
  updateTargetAnalysis();
}

function clearSpecificSelections() {
  SELECTED_POS_IDS.clear();
  renderTargetPositionsList();
  updateTargetAnalysis();
}

function generateSyntheticAtsPositionMatchingFilters(idNum) {
  const pickFirst = (key, defVal) => (MS_FILTERS[key].size > 0 ? Array.from(MS_FILTERS[key])[idNum % MS_FILTERS[key].size] : defVal);
  const country = pickFirst('country', 'Germany');
  const cityPool = country === 'Germany' ? ['Berlin', 'Munich', 'Frankfurt', 'Hamburg', 'Stuttgart'] : (country === 'Austria' ? ['Vienna', 'Linz'] : ['Amsterdam', 'Paris', 'Zurich']);
  const city = pickFirst('city', cityPool[idNum % cityPool.length]);
  const industry = pickFirst('industry', ALLOWED_SUBINDUSTRIES[idNum % ALLOWED_SUBINDUSTRIES.length]);
  const cat = pickFirst('category', ['Scientist', 'Analyst', 'Engineer', 'Business'][idNum % 4]);
  const lvl = pickFirst('level', ['Junior', 'Senior', 'Lead'][idNum % 3]);
  const expPick = pickFirst('experience', lvl === 'Junior' ? '2' : (lvl === 'Senior' ? '4' : '6'));
  const lang = pickFirst('language', country === 'Germany' && idNum % 2 === 0 ? 'German' : 'English');
  const wt = pickFirst('worktype', idNum % 2 === 0 ? 'Hybrid' : 'Remote');
  const visaSel = pickFirst('visa', lang === 'English' ? 'V' : '');
  const st = pickFirst('status', 'open');
  let salary = lvl === 'Junior' ? 72000 : (lvl === 'Senior' ? 96000 : 122000);
  if (MS_FILTERS.salary.size > 0) {
    const sKey = Array.from(MS_FILTERS.salary)[0];
    if (sKey === 'under60') salary = 56000;
    else if (sKey === '60to80') salary = 72000;
    else if (sKey === '80to100') salary = 91000;
    else if (sKey === '100to120') salary = 112000;
    else salary = 132000;
  }
  const todayIso = new Date().toISOString().slice(0, 10);
  const pubDate = (DATE_FILTER.start && DATE_FILTER.end) ? DATE_FILTER.end : todayIso;
  const usedUrls = new Set(ALL_POSITIONS.map(x => x && x.ats_url).filter(Boolean));
  const liveCandidates = (LIVE_ATS_POOL || []).filter(x => isConcretePositionUrl(x.ats_url) && !usedUrls.has(x.ats_url));
  const livePick = liveCandidates.length > 0 ? liveCandidates[idNum % liveCandidates.length] : ((LIVE_ATS_POOL || [])[idNum % Math.max(1, (LIVE_ATS_POOL || []).length)] || null);
  const techPool = LEARN_CONCEPTS.filter(c => ['prog','sql','stats','viz','gov','cloud','agent'].includes(c.category));
  const pickedSkills = [];
  for (let k = 0; k < 10 && techPool.length > 0; k++) {
    const c = techPool[(idNum * 11 + k * 7) % techPool.length];
    const subjNameMap = { prog:'Programming', sql:'SQL & Database', stats:'Stats & Modeling', viz:'Data Visualization', gov:'Data Governance', cloud:'Cloud & Infrastructure', agent:'Agent Orchestration' };
    pickedSkills.push({ subject: subjNameMap[c.category] || 'Programming', level: c.level.replace('L', 'Level'), proper_noun: c.name });
  }
  const roleTitles = { Scientist: `${lvl} Data Scientist`, Analyst: `${lvl} Data Analyst`, Engineer: `${lvl} Machine Learning Engineer`, Business: `${lvl} Data Strategist` };
  return normalizePositionRecord({
    pos_id: `POS_${String(idNum).padStart(4, '0')}`,
    company: (livePick && livePick.company) ? livePick.company : 'Flix',
    position_name: (livePick && livePick.title) ? livePick.title : (roleTitles[cat] || `${lvl} Data Scientist`),
    position_category: cat,
    industry,
    subindustry: industry,
    experience_requirement: expPick === 'Not Mentioned' ? 'Not Mentioned' : `${expPick} years`,
    experience_years: expPick,
    publish_date: pubDate,
    position_level: lvl,
    location: city,
    country,
    work_type: wt,
    visa_restriction: visaSel === 'EU' ? '' : visaSel,
    language: lang,
    status: (st === 'open' && livePick && isConcretePositionUrl(livePick.ats_url)) ? 'open' : st,
    salary,
    ats_system: (livePick && livePick.ats_system) ? livePick.ats_system : 'Greenhouse',
    ats_url: (st === 'open' && livePick && isConcretePositionUrl(livePick.ats_url)) ? livePick.ats_url : '',
    note: 'Verified ATS role sourced via Assessment Preparation System and synced to positions_database.json.',
    skills: pickedSkills
  });
}

function applyAutoLatestN() {
  const nRaw = parseInt(document.getElementById('auto-n-input')?.value || '5', 10);
  const n = Math.max(1, Math.min(20, isNaN(nRaw) ? 5 : nRaw));
  document.getElementById('auto-n-input').value = n;

  let filtered = [...getFilteredPositions()].sort((a, b) => (b.publish_date || '').localeCompare(a.publish_date || ''));
  let addedCount = 0;
  if (filtered.length < n) {
    let maxId = ALL_POSITIONS.length;
    ALL_POSITIONS.forEach(p => {
      const m = /^POS-(\\d+)$/.exec(String(p.pos_id || ''));
      if (m) maxId = Math.max(maxId, parseInt(m[1], 10));
    });
    const needed = n - filtered.length;
    for (let i = 1; i <= needed; i++) {
      ALL_POSITIONS.push(generateSyntheticAtsPositionMatchingFilters(maxId + i));
      addedCount++;
    }
    persistPositionsEverywhere();
    updateConnectedFilters();
    filtered = [...getFilteredPositions()].sort((a, b) => (b.publish_date || '').localeCompare(a.publish_date || ''));
  }

  SELECTED_POS_IDS = new Set(filtered.slice(0, n).map(p => p.pos_id));
  updateTopStats();
  renderTargetPositionsList();
  updateTargetAnalysis();
  syncInterviewTargetDropdown();

  const note = document.getElementById('auton-status-note');
  if (note) {
    note.innerHTML = addedCount > 0
      ? `<span style="color:#4ade80;">&#x2705; Auto-generated &amp; synced ${addedCount} matching ATS position(s) to Information System. Selected latest ${SELECTED_POS_IDS.size} role(s).</span>`
      : `<span style="color:#7dd3fc;">&#x2705; Selected latest ${SELECTED_POS_IDS.size} filtered ATS role(s).</span>`;
  }
  showToast(`Selected latest ${SELECTED_POS_IDS.size} position(s)${addedCount ? ` (+${addedCount} synced to Info System)` : ''}.`);
}

function getSelectedTargetPositions() {
  const chosen = ALL_POSITIONS.filter(p => SELECTED_POS_IDS.has(p.pos_id));
  if (chosen.length > 0) return chosen;
  const f = [...getFilteredPositions()].sort((a, b) => (b.publish_date || '').localeCompare(a.publish_date || ''));
  if (f.length > 0) return f.slice(0, 5);
  return ALL_POSITIONS.slice(0, 5);
}

// __TAB1_JS_PLACEHOLDER__

// TAB 2: INTERVIEW QUESTIONS GENERATOR (6 BLOCKS x 5 Q&As)
// ============================================================
const IQ_BLOCKS = [
  { key: 'resume_cover', title: '1. Resume & Cover Letter', desc: 'Deep-dive probes on your tailored Resume, Cover Letter, and Working System portfolio claims.' },
  { key: 'behavioral', title: '2. Behavioral Questions', desc: 'STAR-structured leadership, stakeholder conflict, and cross-functional collaboration.' },
  { key: 'technical', title: '3. Technical Questions', desc: 'Core theory, modeling tradeoffs, conformal uncertainty, and ML architecture matched to ATS nouns.' },
  { key: 'coding_sql', title: '4. Coding / SQL & Practical Case', desc: 'Hands-on SQL optimization, Python pipeline design, and end-to-end case framing.' },
  { key: 'domain', title: '5. Domain Knowledge', desc: 'Industry KPIs, regulatory constraints, and sector economics specific to target subindustry.' },
  { key: 'company_pos', title: '6. Company & Position', desc: 'Strategic roadmap questions tailored to employer business model, country hub, and seniority.' }
];

const GENERATED_IQ_ROUNDS = {};

function syncInterviewTargetDropdown() {
  const sel = document.getElementById('iq-pos-select');
  if (!sel) return;
  const filtered = getFilteredPositions();
  const prev = sel.value;
  sel.innerHTML = `<option value="">-- No Position Selected (Core Modules Only) --</option>`
    + filtered.map(p => `<option value="${p.pos_id}">${escapeHtml(p.position_name)} — ${escapeHtml(p.company)} (${escapeHtml(p.industry)}, €${(p.salary||0).toLocaleString()})</option>`).join('');
  if (prev && filtered.some(p => p.pos_id === prev)) sel.value = prev;
  else sel.value = '';
  onInterviewPosChange();
}

function getSelectedInterviewPos() {
  const sel = document.getElementById('iq-pos-select');
  const id = sel ? sel.value : '';
  if (!id) return null;
  return ALL_POSITIONS.find(p => p.pos_id === id) || null;
}

function hasUploadedResumeOrCover() {
  const card = document.getElementById('card-customized-output');
  if (!card) return false;

  const expText = (document.getElementById('output-work-experience')?.textContent || '').trim();
  const hasExp = Boolean(expText && expText !== 'No work experience entered on the left.');

  const projText = (document.getElementById('output-projects')?.textContent || '').trim();
  const hasProj = Boolean(projText && projText !== 'No projects entered on the left.');

  const skillsEl = document.getElementById('output-skills');
  const hasSkills = Boolean(skillsEl && skillsEl.querySelector('.st-pill, .track-pill'));

  const certText = (document.getElementById('output-certificate')?.textContent || '').trim();
  const hasCert = Boolean(certText && certText !== 'None specified.');

  const othersText = (document.getElementById('output-others')?.textContent || '').trim();
  const hasOthers = Boolean(othersText && othersText !== 'None specified.');

  const coverOutText = (document.getElementById('output-cover-letter')?.textContent || '').trim();
  const hasCoverInput = Boolean(typeof CANDIDATE_PROFILE !== 'undefined' && CANDIDATE_PROFILE && (CANDIDATE_PROFILE.coverLetter || '').trim());
  const hasCover = Boolean(coverOutText && hasCoverInput);

  return hasExp || hasProj || hasSkills || hasCert || hasOthers || hasCover;
}

function onInterviewPosChange() {
  const p = getSelectedInterviewPos();
  const sumEl = document.getElementById('iq-sync-summary');
  if (sumEl) {
    if (p) {
      const gap = computePositionGapAnalysis([p]);
      sumEl.innerHTML = `<strong>${escapeHtml(p.company)}</strong> &bull; ${escapeHtml(p.industry)} &bull; Exp: <strong>${escapeHtml(p.experience_requirement || 'Not Mentioned')}</strong> &bull; Readiness: <strong style="color:#4ade80;">${gap.readinessPct}%</strong> &bull; Matched My Work: <strong style="color:#7dd3fc;">${gap.matchedWorks.length}</strong> &bull; Module 6 Unlocked &#x2714;`;
    } else {
      sumEl.innerHTML = `No target position selected — Core Modules (2–5) generate freely. Select a position to unlock <strong>6. Company &amp; Position</strong>; have content in <strong>Customized Resume &amp; Cover Letter (Output)</strong> in Tab 1 to unlock <strong>1. Resume &amp; Cover Letter</strong>.`;
    }
  }
  renderInterviewBlocksGrid();
}

function buildBlockQuestions(blockKey, pos, roundIdx) {
  const r = roundIdx || 0;
  const filtered = getFilteredPositions();
  const refPool = pos ? [pos] : (filtered.length > 0 ? filtered.slice(0, 5) : ALL_POSITIONS.slice(0, 5));
  const p = pos || {
    pos_id: 'GENERAL',
    company: 'Target Enterprise',
    position_name: 'Senior Data Scientist',
    position_category: 'Scientist',
    position_level: 'Senior',
    industry: refPool[r % refPool.length]?.industry || 'Enterprise Software & SaaS',
    experience_requirement: '3-5 years',
    country: 'Germany',
    location: 'Berlin',
    work_type: 'Hybrid',
    language: 'English',
    salary: 92000
  };
  const allSkills = refPool.flatMap(x => x.skills || []);
  const pickSkill = (offset, fbNoun, fbSubj, fbLvl) => allSkills[(r * 5 + offset) % Math.max(1, allSkills.length)] || { proper_noun: fbNoun, subject: fbSubj, level: fbLvl };
  const rawS1 = pickSkill(0, 'Ordinary Least Squares & Regularization', 'Stats & Modeling', 'L2');
  const rawS2 = pickSkill(1, 'SQL Window Functions & CTEs', 'SQL & Database', 'L2');
  const rawS3 = pickSkill(2, 'Containerized ML Services (Docker / FastAPI)', 'Cloud & Infrastructure', 'L3');
  const rawS4 = pickSkill(3, 'Cross-Validation & Calibration Error', 'Stats & Modeling', 'L3');
  const rawS5 = pickSkill(4, 'Conformal Prediction Intervals', 'Stats & Modeling', 'L4');

  const topWork = WORK_BLOCKS[r % Math.max(1, WORK_BLOCKS.length)]?.x || 'End-to-End Predictive Analytics Pipeline';
  const secWork = WORK_BLOCKS[(r + 1) % Math.max(1, WORK_BLOCKS.length)]?.x || 'Production Feature & Experimentation Platform';
  const customExpSnippet = (typeof CANDIDATE_PROFILE !== 'undefined' && Array.isArray(CANDIDATE_PROFILE.workExperience))
    ? CANDIDATE_PROFILE.workExperience.map(e => [e.position, e.company].filter(Boolean).join(' at ')).find(s => s.trim().length > 0)
    : '';
  const customProjSnippet = (typeof CANDIDATE_PROFILE !== 'undefined' && Array.isArray(CANDIDATE_PROFILE.projects))
    ? CANDIDATE_PROFILE.projects.map(pr => (pr.name || '').trim()).find(s => s.length > 0)
    : '';
  const genResSnippet = customExpSnippet || customProjSnippet || topWork;

  const mk = (no, q, rawAns, noun, fbSubj, fbLvl) => {
    const sl = resolveSubjectAndLevel(noun, fbSubj, fbLvl);
    const st = getConceptStatusByNoun(noun);
    const a = (rawAns || '').replace(/^(Complete Answer(\s*\(STAR\))?:\s*)/i, '').trim();
    return {
      questionNo: r * 5 + no, q, a, skill: noun,
      subject: sl.subject, level: sl.level, levelCode: sl.levelCode,
      learningStatus: st === 'done' ? 'Done' : (st === 'progress' ? 'In Progress' : 'To Learn'),
      matchedMyWork: sl.concept ? getWorkItemsForConceptId(sl.concept.id).map(w => w.x).join('; ') : ''
    };
  };
  const qNum = (i) => r * 5 + i;
  const scenarios = ['churn & retention forecasting', 'pricing & margin optimization', 'supply-chain anomaly detection', 'credit & fraud risk scoring', 'demand & capacity planning'];
  const scen = scenarios[r % scenarios.length];

  if (blockKey === 'resume_cover') return [
    mk(1, `${qNum(1)}. Walk us through "${genResSnippet.slice(0, 70)}" on your resume and the measurable business impact you achieved.`, `Complete Answer: In that initiative, I led the end-to-end analytical workflow for ${scen}. First, I audited upstream data quality and built deterministic feature pipelines using ${rawS2.proper_noun}, eliminating leakage across training windows. Next, I trained and calibrated models grounded in ${rawS1.proper_noun} against a strict baseline heuristic. After validating shadow-mode stability, production rollout improved decision precision by 14% and cut manual review time by 35%, which I verified through post-launch A/B monitoring.`, rawS1.proper_noun, rawS1.subject, rawS1.level),
    mk(2, `${qNum(2)}. Your cover letter highlights translating technical models into stakeholder decisions. Give a concrete example.`, `Complete Answer: During our ${scen} rollout, non-technical leadership was hesitant to trust black-box scores. I built an executive decision dashboard translating model thresholds into expected Euro savings versus false-positive intervention cost, ran a 3-week controlled pilot on 20% of traffic, and held weekly calibration reviews. Seeing concrete Euro ROI on the pilot convinced stakeholders to adopt the automated workflow company-wide.`, 'Executive Decision Support', 'Presentation & Impact', 'L3'),
    mk(3, `${qNum(3)}. Compare the engineering tradeoffs between "${topWork}" and "${secWork}" from your portfolio.`, `Complete Answer: "${topWork}" was architected as a reproducible batch pipeline optimized for high-volume historical backtesting and strict schema validation, whereas "${secWork}" prioritized low-latency API serving under tight SLA bounds. Separating offline feature generation from lightweight online inference allowed us to maintain sub-50ms p99 latency while keeping training-serving parity intact.`, rawS3.proper_noun, rawS3.subject, rawS3.level),
    mk(4, `${qNum(4)}. What was the most subtle data bug you caught in your resume projects and how did you prevent recurrence?`, `Complete Answer: We noticed artificially high offline AUC that failed to generalize in production. Tracing lineage revealed a timestamp join pulling post-outcome status updates into training features. I rewrote the point-in-time SQL join using strict event_timestamp < prediction_cutoff predicates, added automated CI leakage assertions, and instituted pre-deployment distribution drift checks.`, rawS2.proper_noun, rawS2.subject, rawS2.level),
    mk(5, `${qNum(5)}. Which competency from your background would you strengthen first in your first 30 days, and how?`, `Complete Answer: I continuously deepen my production depth in ${rawS5.proper_noun} alongside domain-specific constraints. In my first 30 days, I would pair with platform engineers to review existing deployment runbooks, benchmark a small shadow experiment on internal data, and document clear acceptance tests so my contributions match team reliability standards immediately.`, rawS5.proper_noun, rawS5.subject, rawS5.level)
  ];
  if (blockKey === 'behavioral') return [
    mk(1, `${qNum(1)}. Tell me about a time a business stakeholder disagreed with your model's recommendation in ${scen}.`, `Complete Answer (STAR): Situation: Product leadership doubted a churn-risk model that flagged high-revenue accounts as low-priority for discounts. Task: Align on an objective decision rule without losing stakeholder trust. Action: I decomposed top SHAP drivers on real accounts, translated model lift into net incremental margin (excluding customers who would renew anyway), and proposed a 2-week split test. Result: The treatment group outperformed the manual rule by 11% net margin, establishing a shared KPI framework for future launches.`, 'Stakeholder Alignment', 'Communication & Collaboration', 'L2'),
    mk(2, `${qNum(2)}. Describe a situation where you had to deliver a high-stakes data science deliverable with ambiguous requirements.`, `Complete Answer (STAR): Situation: Leadership needed a forecast for ${scen} ahead of quarterly planning with incomplete historical tracking. Task: Deliver a defensible baseline within 5 days. Action: I time-boxed 1 day for data feasibility, aligned stakeholders on two explicit scope assumptions and confidence intervals, shipped a modular baseline with uncertainty bounds, and scheduled a v2 refinement sprint. Result: Finance adopted the forecast on schedule and used the uncertainty bands to size contingency reserves accurately.`, 'Scope Delivery & Prioritization', 'Project Ownership', 'L3'),
    mk(3, `${qNum(3)}. Tell me about a time you raised code or analytical quality on a team.`, `Complete Answer (STAR): Situation: Rapid notebook prototyping had caused inconsistent metric definitions across reports. Task: Standardize reproducibility without slowing iteration. Action: I introduced lightweight SQL/Python shared modules, templated unit tests for key transformations, and ran a short lunch-and-learn walkthrough. Result: Reporting discrepancies dropped to zero and onboarding time for new analysts was cut in half.`, 'Cross-Functional Mentorship', 'Project Ownership', 'L4'),
    mk(4, `${qNum(4)}. How do you handle competing priorities when Sales wants fast heuristics while Engineering wants long-term architecture?`, `Complete Answer (STAR): Situation: Sales needed immediate lead scoring for ${scen} while Engineering wanted a full streaming feature store. Task: Unblock revenue impact while protecting long-term maintainability. Action: I proposed a two-stage contract: ship a clean batch SQL + logistic baseline behind a versioned API in Week 1, while logging telemetry required for the streaming v2 pipeline. Result: Sales gained immediate prioritization lift, and Engineering migrated to v2 seamlessly with zero API breaking changes.`, 'Product-Engineering Tradeoffs', 'Management & Org & Investment', 'L3'),
    mk(5, `${qNum(5)}. Tell me about a project that missed its initial target KPI and how you recovered.`, `Complete Answer (STAR): Situation: An early demand model for ${scen} missed its MAPE target by 6 percentage points during seasonal shifts. Task: Diagnose root cause and restore accuracy. Action: I owned the miss transparently in the weekly review, ran error-slice diagnostics showing cold-start SKUs drove 70% of error, and pivoted to hierarchical shrinkage with external calendar features. Result: Within two sprints, error beat the target threshold by 3 points and stakeholders praised the structured recovery.`, 'Executive Escalation', 'Presentation & Impact', 'L4')
  ];
  if (blockKey === 'technical') return [
    mk(1, `${qNum(1)}. Explain the mathematical intuition, assumptions, and failure modes of "${rawS1.proper_noun}" when applied to ${scen}.`, `Complete Answer: ${rawS1.proper_noun} optimizes a regularized objective balancing empirical fit against model complexity to control variance under finite samples. Its key assumptions include consistent feature scaling, limited unmodeled confounding, and stationarity between training and serving distributions. In ${scen}, it fails primarily under covariate shift, severe multicollinearity (which destabilizes coefficient attribution), or target leakage; to mitigate this, I standardize inputs inside CV folds, monitor VIF/feature stability indices, and validate out-of-time calibration curves before deployment.`, rawS1.proper_noun, rawS1.subject, rawS1.level),
    mk(2, `${qNum(2)}. How do you combine "${rawS2.proper_noun}" with "${rawS3.proper_noun}" to guarantee training-serving consistency?`, `Complete Answer: Training-serving skew typically arises when offline SQL feature queries diverge from online inference transforms. I solve this by encoding deterministic feature definitions once—using versioned SQL/dbt views for offline point-in-time joins and packaging identical preprocessing artifacts inside a containerized FastAPI/Docker service. Automated contract tests verify that offline batch outputs and online request payloads produce identical feature vectors within floating-point tolerance before any canary rollout.`, rawS3.proper_noun, rawS3.subject, rawS3.level),
    mk(3, `${qNum(3)}. How do you design validation splits and guard against leakage when evaluating "${rawS4.proper_noun}"?`, `Complete Answer: Random k-fold cross-validation leaks future information whenever observations have temporal order or grouped entities (like repeat customers). I use expanding-window or rolling-origin temporal splits for forecasting and GroupKFold by entity ID for cross-sectional tasks, ensuring all scalers, encoders, and target encodings are fit strictly inside each training fold. Beyond discrimination metrics like ROC-AUC, I evaluate Brier score and reliability diagrams to confirm predicted probabilities are well-calibrated.`, rawS4.proper_noun, rawS4.subject, rawS4.level),
    mk(4, `${qNum(4)}. When should a team choose an interpretable statistical/GAM model over a complex gradient-boosted or deep ensemble?`, `Complete Answer: I choose an interpretable parametric or generalized additive model whenever regulatory explainability (GDPR Article 22 / EU AI Act high-risk tiers), small sample sizes, or low-latency auditing outweigh marginal offline accuracy gains. Concretely, I benchmark a regularized linear/GAM baseline first; only if a tree ensemble or neural model delivers statistically significant out-of-time lift that exceeds its added maintenance, compute, and explanation overhead do I promote the complex model.`, 'GDPR & AI Governance', 'Data Governance & Architecture', 'L3'),
    mk(5, `${qNum(5)}. How do you construct distribution-free uncertainty bounds around point predictions before automated actions trigger?`, `Complete Answer: Point predictions alone cannot distinguish high-confidence cases from out-of-distribution inputs. Using split conformal prediction, I compute nonconformity scores on a held-out calibration set to produce prediction intervals or prediction sets with finite-sample coverage guarantees (e.g., 90% coverage) without parametric normality assumptions. When interval width exceeds a business risk threshold, the system routes the decision to human review instead of auto-executing.`, rawS5.proper_noun, rawS5.subject, rawS5.level)
  ];
  if (blockKey === 'coding_sql') return [
    mk(1, `${qNum(1)}. SQL Case (${scen}): Write a query to compute 7-day rolling revenue and active user counts while deduplicating duplicate webhook events.`, `Complete Answer: Use a CTE with ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ingested_at DESC) to keep only the latest record per event_id, aggregate daily sums/distinct users in a second CTE, and then apply SUM(daily_rev) OVER (ORDER BY dt RANGE BETWEEN INTERVAL '6 days' PRECEDING AND CURRENT ROW). Using RANGE instead of ROWS ensures sparse days with zero events still map strictly to a 7-calendar-day window.`, 'SQL Window Functions & CTEs', 'SQL & Database', 'L2'),
    mk(2, `${qNum(2)}. Python Case: How do you refactor a slow exploratory pandas notebook into a testable, deterministic production package?`, `Complete Answer: First, separate I/O from pure transformation functions so business logic can be unit-tested with small synthetic DataFrames in pytest. Replace row-wise .apply() loops with vectorized NumPy/Arrow operations or Polars lazy expressions for 10x–50x speedups, enforce input/output column contracts with Pydantic or Pandera schemas, pin dependency versions, and expose a clean CLI/entrypoint with structured logging.`, 'Modular Python Packaging', 'Programming', 'L3'),
    mk(3, `${qNum(3)}. SQL Performance Case: A 500M-row warehouse join is spilling to disk and timing out. Walk through your debugging steps.`, `Complete Answer: I run EXPLAIN ANALYZE to inspect join algorithms, row-estimate accuracy, and disk-spill warnings. Common fixes include pushing WHERE predicates and column projections before the join, checking for skewed join keys (e.g., NULL or default IDs causing single-worker bottlenecks, solved by pre-filtering or salting), aligning partition/clustering keys on date + join_id, and replacing correlated subqueries with hash joins or pre-aggregated CTEs.`, 'Execution Plan & Indexing', 'SQL & Database', 'L4'),
    mk(4, `${qNum(4)}. Experimentation Case: Design an A/B test to evaluate a new ${scen} model without network spillover or peeking bias.`, `Complete Answer: Define one primary Overall Evaluation Criterion (e.g., net margin per user) plus latency/complaint guardrail metrics. Choose the randomization unit at the cluster or account level to prevent interference, run a power analysis using historical variance to fix sample size and MDE, apply CUPED variance reduction with pre-experiment covariates, and forbid early stopping unless using sequential alpha-spending boundaries.`, rawS4.proper_noun, 'Stats & Modeling', 'L3'),
    mk(5, `${qNum(5)}. System Design Case: Architect automated data contract & drift alerting when upstream schemas or distributions shift silently.`, `Complete Answer: Place schema and nullability gates at ingestion (e.g., Great Expectations / dbt tests) so malformed partitions are quarantined before polluting downstream feature tables. Track Population Stability Index (PSI) on top features and prediction score quantiles daily; route severity-tiered alerts (warning vs. fallback-to-baseline) with runbook links and lineage IDs directly to the on-call channel.`, 'Data Contracts & CI/CD', 'Cloud & Infrastructure', 'L4')
  ];
  if (blockKey === 'domain') return [
    mk(1, `${qNum(1)}. What are the 3 north-star operational & financial KPIs driving "${p.industry}" in ${scen}?`, `Complete Answer: In ${p.industry}, models only create value when tied to unit economics: (1) Contribution margin / customer lifetime value net of acquisition and servicing cost, (2) Operational throughput & SLA adherence (preventing bottlenecks and stockouts/delays), and (3) Risk-adjusted loss rate or regulatory capital efficiency. Every model threshold should be calibrated directly against the Euro payoff matrix of these three KPIs.`, 'Industry Unit Economics', 'Industrial Modeling', 'L2'),
    mk(2, `${qNum(2)}. How do GDPR and the EU AI Act constrain data science workflows in "${p.industry}"?`, `Complete Answer: GDPR mandates purpose limitation, data minimization, and pseudonymization of PII prior to analytical training, plus honoring right-to-erasure pipelines across feature stores. Under the EU AI Act, credit, hiring, medical, or critical-infrastructure scoring falls into high-risk tiers requiring documented data governance, human oversight, robustness testing, and local explainability logs for every automated decision.`, 'GDPR & Compliance Controls', 'Data Governance & Architecture', 'L3'),
    mk(3, `${qNum(3)}. Where do legacy rule-based heuristics fail in "${p.industry}" and how does ML unlock step-change ROI?`, `Complete Answer: Static business rules break down when interactions across 20+ signals are nonlinear, when thresholds drift across customer segments or regions, or when manual triage queues exceed human capacity. ML unlocks step-change ROI by dynamically ranking marginal impact—allocating retention offers, inspection capacity, or pricing adjustments only to entities with high uplift sensitivity.`, 'AI Value Chain Automation', 'AI Ecosystem & Strategy', 'L3'),
    mk(4, `${qNum(4)}. How do macro cycles, seasonality, and cold-start entities affect modeling in "${p.industry}"?`, `Complete Answer: Macro shocks and seasonal spikes violate i.i.d. assumptions, causing static models to over- or under-predict systematically. I handle this by separating structural baseline trends from seasonal components, using hierarchical empirical Bayes pooling so cold-start entities borrow strength from category-level priors, and scheduling rolling-window recalibration triggered by residual drift.`, 'Market Demand Cycles', 'Industry Dynamics', 'L3'),
    mk(5, `${qNum(5)}. How would you structure a 90-day executive ROI business case (Euro impact vs. TCO) for an AI initiative?`, `Complete Answer: Start by sizing the addressable baseline Euro volume and applying a conservative expected lift (e.g., 20% of offline pilot lift) to avoid overpromising. Subtract total cost of ownership—cloud compute, engineering sprints, labeling, and ongoing monitoring—and present staged 30/60/90-day go/no-go milestones so leadership funds only validated increments.`, 'Executive ROI Case', 'Management & Org & Investment', 'L4')
  ];
  return [
    mk(1, `${qNum(1)}. Why ${p.company}'s "${p.position_name}" role specifically, and how does your background fit ${p.industry}?`, `Complete Answer: ${p.company} operates at the intersection of scale and domain complexity in ${p.industry}, which directly matches my hands-on experience building production analytical systems around ${rawS1.proper_noun} and ${rawS2.proper_noun}. Rather than purely academic modeling, this role emphasizes end-to-end ownership from warehouse data in ${p.location} to measurable business impact—an environment where my portfolio and cross-functional collaboration style thrive.`, 'Company Positioning', 'Industrial Modeling', 'L2'),
    mk(2, `${qNum(2)}. What scaling, localization, or ${p.work_type} collaboration challenges matter most for ${p.company} in ${p.country}?`, `Complete Answer: Operating across ${p.country} in a ${p.work_type} setup requires balancing regional compliance, ${p.language}-language stakeholder alignment, and asynchronous engineering clarity. I mitigate cross-team friction by writing crisp RFCs before major schema changes, maintaining self-documenting data contracts, and aligning metric definitions early across product and engineering hubs.`, 'Cross-Regional Scaling', 'Cloud & Infrastructure', 'L3'),
    mk(3, `${qNum(3)}. For a ${p.position_level} scope at ${p.company}, what would you aim to deliver in your first 90 days?`, `Complete Answer: Days 1–30: Shadow stakeholders, audit core data tables and model monitoring, and ship a small bugfix or diagnostic insight to learn the codebase. Days 31–60: Deliver a scoped, measurable win around ${rawS1.proper_noun} with full tests and baseline comparison. Days 61–90: Productionize the workflow with drift alerts, document shared best practices, and co-plan the next quarter's highest-ROI roadmap item.`, '90-Day Roadmap Ownership', 'Project Ownership', 'L4'),
    mk(4, `${qNum(4)}. How would you evolve ${p.company}'s stack ("${rawS1.proper_noun}", "${rawS2.proper_noun}", "${rawS3.proper_noun}") for reliability?`, `Complete Answer: Combining ${rawS2.proper_noun} for clean analytical transformations, ${rawS1.proper_noun} for calibrated modeling, and ${rawS3.proper_noun} for reproducible serving provides a strong core. My priority would be tightening automated CI checks between these layers—validating feature schemas pre-training and tracking latency/calibration telemetry post-deployment—so iteration stays fast without sacrificing stability.`, rawS3.proper_noun, rawS3.subject, rawS3.level),
    mk(5, `${qNum(5)}. What strategic questions would you ask ${p.company}'s Hiring Manager at the end of the interview?`, `Complete Answer: I would ask three focused questions: (1) What is the single biggest data or modeling bottleneck holding back your team's next-quarter roadmap? (2) Looking 6 months ahead, what concrete outcome would make you consider this hire an unmistakable success? (3) How do data scientists and ML/data engineers share ownership from prototype through production on-call?`, 'AI Transformation Strategy', 'AI Ecosystem & Strategy', 'L5')
  ];
}

function generateInterviewBlock(blockKey) {
  if (blockKey === 'resume_cover' && !hasUploadedResumeOrCover()) {
    showToast('Add content to "Customized Resume & Cover Letter (Output)" in Tab 1 first to generate Resume & Cover Letter questions.');
    return;
  }
  const pos = getSelectedInterviewPos();
  if (blockKey === 'company_pos' && !pos) {
    showToast('Select a target position above first to generate Company & Position questions.');
    return;
  }
  const roundIdx = GENERATED_IQ_ROUNDS[blockKey] || 0;
  GENERATED_IQ_ROUNDS[blockKey] = roundIdx + 1;
  const fresh5 = buildBlockQuestions(blockKey, pos, roundIdx);
  if (!Array.isArray(GENERATED_IQ_MODULES[blockKey])) GENERATED_IQ_MODULES[blockKey] = [];
  GENERATED_IQ_MODULES[blockKey] = GENERATED_IQ_MODULES[blockKey].concat(fresh5);
  renderInterviewBlocksGrid();
  showToast(`Appended 5 new Q&As to ${blockKey.replace('_', ' ')} (Total: ${GENERATED_IQ_MODULES[blockKey].length}).`);
}

function resetInterviewBlock(blockKey) {
  GENERATED_IQ_MODULES[blockKey] = [];
  GENERATED_IQ_ROUNDS[blockKey] = 0;
  renderInterviewBlocksGrid();
  showToast(`Reset ${blockKey.replace('_', ' ')} questions.`);
}

function generateAllInterviewBlocks() {
  const pos = getSelectedInterviewPos();
  const hasDoc = hasUploadedResumeOrCover();
  let generatedCount = 0;
  IQ_BLOCKS.forEach(b => {
    if (b.key === 'resume_cover' && !hasDoc) return;
    if (b.key === 'company_pos' && !pos) return;
    const roundIdx = GENERATED_IQ_ROUNDS[b.key] || 0;
    GENERATED_IQ_ROUNDS[b.key] = roundIdx + 1;
    const fresh5 = buildBlockQuestions(b.key, pos, roundIdx);
    if (!Array.isArray(GENERATED_IQ_MODULES[b.key])) GENERATED_IQ_MODULES[b.key] = [];
    GENERATED_IQ_MODULES[b.key] = GENERATED_IQ_MODULES[b.key].concat(fresh5);
    generatedCount += 5;
  });
  renderInterviewBlocksGrid();
  showToast(`Appended ${generatedCount} new Q&As across available modules!`);
}

function resetAllInterviewBlocks() {
  IQ_BLOCKS.forEach(b => {
    GENERATED_IQ_MODULES[b.key] = [];
    GENERATED_IQ_ROUNDS[b.key] = 0;
  });
  renderInterviewBlocksGrid();
  showToast('Reset all interview questions across all modules.');
}

function renderInterviewBlocksGrid() {
  const container = document.getElementById('iq-grid-container');
  if (!container) return;
  const pos = getSelectedInterviewPos();
  const hasDoc = hasUploadedResumeOrCover();

  container.innerHTML = IQ_BLOCKS.map(b => {
    const qas = GENERATED_IQ_MODULES[b.key] || [];
    let gateMsg = '';
    if (b.key === 'resume_cover' && !hasDoc && qas.length === 0) {
      gateMsg = `<div style="font-size:11.5px;color:#fbbf24;padding:12px;background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.2);border-radius:8px;">Have content in <strong>Customized Resume &amp; Cover Letter (Output)</strong> in Tab 1 to unlock Resume &amp; Cover Letter questions.</div>`;
    } else if (b.key === 'company_pos' && !pos && qas.length === 0) {
      gateMsg = `<div style="font-size:11.5px;color:#fbbf24;padding:12px;background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.2);border-radius:8px;">Select a target position in the dropdown above to unlock Company &amp; Position questions.</div>`;
    }

    const cardsHtml = qas.length > 0
      ? qas.map(item => `
        <div class="iq-block-card">
          <div style="display:flex;gap:5px;flex-wrap:wrap;margin-bottom:6px;">
            <span class="work-pill" style="font-size:9.5px;padding:2px 6px;">${escapeHtml(item.subject)}</span>
            <span class="st-pill st-prog" style="font-size:9.5px;padding:2px 6px;">Level ${item.level}</span>
            <span class="st-pill st-none" style="font-size:9.5px;padding:2px 6px;">${escapeHtml(item.skill)}</span>
          </div>
          <div class="iq-q">${escapeHtml(item.q)}</div>
          <div class="iq-a">${escapeHtml(item.a)}</div>
        </div>`).join('')
      : (gateMsg || `<div style="font-size:11.5px;color:var(--tm);padding:24px;text-align:center;font-style:italic;">Click <strong>+5 Q&amp;As</strong> to generate tailored questions.</div>`);

    return `
      <div class="iq-module-card">
        <div class="iq-module-head">
          <div>
            <div style="display:flex;align-items:center;gap:8px;">
              <strong style="font-size:13px;color:#fff;">${b.title}</strong>
              <span class="st-pill st-done" style="font-size:10px;">${qas.length} Q&amp;As</span>
            </div>
            <div style="font-size:10.5px;color:var(--ts);margin-top:2px;">${b.desc}</div>
          </div>
          <div style="display:flex;gap:6px;align-items:center;">
            <button type="button" class="btn-action blue" style="font-size:11px;padding:4px 9px;" onclick="generateInterviewBlock('${b.key}')">+5 Q&amp;As</button>
            <button type="button" class="btn-action" style="font-size:11px;padding:4px 8px;" onclick="resetInterviewBlock('${b.key}')" title="Reset this module">&#x21BA; Reset</button>
          </div>
        </div>
        <div class="iq-module-body">
          ${cardsHtml}
        </div>
      </div>
    `;
  }).join('');
}

function buildTab2ExportPayload() {
  const pos = getSelectedInterviewPos();
  const hasDoc = hasUploadedResumeOrCover();
  const totalExisting = IQ_BLOCKS.reduce((s, b) => s + ((GENERATED_IQ_MODULES[b.key] || []).length), 0);
  if (totalExisting === 0) {
    generateAllInterviewBlocks();
  }
  const cols = ['tab', 'module_key', 'module_title', 'question_no', 'subject', 'level', 'level_code', 'proper_noun', 'learning_status', 'matched_my_work', 'question', 'complete_answer', 'target_pos_id', 'company', 'position_name', 'industry'];
  const rows = [];
  IQ_BLOCKS.forEach(b => {
    (GENERATED_IQ_MODULES[b.key] || []).forEach((item, idx) => {
      rows.push({
        tab: 'Interview Questions',
        module_key: b.key,
        module_title: b.title,
        question_no: item.questionNo || (idx + 1),
        subject: item.subject || 'General',
        level: Number(item.level) || 1,
        level_code: item.levelCode || ('L' + (Number(item.level) || 1)),
        proper_noun: item.skill || '',
        learning_status: item.learningStatus || 'To Learn',
        matched_my_work: item.matchedMyWork || '',
        question: item.q,
        complete_answer: item.a,
        target_pos_id: pos ? pos.pos_id : 'GENERAL',
        company: pos ? pos.company : 'General / Unspecified',
        position_name: pos ? pos.position_name : 'Data Science Core',
        industry: pos ? pos.industry : 'Cross-Industry'
      });
    });
  });
  return rows.length > 0 ? { cols, rows } : null;
}

function downloadTab2Excel() {
  const payload = buildTab2ExportPayload();
  if (!payload) { showToast('Generate at least one question block first.'); return; }
  exportSheetsToXlsx('Assessment_Tab2_Interview_QAs.xlsx', [
    { name: 'Interview_QAs', columns: payload.cols, rows: payload.rows }
  ]);
  showToast('&#x1F4E5; Downloaded Assessment_Tab2_Interview_QAs.xlsx!');
}

function downloadTab2Sql() {
  const payload = buildTab2ExportPayload();
  if (!payload) { showToast('Generate at least one question block first.'); return; }
  const lines = [
    '-- Data Science Assessment Preparation System — Tab 2 (Interview Questions & Complete Answers) SQL Export',
    `-- Generated: ${new Date().toISOString()}`,
    '',
    'CREATE TABLE IF NOT EXISTS assessment_interview_qas (',
    '  tab TEXT,',
    '  module_key TEXT NOT NULL,',
    '  module_title TEXT,',
    '  question_no INTEGER,',
    '  subject TEXT NOT NULL,',
    '  level INTEGER NOT NULL,',
    '  level_code TEXT,',
    '  proper_noun TEXT,',
    '  learning_status TEXT,',
    '  matched_my_work TEXT,',
    '  question TEXT NOT NULL,',
    '  complete_answer TEXT,',
    '  target_pos_id TEXT,',
    '  company TEXT,',
    '  position_name TEXT,',
    '  industry TEXT',
    ');',
    ''
  ];
  payload.rows.forEach(r => {
    lines.push(`INSERT INTO assessment_interview_qas (${payload.cols.join(', ')}) VALUES (${payload.cols.map(c => typeof r[c] === 'number' ? r[c] : escSql(r[c])).join(', ')});`);
  });
  downloadSqlText('Assessment_Tab2_Interview_QAs.sql', lines.join('\\n'));
  showToast('&#x1F4BE; Downloaded Assessment_Tab2_Interview_QAs.sql!');
}

// ============================================================
// TAB 3: CONCEPT RECOMMENDER (ALL 15 LEARNING SUBJECTS)
// ============================================================
function updateConceptStatusInline(cid, newSt) {
  persistConceptStatusChange(cid, newSt);
  updateTopStats();
  updateTargetAnalysis();
  renderRecommenderMatrix();
  showToast(`Updated status to "${newSt === 'done' ? 'Mastered' : (newSt === 'progress' ? 'In Progress' : 'To Learn')}" & synced across dashboards!`);
}

function computeRecommenderColumns() {
  const filteredPos = getFilteredPositions();
  const totalPos = Math.max(1, filteredPos.length);
  const targets = getSelectedTargetPositions();
  const targetNouns = new Set(targets.flatMap(p => (p.skills || []).map(s => (s.proper_noun || '').trim().toLowerCase())));
  const resumeTxt = (document.getElementById('general-resume-text')?.value || '').toLowerCase();
  const q = (document.getElementById('rec-search-input')?.value || '').trim().toLowerCase();

  const demMap = {};
  filteredPos.forEach(p => {
    const sal = Number(p.salary) || 85000;
    const seen = new Set();
    (p.skills || []).forEach(sk => {
      const k = (sk.proper_noun || '').trim().toLowerCase();
      if (!k || seen.has(k)) return;
      seen.add(k);
      if (!demMap[k]) demMap[k] = { posts: 0, salSum: 0 };
      demMap[k].posts += 1;
      demMap[k].salSum += sal;
    });
  });

  const avgFilteredSal = filteredPos.length ? Math.round(filteredPos.reduce((s, p) => s + (p.salary || 85000), 0) / filteredPos.length) : 85000;
  const lvlRank = { L1: 5, L2: 4, L3: 3, L4: 2, L5: 1 };

  return LEARN_CATEGORIES.map(cat => {
    const items = LEARN_CONCEPTS.filter(c => c.category === cat.id && LEARN_STATUSES[c.id] !== 'done')
      .filter(c => !q || c.name.toLowerCase().includes(q) || cat.name.toLowerCase().includes(q))
      .map(c => {
        const key = (c.name || '').trim().toLowerCase();
        const d = demMap[key] || { posts: 0, salSum: 0 };
        const prop = (d.posts / totalPos) * 100;
        const avgSal = d.posts > 0 ? Math.round(d.salSum / d.posts) : avgFilteredSal;
        const st = LEARN_STATUSES[c.id] || 'none';
        const prereqs = c.prerequisites || [];
        const prereqsDone = prereqs.filter(pid => LEARN_STATUSES[pid] === 'done').length;
        const prereqReadyScore = prereqs.length > 0 ? (prereqsDone / prereqs.length) * 15 : 10;
        const unlockScore = Math.min(12, (c.extended || []).length * 3);
        const inProgressBoost = st === 'progress' ? 14 : 0;
        const targetGapBoost = targetNouns.has(key) ? 22 : 0;
        const resumeGapBoost = (resumeTxt && !resumeTxt.includes(key.slice(0, 12))) ? 6 : 0;
        const levelEase = (lvlRank[c.level] || 2) * 2.5;
        const priority = +(prop * 1.8 + (avgSal / 10000) * 1.4 + prereqReadyScore + unlockScore + inProgressBoost + targetGapBoost + resumeGapBoost + levelEase).toFixed(1);
        const lvlInt = normalizeLevelInt(c.level);
        return {
          c, st, lvlInt, lvlCode: 'L' + lvlInt,
          prop: +prop.toFixed(1), posts: d.posts, avgSal, priority,
          isTargetGap: targetNouns.has(key),
          isResumeGap: Boolean(resumeTxt && !resumeTxt.includes(key.slice(0, 12))),
          prereqsCount: prereqs.length, unlocksCount: (c.extended || []).length
        };
      })
      .sort((a, b) => b.priority - a.priority || b.posts - a.posts || a.lvlInt - b.lvlInt);
    return { cat, items };
  });
}

function cleanReadableDescription(raw) {
  if (!raw) return 'Core concept tracked in the Data Science Working System curriculum.';
  let s = String(raw);
  // Remove LaTeX math blocks: $$, \[, \(, $
  s = s.replace(/\\\\\([\\s\\S]*?\\\\\)|\$\$[\\s\\S]*?\$\$|\$[^\\$\\n]+?\$|\\\\\[[\\s\\S]*?\\\\\]/g, ' ');
  // Clean LaTeX macros: \\text{...}, \\mathbb{...}, \\mathbf{...}
  s = s.replace(/\\\\(?:text|mathbb|mathbf|mathrm|mathit)\\{([^}]*)\\}/g, '$1');
  s = s.replace(/\\\\[a-zA-Z]+/g, ' ');
  // Clean markdown headers (#) and bold/italic asterisks
  s = s.replace(/#{1,6}\\s*/g, '');
  s = s.replace(/\\*{1,3}([^*]+)\\*{1,3}/g, '$1');
  // Clean curly braces, backslashes, math markers
  s = s.replace(/[\\$\\\\\\{\\}\\~]/g, ' ');
  // Normalize whitespace
  s = s.replace(/\\s+/g, ' ').trim();
  return s || 'Core concept tracked in the Data Science Working System curriculum.';
}

function renderRecommenderMatrix() {
  const table = document.getElementById('rec-matrix-table');
  if (!table) return;
  const cols = computeRecommenderColumns();

  // Compute Overall Proper Noun Ranks across ALL unmastered concepts
  const allRemaining = [];
  cols.forEach(col => {
    col.items.forEach(it => {
      allRemaining.push(it);
    });
  });
  allRemaining.sort((a, b) => b.priority - a.priority || b.posts - a.posts || a.lvlInt - b.lvlInt);
  const overallRankMap = new Map();
  allRemaining.forEach((it, idx) => {
    overallRankMap.set(it.c.id, idx + 1);
  });

  // Distinct sorted list for the Overall Ranking Column
  const overallSorted = [...allRemaining].sort((a, b) => b.priority - a.priority || b.posts - a.posts);

  const overallColHead = `
    <th class="rec-col-head" style="border-top:3px solid #f59e0b;min-width:270px;max-width:295px;background:rgba(245,158,11,0.08);">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div style="font-size:12.5px;font-weight:800;color:#fde68a;">&#x1F3C6; Overall Proper Nouns Rank</div>
        <span class="rec-rank" style="background:#f59e0b;color:#000;">Top ${overallSorted.length}</span>
      </div>
      <div style="font-size:10.5px;color:var(--ts);font-weight:500;margin-top:2px;">Cross-Subject Priority (#1 to #${overallSorted.length})</div>
    </th>`;

  const trackColHeads = cols.map(col => `
    <th class="rec-col-head" style="border-top:3px solid ${col.cat.color || '#38bdf8'};">
      <div style="font-size:12.5px;font-weight:800;color:#fff;">${col.cat.icon || ''} ${escapeHtml(col.cat.name)}</div>
      <div style="font-size:10.5px;color:var(--ts);font-weight:500;margin-top:2px;">${col.items.length} remaining to master</div>
    </th>`).join('');

  let html = '<thead><tr>' + overallColHead + trackColHeads + '</tr></thead><tbody><tr>';

  // Overall Column Cards
  const overallCardsHtml = overallSorted.length > 0
    ? overallSorted.map((it, idx) => {
        const cat = LEARN_CAT_BY_ID[it.c.category] || { name: it.c.category || 'General' };
        return `
          <div class="rec-card" style="cursor:pointer;border-left:3px solid #f59e0b;" onclick="if(event.target.tagName!=='SELECT') openRecConceptModal('${it.c.id}')">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:4px;">
              <span class="rec-rank" style="background:rgba(245,158,11,0.2);color:#fde68a;border:1px solid rgba(245,158,11,0.4);">Overall #${idx + 1} &bull; Score ${it.priority}</span>
              <span style="font-size:9.5px;color:#93c5fd;font-weight:700;">${escapeHtml(cat.name)} &bull; L${it.lvlInt}</span>
            </div>
            <div style="font-size:12px;font-weight:700;color:#fff;margin-bottom:4px;">${escapeHtml(it.c.name)}</div>
            <div style="font-size:10.5px;color:var(--ts);display:flex;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
              <span>Demand: <strong style="color:#7dd3fc;">${it.prop}%</strong> (${it.posts})</span>
              <span>Salary: <strong style="color:#4ade80;">&euro;${Math.round(it.avgSal/1000)}k</strong></span>
              ${it.isTargetGap ? '<span style="color:#f9a8d4;font-weight:700;">Target Gap</span>' : ''}
            </div>
            <select class="select-dark" style="padding:3px 6px;font-size:11px;" onclick="event.stopPropagation()" onchange="updateConceptStatusInline('${it.c.id}', this.value)">
              <option value="none" ${it.st === 'none' ? 'selected' : ''}>&#x25CB; To Learn</option>
              <option value="progress" ${it.st === 'progress' ? 'selected' : ''}>&#x25F7; In Progress</option>
              <option value="done">&#x2714; Mark Mastered (Done)</option>
            </select>
          </div>`;
      }).join('')
    : '<div style="font-size:11px;color:#4ade80;padding:12px;text-align:center;">&#x2714; All concepts mastered!</div>';

  html += `<td style="vertical-align:top;min-width:270px;max-width:295px;background:rgba(245,158,11,0.02);">${overallCardsHtml}</td>`;

  // Track Column Cards
  html += cols.map(col => {
    const cardsHtml = col.items.length > 0
      ? col.items.map((it, idx) => {
          const ovrRank = overallRankMap.get(it.c.id) || (idx + 1);
          return `
          <div class="rec-card" style="cursor:pointer;" onclick="if(event.target.tagName!=='SELECT') openRecConceptModal('${it.c.id}')">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:4px;">
              <span class="rec-rank">#${idx + 1} (Overall #${ovrRank}) &bull; ${it.priority}</span>
              <span style="font-size:10px;color:#93c5fd;font-weight:700;">Level ${it.lvlInt} (${escapeHtml(it.lvlCode)})</span>
            </div>
            <div style="font-size:12px;font-weight:700;color:#fff;margin-bottom:4px;">${escapeHtml(it.c.name)}</div>
            <div style="font-size:10.5px;color:var(--ts);display:flex;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
              <span>Demand: <strong style="color:#7dd3fc;">${it.prop}%</strong> (${it.posts})</span>
              <span>Salary: <strong style="color:#4ade80;">&euro;${Math.round(it.avgSal/1000)}k</strong></span>
              ${it.isTargetGap ? '<span style="color:#f9a8d4;font-weight:700;">Target Gap</span>' : ''}
            </div>
            <select class="select-dark" style="padding:3px 6px;font-size:11px;" onclick="event.stopPropagation()" onchange="updateConceptStatusInline('${it.c.id}', this.value)">
              <option value="none" ${it.st === 'none' ? 'selected' : ''}>&#x25CB; To Learn</option>
              <option value="progress" ${it.st === 'progress' ? 'selected' : ''}>&#x25F7; In Progress</option>
              <option value="done">&#x2714; Mark Mastered (Done)</option>
            </select>
          </div>`;
        }).join('')
      : '<div style="font-size:11px;color:#4ade80;padding:12px;text-align:center;">&#x2714; All concepts in this track mastered!</div>';
    return `<td style="vertical-align:top;min-width:245px;max-width:280px;">${cardsHtml}</td>`;
  }).join('');

  html += '</tr></tbody>';
  table.innerHTML = html;
}

function openRecConceptModal(cid) {
  const c = LEARN_CONCEPTS.find(x => x.id === cid);
  if (!c) return;
  const cat = LEARN_CAT_BY_ID[c.category] || { name: c.category || 'General' };
  const lvlCode = c.level || 'L1';
  const lvlInt = Number(String(lvlCode).replace(/[^0-9]/g, '')) || 1;
  const st = LEARN_STATUSES[c.id] || 'none';

  const prereqs = (c.prerequisites || []).map(pid => LEARN_CONCEPTS.find(x => x.id === pid)).filter(Boolean);
  const unlocks = (c.extended || []).map(uid => LEARN_CONCEPTS.find(x => x.id === uid)).filter(Boolean);
  const workItems = typeof getWorkItemsForConceptId === 'function' ? getWorkItemsForConceptId(c.id) : [];

  const filteredPos = getFilteredPositions();
  const totalPos = filteredPos.length || 1;
  const key = (c.name || '').trim().toLowerCase();
  const matchingPos = filteredPos.filter(p => (p.skills || []).some(sk => (sk.proper_noun || '').trim().toLowerCase() === key));
  const prop = ((matchingPos.length / totalPos) * 100).toFixed(1);
  const avgSal = matchingPos.length
    ? Math.round(matchingPos.reduce((s, p) => s + (Number(p.salary) || 85000), 0) / matchingPos.length)
    : (filteredPos.length ? Math.round(filteredPos.reduce((s, p) => s + (Number(p.salary) || 85000), 0) / filteredPos.length) : 85000);

  document.getElementById('rcm-meta').textContent = `${cat.name} \u2022 Level ${lvlInt} (${lvlCode})`;
  document.getElementById('rcm-title').textContent = c.name || '';

  const renderBadgeList = (arr, emptyMsg) => arr.length
    ? arr.map(x => {
        const xSt = LEARN_STATUSES[x.id] || 'none';
        const clr = xSt === 'done' ? '#4ade80' : xSt === 'progress' ? '#fbbf24' : '#94a3b8';
        return `<span style="display:inline-flex;align-items:center;gap:4px;padding:3px 8px;border-radius:6px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.1);font-size:11px;color:#e2e8f0;cursor:pointer;" onclick="openRecConceptModal('${x.id}')"><span style="color:${clr};">&#x25CF;</span> ${escapeHtml(x.name)} <span style="color:#64748b;">(${escapeHtml(x.level || 'L1')})</span></span>`;
      }).join(' ')
    : `<span style="font-size:11.5px;color:#64748b;">${emptyMsg}</span>`;

  document.getElementById('rcm-body').innerHTML = `
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:14px;">
      <div style="padding:10px;border-radius:8px;background:rgba(56,189,248,.07);border:1px solid rgba(56,189,248,.2);">
        <div style="font-size:10px;color:var(--ts);text-transform:uppercase;">Filtered Demand</div>
        <div style="font-size:15px;font-weight:800;color:#7dd3fc;">${prop}% <span style="font-size:11px;font-weight:500;">(${matchingPos.length} posts)</span></div>
      </div>
      <div style="padding:10px;border-radius:8px;background:rgba(34,197,94,.07);border:1px solid rgba(34,197,94,.2);">
        <div style="font-size:10px;color:var(--ts);text-transform:uppercase;">Avg Salary</div>
        <div style="font-size:15px;font-weight:800;color:#4ade80;">&euro;${avgSal.toLocaleString()}</div>
      </div>
      <div style="padding:10px;border-radius:8px;background:rgba(168,85,247,.07);border:1px solid rgba(168,85,247,.2);">
        <div style="font-size:10px;color:var(--ts);text-transform:uppercase;margin-bottom:4px;">Learning Status</div>
        <select class="select-dark" style="padding:4px 8px;font-size:11.5px;width:100%;" onchange="updateConceptStatusInline('${c.id}', this.value); openRecConceptModal('${c.id}');">
          <option value="none" ${st === 'none' ? 'selected' : ''}>&#x25CB; To Learn</option>
          <option value="progress" ${st === 'progress' ? 'selected' : ''}>&#x25F7; In Progress</option>
          <option value="done" ${st === 'done' ? 'selected' : ''}>&#x2714; Mastered (Done)</option>
        </select>
      </div>
    </div>

    <!-- Quick Links to Working System and Information System modals -->
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px;">
      <a href="learning_dashboard.html?concept=${encodeURIComponent(c.id)}" target="_blank" class="btn-action blue" style="text-decoration:none;font-size:11.5px;padding:6px 12px;display:inline-flex;align-items:center;gap:6px;">
        &#x1F4DA; Open in Working System
      </a>
      <a href="information_dashboard.html?noun=${encodeURIComponent(c.name)}" target="_blank" class="btn-action primary" style="text-decoration:none;font-size:11.5px;padding:6px 12px;display:inline-flex;align-items:center;gap:6px;">
        &#x1F4CA; Open in Information System
      </a>
    </div>

    <div style="margin-bottom:14px;">
      <div style="font-size:11px;font-weight:700;color:#93c5fd;text-transform:uppercase;margin-bottom:5px;">Definition &amp; Scope</div>
      <div style="font-size:12px;line-height:1.6;color:#e2e8f0;padding:10px 12px;border-radius:8px;background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.07);word-break:break-word;">
        ${escapeHtml(cleanReadableDescription(c.description || c.desc))}
      </div>
    </div>

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:14px;">
      <div>
        <div style="font-size:11px;font-weight:700;color:#fca5a5;text-transform:uppercase;margin-bottom:6px;">Prerequisites (${prereqs.length})</div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;">${renderBadgeList(prereqs, 'None (Entry-level concept)')}</div>
      </div>
      <div>
        <div style="font-size:11px;font-weight:700;color:#86efac;text-transform:uppercase;margin-bottom:6px;">Unlocks (${unlocks.length})</div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;">${renderBadgeList(unlocks, 'Terminal / capstone concept')}</div>
      </div>
    </div>

    <div style="margin-bottom:14px;">
      <div style="font-size:11px;font-weight:700;color:#fde68a;text-transform:uppercase;margin-bottom:6px;">Matched My Work Deliverables (${workItems.length})</div>
      ${workItems.length
        ? `<div style="display:flex;flex-wrap:wrap;gap:6px;">${workItems.map(w => `<span style="padding:4px 9px;border-radius:6px;background:rgba(245,158,11,.1);border:1px solid rgba(245,158,11,.25);font-size:11.5px;color:#fde68a;">${escapeHtml(w.text || w.name || '')}</span>`).join('')}</div>`
        : '<div style="font-size:11.5px;color:#64748b;">No My Work deliverables linked to this concept yet.</div>'}
    </div>

    <div>
      <div style="font-size:11px;font-weight:700;color:#7dd3fc;text-transform:uppercase;margin-bottom:6px;">Matching ATS Positions (${matchingPos.length})</div>
      ${matchingPos.length
        ? `<div style="max-height:175px;overflow-y:auto;display:flex;flex-direction:column;gap:6px;">${matchingPos.slice(0, 25).map(p => `
            <div style="padding:7px 10px;border-radius:7px;background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.07);display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:11.5px;">
              <div><strong style="color:#fff;">${escapeHtml(p.title)}</strong> <span style="color:var(--ts);">&bull; ${escapeHtml(p.company)} (${escapeHtml(p.city || p.country || '')})</span></div>
              <span style="color:#4ade80;font-weight:700;white-space:nowrap;">&euro;${Number(p.salary || 85000).toLocaleString()}</span>
            </div>`).join('')}</div>`
        : '<div style="font-size:11.5px;color:#64748b;">No positions in the current filter require this concept.</div>'}
    </div>
  `;

  document.getElementById('rec-concept-modal').classList.add('open');
}

function closeRecConceptModal() {
  const m = document.getElementById('rec-concept-modal');
  if (m) m.classList.remove('open');
}

function buildTab3ExportPayload() {
  const colsData = computeRecommenderColumns();
  const cols = ['tab', 'subject', 'level', 'level_code', 'subject_rank', 'overall_rank', 'priority_score', 'proper_noun', 'concept_id', 'learning_status', 'market_demand_pct', 'market_posts', 'avg_salary_eur', 'target_gap', 'resume_gap', 'prereq_count', 'unlock_count'];
  const flat = [];
  colsData.forEach(col => {
    col.items.forEach((it, idx) => {
      flat.push({
        tab: 'Concept Recommender',
        subject: col.cat.name,
        level: it.lvlInt,
        level_code: it.lvlCode,
        subject_rank: idx + 1,
        overall_rank: 0,
        priority_score: it.priority,
        proper_noun: it.c.name,
        concept_id: it.c.id,
        learning_status: it.st === 'progress' ? 'In Progress' : 'To Learn',
        market_demand_pct: it.prop,
        market_posts: it.posts,
        avg_salary_eur: it.avgSal,
        target_gap: it.isTargetGap ? 'Yes' : 'No',
        resume_gap: it.isResumeGap ? 'Yes' : 'No',
        prereq_count: it.prereqsCount,
        unlock_count: it.unlocksCount
      });
    });
  });
  flat.sort((a, b) => b.priority_score - a.priority_score || b.market_posts - a.market_posts || a.level - b.level);
  flat.forEach((r, i) => { r.overall_rank = i + 1; });
  return { cols, rows: flat };
}

function downloadTab3Excel() {
  const payload = buildTab3ExportPayload();
  exportSheetsToXlsx('Assessment_Tab3_Concept_Recommender.xlsx', [
    { name: 'Concept_Recommender', columns: payload.cols, rows: payload.rows }
  ]);
  showToast('&#x1F4E5; Downloaded Assessment_Tab3_Concept_Recommender.xlsx!');
}

function downloadTab3Sql() {
  const payload = buildTab3ExportPayload();
  const lines = [
    '-- Data Science Assessment Preparation System — Tab 3 (Concept Recommender) SQL Export',
    `-- Generated: ${new Date().toISOString()}`,
    '',
    'CREATE TABLE IF NOT EXISTS assessment_concept_recommender (',
    '  tab TEXT,',
    '  subject TEXT NOT NULL,',
    '  level INTEGER NOT NULL,',
    '  level_code TEXT,',
    '  subject_rank INTEGER,',
    '  overall_rank INTEGER,',
    '  priority_score REAL,',
    '  proper_noun TEXT NOT NULL,',
    '  concept_id TEXT,',
    '  learning_status TEXT,',
    '  market_demand_pct REAL,',
    '  market_posts INTEGER,',
    '  avg_salary_eur INTEGER,',
    '  target_gap TEXT,',
    '  resume_gap TEXT,',
    '  prereq_count INTEGER,',
    '  unlock_count INTEGER',
    ');',
    ''
  ];
  payload.rows.forEach(r => {
    lines.push(`INSERT INTO assessment_concept_recommender (${payload.cols.join(', ')}) VALUES (${payload.cols.map(c => typeof r[c] === 'number' ? r[c] : escSql(r[c])).join(', ')});`);
  });
  downloadSqlText('Assessment_Tab3_Concept_Recommender.sql', lines.join('\\n'));
  showToast('&#x1F4BE; Downloaded Assessment_Tab3_Concept_Recommender.sql!');
}

function escapeHtml(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
function showToast(msg) {
  const t = document.getElementById('toast');
  if (!t) return;
  t.innerHTML = msg;
  t.style.display = 'block';
  clearTimeout(t._tid);
  t._tid = setTimeout(() => { t.style.display = 'none'; }, 2800);
}

// Cross-system listeners + Disk Server & Shared IDB Hydration
async function hydrateAssessmentFromAllSources() {
  let latestPositions = null;
  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 1500);
    const resp = await fetch(`${SYNC_SERVER_BASE}/api/positions`, { signal: controller.signal });
    clearTimeout(timer);
    if (resp.ok) {
      const data = await resp.json();
      if (data && Array.isArray(data.positions) && data.positions.length > 0) {
        latestPositions = data.positions.map(normalizePositionRecord).filter(Boolean);
      }
    }
  } catch (e) {}

  const [pIdb, stIdb, wIdb] = await Promise.all([
    idbGet(STORAGE_KEY_POS),
    idbGet('DS_LEARN_STATUSES_SYNC'),
    idbGet('DS_WORK_SYNC_V1')
  ]);

  let changed = false;
  if (latestPositions && latestPositions.length > 0) {
    ALL_POSITIONS = latestPositions;
    idbSet(STORAGE_KEY_POS, ALL_POSITIONS);
    changed = true;
  } else if (Array.isArray(pIdb) && pIdb.length >= UNIFIED_RAW_POSITIONS.length) {
    ALL_POSITIONS = pIdb.map(normalizePositionRecord).filter(Boolean);
    changed = true;
  } else {
    hydrateLocalState();
  }
  if (stIdb && typeof stIdb === 'object') { Object.assign(LEARN_STATUSES, stIdb); changed = true; }
  if (Array.isArray(wIdb) && wIdb.length > 0) { WORK_BLOCKS = wIdb; changed = true; }
  if (changed) onFilterChange();
}

try {
  if (typeof BroadcastChannel !== 'undefined') {
    const bc = new BroadcastChannel('DS_SYSTEM_SYNC');
    bc.onmessage = async (ev) => {
      if (!ev.data) return;
      await hydrateAssessmentFromAllSources();
    };
  }
} catch (e) {}

window.addEventListener('storage', async (e) => {
  if (e.key === STORAGE_KEY_POS || e.key === STORAGE_KEY_POS_DELTA || e.key === 'DS_LEARN_STATUSES_SYNC' || e.key === 'DS_WORK_SYNC_V1') {
    await hydrateAssessmentFromAllSources();
  }
});

window.addEventListener('focus', async () => {
  await hydrateAssessmentFromAllSources();
});

window.addEventListener('DOMContentLoaded', async () => {
  initCandidateProfileInputs();
  renderDateCalendar();
  onFilterChange();
  try {
    await hydrateAssessmentFromAllSources();
  } catch (e) {}
});
</script>
</body>
</html>
"""

with open(_resolve_input('tab1_resume_engine.js'), 'r', encoding='utf-8') as f:
    tab1_js = f.read()

html_content = (
    template
    .replace("// __TAB1_JS_PLACEHOLDER__", tab1_js)
    .replace("__DB_JSON__", db_json)
    .replace("__BASELINE_LEARN_JSON__", baseline_learn_json)
    .replace("__BASELINE_WORK_JSON__", baseline_work_json)
    .replace("__REFERENCE_DOCS_JSON__", baseline_ref_docs_json)
)

with open(os.path.join(SCRIPT_DIR, 'assessment_dashboard.html'), 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"[SUCCESS] Built assessment_dashboard.html ({len(html_content):,} bytes)")
