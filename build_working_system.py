# build_working_system.py
# Generates the complete unified Working System in learning_dashboard.html
# and gen_learning_dashboard.py with:
# 1. Course / Website Proper Noun Detector Tab
# 2. Prerequisite & Downstream Concept Hover Highlighting (rel-badges)
# 3. Cross-Subject & Cross-Level Project Auto-Expansion in My Work
# 4. Batch Delete Rows & Columns in My Work
# 5. Real-Time Dual Save to SQLite database, SQL dump, and Excel (Port 8765 sync_server API)
# 6. Landmark Papers & Grounding Literature for L3-L5 & key L1-L2 in concept popup
# 7. Name-based Proper Noun Auto-Sync for all identical task blocks

import os
import sys
import json

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "learning_database.json")
WORK_DATA_FILE = os.path.join(BASE_DIR, "my_work_data.json")
POSITIONS_DB_FILE = os.path.join(BASE_DIR, "positions_database.json")
with open(POSITIONS_DB_FILE, "r", encoding="utf-8") as f:
    POSITIONS_DATA = json.load(f)
BASELINE_POSITIONS = POSITIONS_DATA.get("positions") or POSITIONS_DATA.get("all_positions") or POSITIONS_DATA.get("base_positions", [])
OUT_FILE = os.path.join(BASE_DIR, "learning_dashboard.html")
GEN_PY_FILE = os.path.join(BASE_DIR, "gen_learning_dashboard.py")

with open(DB_FILE, "r", encoding="utf-8") as f:
    LEARNING_DB = json.load(f)

with open(WORK_DATA_FILE, "r", encoding="utf-8") as f:
    WORK_DATA = json.load(f)

print(f"Loaded {len(LEARNING_DB.get('concepts', []))} concepts and {sum(len(b) for s in WORK_DATA.get('sections', []) for r in s.get('rows', []) for b in r.get('cells', []))} work blocks.")

# Build HTML template
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>Data Science Working System — My Work, Learning Roadmap & Proper Noun Detector</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Outfit:wght@300;400;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet"/>

<!-- KaTeX for mathematical typesetting (Local with CDN fallback) -->
<link rel="stylesheet" href="katex.min.css"/>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css"/>
<script src="katex.min.js"></script>
<script>if (typeof katex === 'undefined') document.write('<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"><\/script>');</script>
<script src="auto-render.min.js"></script>
<script>if (typeof renderMathInElement === 'undefined') document.write('<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"><\/script>');</script>

<!-- Marked for markdown parsing (Local with CDN fallback) -->
<script src="marked.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>
<script>if (typeof marked === 'undefined') document.write('<script src="https://cdn.jsdelivr.net/npm/marked@11.1.1/marked.min.js"><\/script>');</script>

<style>
:root {
  --bg: #07090e;
  --bg2: #0e131f;
  --bg3: #141b2d;
  --bgh: #1c263e;
  --bdr: rgba(255,255,255,0.08);
  --bdr-h: rgba(255,255,255,0.18);
  --bdg: rgba(99,179,237,.25);
  --tp: #f8fafc;
  --ts: #94a3b8;
  --tm: #475569;
  --cc: #60a5fa;
  --gc: #34d399;
  --pc: #a78bfa;
  --oc: #fb923c;
  --rc: #f87171;
  --yc: #fbbf24;
  --pk: #f472b6;
  --oth: #94a3b8;
  
  --l1: #60a5fa;
  --l2: #34d399;
  --l3: #a78bfa;
  --l4: #f59e0b;
  --l5: #ef4444;
  
  --r: 8px;
  --rl: 16px;
  --shadow: 0 10px 30px -10px rgba(0,0,0,0.5);
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: 'Inter', sans-serif;
  background: var(--bg);
  color: var(--tp);
  min-height: 100vh;
  font-size: 14px;
  line-height: 1.55;
  overflow-x: auto;
}

body::before {
  content: '';
  position: fixed;
  inset: 0;
  background:
    radial-gradient(ellipse 90% 60% at 5% -10%, rgba(96,165,250,0.08) 0%, transparent 60%),
    radial-gradient(ellipse 70% 50% at 95% 10%, rgba(167,139,250,0.08) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 50% 90%, rgba(52,211,153,0.05) 0%, transparent 60%);
  pointer-events: none;
  z-index: 0;
}

/* HEADER */
header {
  position: relative;
  z-index: 10;
  padding: 28px 36px 16px;
  text-align: center;
  background: linear-gradient(180deg, rgba(14,19,31,0.95) 0%, transparent 100%);
}
.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--cc);
  background: rgba(96,165,250,0.12);
  border: 1px solid rgba(96,165,250,0.25);
  border-radius: 99px;
  padding: 5px 16px;
  margin-bottom: 12px;
}
h1 {
  font-family: 'Outfit', sans-serif;
  font-size: clamp(24px, 3.5vw, 40px);
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1.15;
  background: linear-gradient(135deg, #f8fafc 20%, #93c5fd 65%, #c4b5fd 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 8px;
}
.hsub {
  font-size: 13.5px;
  color: var(--ts);
  max-width: 720px;
  margin: 0 auto 16px;
  line-height: 1.6;
}

/* TOP NAV LINKS */
.top-nav-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1580px;
  margin: 0 auto 14px;
  padding: 0 10px;
}
.top-nav-btn {
  color: var(--ts);
  text-decoration: none;
  font-size: 13px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 18px;
  border: 1px solid var(--bdr);
  border-radius: 999px;
  background: var(--bg2);
  transition: all 0.2s;
  cursor: pointer;
  font-family: inherit;
}
.top-nav-btn:hover {
  color: #fff;
  border-color: var(--bdr-h);
  background: var(--bgh);
  transform: translateY(-1px);
}
.top-nav-btn.primary {
  color: #fff;
  background: linear-gradient(135deg, rgba(37,99,235,0.7), rgba(59,130,246,0.7));
  border-color: rgba(96,165,250,0.5);
}

/* SYSTEM MAIN TABBAR (3 Tabs) */
.sys-tabbar {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin: 0 auto 16px;
  position: relative;
  z-index: 25;
  flex-wrap: wrap;
}
.sys-tab-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 9px 20px;
  font-family: 'Outfit', sans-serif;
  font-size: 10px;
  font-weight: 700;
  color: var(--ts);
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 999px;
  cursor: pointer;
  transition: all 0.22s ease;
  user-select: none;
}
.sys-tab-btn:hover {
  color: var(--tp);
  border-color: rgba(255,255,255,0.25);
  background: var(--bgh);
}
.sys-tab-btn.active {
  color: #fff;
  background: linear-gradient(135deg, #1e40af 0%, #2563eb 100%);
  border-color: #60a5fa;
  box-shadow: 0 0 20px rgba(37,99,235,0.5);
}

/* PANES */
.working-pane {
  display: none;
  position: relative;
  z-index: 5;
}
.working-pane.active {
  display: block;
}

/* ============================================================ */
/* MY WORK SECTION STYLES                                       */
/* ============================================================ */
.toolbar {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 8px;
  padding: 12px 32px;
  background: rgba(15,20,32,.85);
  border-top: 1px solid var(--bdr);
  border-bottom: 1px solid var(--bdr);
  position: relative;
  z-index: 20;
}
.tb-sep { width: 1px; height: 22px; background: var(--bdr); margin: 0 4px; }
.tb-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 7px 15px;
  border-radius: var(--r);
  border: 1px solid var(--bdr);
  background: var(--bg2);
  color: var(--ts);
  font-size: 9.5px;
  font-weight: 600;
  cursor: pointer;
  transition: all .18s;
  font-family: inherit;
  white-space: nowrap;
}
.tb-btn:hover { border-color: rgba(255,255,255,.18); color: var(--tp); background: var(--bgh); }
.tb-btn.active { background: rgba(59,130,246,.18); border-color: rgba(59,130,246,.5); color: var(--cc); }
.tb-btn.danger { border-color: rgba(248,113,113,.3); color: var(--rc); }
.tb-btn.danger:hover { background: rgba(248,113,113,.12); border-color: rgba(248,113,113,.5); }
.tb-btn.danger.active { background: rgba(248,113,113,.15); border-color: rgba(248,113,113,.5); }
.tb-btn.success { border-color: rgba(74,222,128,.3); color: var(--gc); }
.tb-btn.success:hover { background: rgba(74,222,128,.1); border-color: rgba(74,222,128,.5); }

.fbar {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 6px;
  padding: 10px 28px 6px;
  position: relative;
  z-index: 10;
}
.fb {
  padding: 5px 14px;
  border-radius: 99px;
  border: 1px solid var(--bdr);
  background: var(--bg2);
  color: var(--ts);
  font-size: 8.5px;
  font-weight: 500;
  cursor: pointer;
  transition: all .2s;
  font-family: inherit;
}
.fb:hover { border-color: rgba(255,255,255,.2); color: var(--tp); background: var(--bgh); }
.fb.on { background: rgba(59,130,246,.15); border-color: rgba(59,130,246,.5); color: var(--cc); }

.work-stats {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px 32px 16px;
  max-width: 1580px;
  width: 100%;
  margin: 0 auto;
}
.work-stats-row {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 8px 18px;
  padding: 8px 20px;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 99px;
}
.work-stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 9px;
  font-weight: 600;
  color: var(--ts);
  cursor: pointer;
  user-select: none;
  transition: all 0.18s;
  padding: 5px 12px;
  border-radius: 99px;
  border: 1px solid transparent;
}
.work-stat-item:hover { color: #fff; background: rgba(255,255,255,0.06); }
.work-stat-item.active { color: #fff; background: rgba(59,130,246,0.18); border-color: rgba(59,130,246,0.5); }
.work-stat-num { font-weight: 800; font-family: 'Outfit', sans-serif; font-size: 11px; }

.work-lvbar {
  display: grid;
  position: sticky;
  top: 0;
  z-index: 40;
  background: rgba(10,13,20,.94);
  backdrop-filter: blur(16px);
  border-bottom: 1px solid var(--bdr);
  padding: 0 32px;
}
.work-lvlbl {
  font-size: 9px;
  font-weight: 700;
  letter-spacing: .08em;
  text-transform: uppercase;
  color: var(--ts);
  padding: 12px;
  display: flex;
  align-items: center;
}
.work-lvh {
  padding: 9px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  cursor: text;
}
.work-lvh:hover { background: rgba(255,255,255,.04); border-radius: var(--r); }
.work-lvn { font-family: 'Outfit', sans-serif; font-size: 12px; font-weight: 800; }
.work-lv1 .work-lvn { color: var(--l1); }
.work-lv2 .work-lvn { color: var(--l2); }
.work-lv3 .work-lvn { color: var(--l3); }
.work-lv4 .work-lvn { color: var(--l4); }
.work-lv5 .work-lvn { color: var(--l5); }

.work-rw {
  position: relative;
  z-index: 5;
  padding: 14px 32px 80px;
  max-width: 1580px;
  margin: 0 auto;
  overflow-x: auto;
}
.work-sg {
  margin-bottom: 12px;
  border-radius: var(--rl);
  border: 1px solid var(--bdr);
  background: var(--bg3);
  overflow-x: auto;
  overflow-y: visible;
  transition: box-shadow .3s;
}
.work-sg:hover { box-shadow: 0 0 24px rgba(99,179,237,.1); }
.work-sgh {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  border-bottom: 1px solid var(--bdr);
  background: var(--bg2);
  cursor: pointer;
  user-select: none;
}
.work-sgi { font-size: 12px; }
.work-sgt { font-family: 'Outfit', sans-serif; font-size: 11px; font-weight: 800; }
.work-sgm { font-size: 8.5px; color: var(--ts); margin-left: auto; }

.work-db { border-bottom: 1px solid var(--bdr); }
.work-db:last-child { border-bottom: none; }
.work-inh { display: grid; border-bottom: 1px solid var(--bdr); }
.work-inht {
  padding: 9px 14px;
  font-size: 9.5px;
  font-weight: 700;
  border-right: 1px solid var(--bdr);
  display: flex;
  align-items: center;
  gap: 6px;
  position: relative;
}
.work-sr { display: grid; border-top: 1px solid var(--bdr); align-items: stretch; }
.work-sr:first-child { border-top: none; }

.work-cl {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  justify-content: center;
  gap: 4px;
  padding: 12px 14px 12px 24px;
  text-align: left;
  background: var(--bg3);
  font-size: 13px;
  font-weight: 700;
  color: var(--tp);
  border-right: 1px solid var(--bdr);
  line-height: 1.3;
  cursor: text;
  position: relative;
  word-break: break-word;
  transition: background .15s;
}
.work-cl:hover { background: rgba(255,255,255,.04); }
.work-cl-icon {
  font-size: 20px;
  line-height: 1.1;
}
.work-cl-title {
  font-family: 'Outfit', sans-serif;
  font-size: 13.5px;
  font-weight: 800;
  color: var(--tp);
  line-height: 1.25;
  letter-spacing: .01em;
}
.work-cl-count {
  font-size: 11px;
  color: var(--ts);
  font-weight: 600;
}
.row-drag-handle {
  position: absolute;
  left: 6px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--tm);
  font-size: 14px;
  line-height: 1;
  cursor: grab;
  opacity: 0.4;
  padding: 4px 2px;
  user-select: none;
  transition: opacity .15s, color .15s;
}
.work-cl:hover .row-drag-handle { opacity: 0.95; color: var(--ts); }
.row-drag-handle:active { cursor: grabbing; }

.work-lc {
  padding: 10px 10px 16px;
  border-right: 1px solid var(--bdr);
  display: flex;
  flex-direction: column;
  gap: 5px;
  min-height: 60px;
  position: relative;
  transition: background .15s;
}
.work-lc:last-child { border-right: none; }
.work-lc.drop-target { background: rgba(99,179,237,.08); outline: 1px dashed var(--cc); }
.work-lc.add-hover { background: rgba(74,222,128,.06); cursor: pointer; }

.work-lname {
  font-size: 9px;
  font-weight: 700;
  color: #cbd5e1;
  text-transform: uppercase;
  letter-spacing: .05em;
  padding: 3px 0 5px;
  border-bottom: 1px solid rgba(255,255,255,.07);
  margin-bottom: 5px;
  cursor: text;
  word-break: break-word;
  white-space: normal;
  line-height: 1.3;
}
.work-lname:hover { color: #cbd5e1; }

.work-p {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2.5px;
  padding: 5px 24px 5px 8px;
  border-radius: 6px;
  font-size: 7.5px;
  font-weight: 500;
  line-height: 1.3;
  border: 1px solid transparent;
  position: relative;
  width: 100%;
  cursor: grab;
  transition: all .15s;
  user-select: none;
  word-break: break-word;
}
.work-p:hover { transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0,0,0,0.3); }
.work-p.dragging { opacity: 0.4; outline: 1px dashed var(--cc); }
.work-p-text { word-break: break-word; flex: 1; min-width: 0; }

/* Status Button inside Block */
.work-blk-del {
  display: none;
  position: absolute;
  top: 2px;
  right: 4px;
  width: 10px;
  height: 10px;
  border-radius: 2px;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.15);
  color: var(--ts);
  cursor: pointer;
  font-size: 8px;
  line-height: 1;
  align-items: center;
  justify-content: center;
  padding: 0;
  transition: all .15s;
  z-index: 5;
}
.work-p:hover .work-blk-del {
  display: flex;
}
.work-blk-del:hover {
  background: rgba(239, 68, 68, 0.25);
  border-color: #ef4444;
  color: #fca5a5;
}

.work-blk-status {
  position: absolute;
  bottom: 3px;
  right: 5px;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  border: 1.5px solid rgba(255,255,255,.2);
  cursor: pointer;
  transition: all .18s;
  background: #374151;
  flex-shrink: 0;
  padding: 0;
  display: block;
}
.work-blk-status:hover { transform: scale(1.25); }
.work-blk-status[data-s="none"] { background: #374151; border-color: rgba(248,113,113,.4); }
.work-blk-status[data-s="progress"] {
  background: #f59e0b!important;
  border-color: #fef08a!important;
  box-shadow: 0 0 10px rgba(245,158,11,1), 0 0 4px #fbbf24!important;
}
.work-blk-status[data-s="done"] {
  background: #22c55e!important;
  border-color: #4ade80!important;
  box-shadow: 0 0 8px rgba(34,197,94,.8);
}

.work-p[data-status="progress"] {
  border-left: 3.5px solid #f59e0b!important;
  background: linear-gradient(90deg, rgba(245,158,11,.14) 0%, rgba(245,158,11,.04) 100%)!important;
}
.work-p[data-status="done"] {
  border-left: 3.5px solid #22c55e!important;
  background: linear-gradient(90deg, rgba(34,197,94,.12) 0%, rgba(34,197,94,.03) 100%)!important;
}

/* Color types */
.tc-cert { background: rgba(59,130,246,.12); color: #93c5fd; border-color: rgba(59,130,246,.25); }
.tc-proj, .tc-personal_project { background: rgba(249,115,22,.12); color: #fdba74; border-color: rgba(249,115,22,.25); }
.tc-paper { background: rgba(74,222,128,.1); color: #86efac; border-color: rgba(74,222,128,.2); }
.tc-deployment_product { background: rgba(20,184,166,.14); color: #5eead4; border-color: rgba(20,184,166,.35); }
.tc-sales_product { background: rgba(234,179,8,.14); color: #fde047; border-color: rgba(234,179,8,.35); }
.tc-competition { background: rgba(168,85,247,.14); color: #d8b4fe; border-color: rgba(168,85,247,.35); }
.tc-prof_exp { background: rgba(56,189,248,.14); color: #7dd3fc; border-color: rgba(56,189,248,.35); }
.tc-edu { background: rgba(244,114,182,.14); color: #f9a8d4; border-color: rgba(244,114,182,.35); }
.tc-other { background: rgba(248,113,113,.1); color: #fca5a5; border-color: rgba(248,113,113,.2); }

/* LINKED PROPER NOUN CHIPS ON WORK BLOCKS */
.work-p-concept-tag {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  font-size: 6.5px;
  font-weight: 600;
  padding: 1.5px 6px;
  border-radius: 999px;
  background: rgba(96,165,250,0.18);
  border: 1px solid rgba(96,165,250,0.4);
  color: #93c5fd;
  margin-top: 2px;
  max-width: 100%;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Mode banner */
.work-mode-banner {
  display: none;
  position: fixed;
  bottom: 80px;
  left: 50%;
  transform: translateX(-50%);
  background: #1e3a5f;
  border: 1px solid var(--cc);
  color: var(--tp);
  padding: 8px 20px;
  border-radius: 99px;
  font-size: 12px;
  font-weight: 600;
  z-index: 200;
  gap: 10px;
  align-items: center;
}
.work-mode-banner.show { display: flex; }
.work-mode-cancel { cursor: pointer; color: var(--rc); font-size: 14px; margin-left: 4px; }

/* ============================================================ */
/* LEARNING ROADMAP STYLES (WITH HOVER PREREQUISITE HIGHLIGHTING)*/
/* ============================================================ */
.stats-bar {
  display: flex;
  justify-content: center;
  gap: 14px;
  margin: 0 auto 20px;
  max-width: 1580px;
  width: 100%;
  flex-wrap: wrap;
}
.stat-card.active {
  border-color: rgba(96, 165, 250, 0.6);
  background: rgba(59, 130, 246, 0.15);
  box-shadow: 0 0 16px rgba(59, 130, 246, 0.25);
}
.stat-card {
  cursor: pointer;
  user-select: none;
  transition: all 0.2s ease;
}
.stat-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: var(--rl);
  padding: 14px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
  transition: all 0.2s ease;
  user-select: none;
  min-width: 160px;
}
.stat-card:hover { border-color: rgba(255,255,255,0.2); transform: translateY(-2px); }
.stat-val { font-family: 'Outfit', sans-serif; font-size: 18px; font-weight: 800; line-height: 1.1; }
.stat-lbl { font-size: 9px; color: var(--ts); font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; margin-top: 4px; }


/* COMPACT MULTI-SELECT FILTER ENGINE (Learning Roadmap & My Work) */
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
  font-size: 10px;
  opacity: 0.6;
  margin-left: 2px;
}

.ms-popup {
  display: none;
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  min-width: 190px;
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

.track-filter-bar {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  padding: 0 36px 14px;
  max-width: 1580px;
  margin: 0 auto;
}
.track-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 7px 18px;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 999px;
  font-size: 9px;
  font-weight: 600;
  color: var(--ts);
  cursor: pointer;
  transition: all 0.18s;
  user-select: none;
}
.track-pill:hover { border-color: var(--bdr-h); color: var(--tp); }
.track-pill.active {
  background: rgba(96,165,250,0.14);
  border-color: var(--cc);
  color: #fff;
  font-weight: 600;
  box-shadow: 0 0 12px rgba(96,165,250,0.25);
}

.search-action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1400px;
  margin: 0 auto 12px;
  padding: 0 36px;
  gap: 16px;
}
.search-wrapper { position: relative; flex: 1; max-width: 480px; }
.search-input {
  width: 100%;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: 999px;
  padding: 10px 20px 10px 42px;
  font-size: 9.5px;
  color: var(--tp);
  outline: none;
  font-family: inherit;
  transition: all 0.2s;
}
.search-input:focus {
  border-color: var(--cc);
  box-shadow: 0 0 15px rgba(96,165,250,0.2);
  background: var(--bg3);
}
.search-icon { position: absolute; left: 12px; top: 50%; transform: translateY(-50%); font-size: 9.5px; color: var(--ts); }

.grid-container {
  padding: 16px 36px 80px;
  min-width: 1400px;
  max-width: 1580px;
  margin: 0 auto;
}
.track-row {
  display: grid;
  grid-template-columns: 150px repeat(5, minmax(160px, 1fr));
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: var(--rl);
  margin-bottom: 16px;
  overflow: hidden;
  transition: all 0.25s ease;
}
.track-row:hover { border-color: rgba(255,255,255,0.14); box-shadow: var(--shadow); }
.track-row.hidden { display: none !important; }

.track-label-cell {
  padding: 8px 10px;
  background: var(--bg3);
  border-right: 1px solid var(--bdr);
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 4px;
  position: relative;
}
.tl-title { font-family: 'Outfit', sans-serif; font-size: 16.5px; font-weight: 800; color: var(--tp); }
.tl-count { font-size: 12.5px; color: var(--ts); font-weight: 600; }

.track-level-cell {
  padding: 10px 10px 14px;
  border-right: 1px solid var(--bdr);
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: rgba(14,19,31,0.5);
  position: relative;
  min-height: 140px;
  transition: background 0.18s, outline 0.18s;
}
.track-level-cell:last-child { border-right: none; }
.track-level-cell.drag-over-cell { background: rgba(96,165,250,0.14) !important; outline: 2px dashed var(--cc) !important; }

.cell-subhead {
  font-size: 7px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.02em;
  color: #cbd5e1;
  padding: 2px 4px;
  line-height: 1.25;
  word-break: normal;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  cursor: text;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.cell-subhead:hover { color: #fff; background: rgba(255,255,255,0.03); border-radius: 4px; }

/* PREREQUISITE & DOWNSTREAM HIGHLIGHTING (Requirement 2) */
body.highlighting .concept-block {
  opacity: 0.45;
}
body.highlighting .concept-block.hl-target {
  opacity: 1;
  filter: none;
  outline: 2px solid #ffffff !important;
  box-shadow: 0 0 12px rgba(255, 255, 255, 0.45) !important;
  z-index: 25;
}
/* Prerequisite: Clean RED outline, light glow, no heavy blur haze */
body.highlighting .concept-block.hl-prereq {
  opacity: 1 !important;
  filter: none !important;
  outline: 2px solid #ef4444 !important;
  border-color: #f87171 !important;
  background: rgba(239, 68, 68, 0.16) !important;
  box-shadow: 0 0 10px rgba(239, 68, 68, 0.4) !important;
  z-index: 30 !important;
}
/* Unlocks: Clean GREEN outline, light glow */
body.highlighting .concept-block.hl-extended {
  opacity: 1 !important;
  filter: none !important;
  outline: 2px solid #10b981 !important;
  border-color: #34d399 !important;
  background: rgba(16, 185, 129, 0.16) !important;
  box-shadow: 0 0 10px rgba(16, 185, 129, 0.4) !important;
  z-index: 30 !important;
}
.rel-badge {
  display: none;
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  padding: 1.5px 5px;
  border-radius: 3px;
  margin-bottom: 2px;
  width: fit-content;
  line-height: 1.2;
}
.concept-block.hl-prereq .rel-badge.badge-prereq {
  display: inline-block !important;
  background: #ef4444 !important;
  color: #fff !important;
  box-shadow: 0 2px 6px rgba(239, 68, 68, 0.45) !important;
}
.concept-block.hl-extended .rel-badge.badge-extended {
  display: inline-block !important;
  background: #10b981 !important;
  color: #fff !important;
  box-shadow: 0 2px 6px rgba(16, 185, 129, 0.45) !important;
}

/* CONCEPT CARDS */
.concept-block {
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 6px 9px;
  background: var(--bg3);
  border: 1px solid rgba(255,255,255,0.09);
  border-radius: 6px;
  cursor: grab;
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  position: relative;
  user-select: none;
}
.concept-block:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 18px rgba(0,0,0,0.4);
  z-index: 10;
}
.concept-block.dragging { opacity: 0.4; transform: scale(0.96); outline: 2px dashed var(--cc); }

/* VISUAL MARKING FOR LINKED WORK (Requirement 3) */
.concept-block.has-linked-work {
  border-top: 2px solid #fb923c !important;
  background: linear-gradient(135deg, rgba(249,115,22,0.12) 0%, rgba(20,27,45,0.95) 100%) !important;
  box-shadow: 0 0 14px rgba(249,115,22,0.25);
}
.work-link-badge {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 7px;
  font-weight: 700;
  padding: 1px 4px;
  border-radius: 999px;
  background: rgba(249,115,22,0.22);
  border: 1px solid rgba(249,115,22,0.6);
  color: #fdba74;
  line-height: 1.2;
}

.cb-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
  width: 100%;
}
.cb-name {
  font-size: 7.5px;
  font-weight: 600;
  line-height: 1.3;
  color: var(--tp);
  flex: 1;
  word-break: break-word;
}
.cb-status {
  width: 11px;
  height: 11px;
  border-radius: 50%;
  border: 1.5px solid rgba(255,255,255,0.3);
  flex-shrink: 0;
  margin-top: 1px;
  transition: all 0.25s;
  background: #334155;
  cursor: pointer;
}
.concept-block[data-status="progress"] {
  border-left: 4px solid #f59e0b !important;
  box-shadow: 0 0 16px rgba(245,158,11,0.3) !important;
}
.concept-block[data-status="done"] {
  border-left: 4px solid #22c55e !important;
  box-shadow: 0 0 16px rgba(34,197,94,0.28) !important;
}

.cb-status[data-status="progress"] {
  background: #f59e0b !important;
  border-color: #fef08a !important;
  box-shadow: 0 0 10px rgba(245,158,11,1), 0 0 4px #fbbf24 !important;
}
.cb-status[data-status="done"] {
  background: #22c55e !important;
  border-color: #4ade80 !important;
  box-shadow: 0 0 8px rgba(34, 197, 94, 0.8) !important;
}

.cell-add-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  padding: 4px;
  background: transparent;
  border: 1px dashed rgba(255,255,255,0.12);
  border-radius: var(--r);
  color: var(--ts);
  font-size: 7.5px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  opacity: 0.6;
}
.cell-add-btn:hover {
  opacity: 1;
  color: var(--cc);
  border-color: var(--cc);
  background: rgba(96,165,250,0.08);
}

/* ============================================================ */
/* TAB 3: PROPER NOUN DETECTOR (Requirement 1)                  */
/* ============================================================ */
.detector-container {
  max-width: 1580px;
  margin: 0 auto;
  padding: 20px 36px 80px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.detector-input-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: var(--rl);
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  box-shadow: var(--shadow);
}
.detector-textarea {
  width: 100%;
  min-height: 180px;
  background: var(--bg);
  border: 1px solid var(--bdr);
  border-radius: var(--r);
  padding: 14px;
  color: #fff;
  font-family: inherit;
  font-size: 13.5px;
  line-height: 1.6;
  resize: vertical;
  outline: none;
  transition: border-color 0.2s;
}
.detector-textarea:focus {
  border-color: var(--cc);
  box-shadow: 0 0 15px rgba(96,165,250,0.2);
}
.detector-results-card {
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: var(--rl);
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.detector-stats-row {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}
.detector-stat-box {
  background: var(--bg3);
  border: 1px solid var(--bdr);
  border-radius: var(--r);
  padding: 10px 16px;
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 110px;
}
.detector-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12.5px;
}
.detector-table th {
  background: var(--bg3);
  color: var(--ts);
  font-weight: 700;
  text-transform: uppercase;
  font-size: 10.5px;
  letter-spacing: 0.05em;
  padding: 10px 14px;
  text-align: left;
  border-bottom: 1px solid var(--bdr);
}
.detector-table td {
  padding: 10px 14px;
  border-bottom: 1px solid rgba(255,255,255,0.05);
  color: #cbd5e1;
}
.detector-table tr:hover {
  background: rgba(255,255,255,0.03);
}

/* ============================================================ */
/* MODALS                                                       */
/* ============================================================ */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(7,9,14,0.85);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 500;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.25s ease;
  padding: 20px;
}
.modal-overlay.show { opacity: 1; pointer-events: auto; }

.modal-dialog {
  background: var(--bg2);
  border: 1px solid var(--bdr-h);
  border-radius: 16px;
  width: 92vw !important;
  max-width: 1000px !important;
  min-width: 600px;
  max-height: 88vh !important;
  display: flex;
  flex-direction: column;
  box-shadow: 0 25px 60px -15px rgba(0,0,0,0.9);
  overflow: hidden;
}

.modal-header {
  padding: 20px 24px 16px;
  background: var(--bg3);
  border-bottom: 1px solid var(--bdr);
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.modal-body {
  padding: 24px;
  overflow-y: auto;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* CONTENT SECTIONS IN MODAL */
.concept-section {
  background: var(--bg);
  border: 1px solid var(--bdr);
  border-radius: var(--r);
  padding: 16px 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.cs-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 700;
  color: #93c5fd;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  padding-bottom: 6px;
}
.cs-content {
  font-size: 14px;
  color: #cbd5e1;
  line-height: 1.65;
}

/* LANDMARK PAPERS SECTION (Requirement 6) */
.paper-card {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 12px 14px;
  background: var(--bg2);
  border: 1px solid rgba(147,197,253,0.25);
  border-left: 3.5px solid #60a5fa;
  border-radius: var(--r);
  margin-bottom: 8px;
}
.paper-title {
  font-size: 15px;
  font-weight: 700;
  color: #f1f5f9;
}
.paper-meta {
  font-size: 13px;
  color: #93c5fd;
  font-weight: 500;
}
.paper-impact {
  font-size: 13.5px;
  color: #cbd5e1;
  line-height: 1.55;
}

/* LINKED WORK SECTION IN CONCEPT MODAL */
.linked-work-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  background: var(--bg2);
  border: 1px solid var(--bdr);
  border-radius: var(--r);
  margin-bottom: 6px;
  gap: 10px;
}
.linked-work-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.linked-work-title {
  font-size: 14.5px;
  font-weight: 600;
  color: var(--tp);
}
.linked-work-meta {
  font-size: 12.5px;
  color: var(--ts);
  display: flex;
  gap: 8px;
  align-items: center;
}

/* EDIT BLOCK MODAL (Requirement 3 - matching user screenshot) */
.dialog-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.75);
  backdrop-filter: blur(6px);
  display: none;
  align-items: center;
  justify-content: center;
  z-index: 600;
}
.dialog-overlay.show, .dialog-overlay.active { display: flex !important; }
.dialog-box {
  background: #0f1420;
  border: 1px solid rgba(255,255,255,0.15);
  border-radius: 16px;
  width: 92vw !important;
  max-width: 1000px !important;
  max-height: 88vh !important;
  padding: 24px 28px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.85);
  display: flex;
  flex-direction: column;
  gap: 16px;
  overflow-y: auto;
}
.dlg-input {
  width: 100%;
  background: #07090e;
  border: 1px solid rgba(255,255,255,0.14);
  border-radius: 8px;
  color: #fff;
  font-family: inherit;
  font-size: 13px;
  padding: 9px 12px;
  outline: none;
  transition: border-color 0.2s;
}
.dlg-input:focus { border-color: #3b82f6; box-shadow: 0 0 10px rgba(59,130,246,0.3); }

.concept-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 8px;
  background: rgba(59,130,246,0.15);
  border: 1px solid rgba(59,130,246,0.4);
  border-radius: 999px;
  font-size: 11px;
  color: #93c5fd;
  font-weight: 500;
}
.concept-chip-remove {
  background: none;
  border: none;
  color: #93c5fd;
  cursor: pointer;
  font-size: 13px;
  font-weight: 700;
  padding: 0 2px;
  display: flex;
  align-items: center;
}
.concept-chip-remove:hover { color: #f87171; }
</style>
</head>
<body>

<!-- HEADER -->
<header>
  <div class="top-nav-bar">
    <a href="dashboard.html" class="top-nav-btn">&#x1F3DB;&#xFE0F; Central System (Function Roadmap) &#x2197;</a>
    <a href="information_dashboard.html" class="top-nav-btn" style="color:#34d399;">&#x1F4CA; Information System (Job Demand) &#x2197;</a>
    <a href="assessment_dashboard.html" class="top-nav-btn" style="color:#f472b6;">&#x1F3AF; Assessment Prep System &#x2197;</a>
    <div class="eyebrow">&#x26A1; INDEPENDENT WORKING SYSTEM</div>
  </div>
  <h1>Data Science Working System</h1>
  <p class="hsub">
    Integrated execution workspace uniting your hands-on Task &amp; Project Portfolio (<strong>My Work</strong>),
    the technical mastery curriculum (<strong>Learning Roadmap</strong>), and the automated <strong>Course Proper Noun Detector</strong>.
  </p>

  <!-- SYSTEM MAIN TAB SWITCHER (3 Tabs) -->
  <div class="sys-tabbar">
    <button class="sys-tab-btn active" id="btn-tab-work" onclick="switchSystemTab('work')">
      &#x1F4CB; My Work (Task Execution)
    </button>
    <button class="sys-tab-btn" id="btn-tab-learn" onclick="switchSystemTab('learn')">
      &#x1F52C; Learning Roadmap (Concept Mastery)
    </button>
    <button class="sys-tab-btn" id="btn-tab-detector" onclick="switchSystemTab('detector')">
      &#x1F50D; Course Proper Noun Detector
    </button>
  </div>
</header>

<!-- ============================================================ -->
<!-- PANE 1: MY WORK (INDEPENDENT TASK SYSTEM)                     -->
<!-- ============================================================ -->
<div class="working-pane active" id="pane-work">
  <!-- INDEPENDENT TOOLBAR FOR MY WORK (WITH MODAL DELETE) -->
  <div class="toolbar">
    <button class="tb-btn" id="work-btn-undo" onclick="undoWork()" title="Undo My Work change" disabled>&#x21B6; Undo</button>
    <button class="tb-btn" id="work-btn-redo" onclick="redoWork()" title="Redo My Work change" disabled>&#x21B7; Redo</button>
    <button class="tb-btn success" onclick="saveWorkState(true)" title="Save to browser &amp; database simultaneously">&#x1F4BE; Save</button>
    <div class="tb-sep"></div>
    <button class="tb-btn success" id="work-btn-add-col" onclick="toggleWorkMode('add-col')">＋ Add Column</button>
    <button class="tb-btn danger" onclick="openBatchDeleteColsModal()" title="Select one or multiple columns to delete">− Delete Column</button>
    <div class="tb-sep"></div>
    <button class="tb-btn success" id="work-btn-add-row" onclick="toggleWorkMode('add-row')">＋ Add Row</button>
    <button class="tb-btn danger" onclick="openBatchDeleteRowsModal()" title="Select one or multiple rows to delete">− Delete Row</button>
    <div class="tb-sep"></div>
    <a href="roadmap_system.xlsx" download class="tb-btn success" style="text-decoration:none;display:inline-flex;align-items:center;gap:6px;" title="Export Excel database">&#x1F4E5; Export Excel (.xlsx)</a>
    <button type="button" onclick="downloadWorkingSqlFile()" class="tb-btn" style="display:inline-flex;align-items:center;gap:6px;" title="Download SQL schema &amp; inserts">&#x1F4BE; Download SQL</button>
  </div>

  <!-- SECTION FILTER BAR -->
  <div class="fbar">
    <button class="fb on" id="work-fb-all" onclick="filterWorkSection('all')">All Sections</button>
    <button class="fb" id="work-fb-tech" onclick="filterWorkSection('tech')">&#x1F527; Technical</button>
    <button class="fb" id="work-fb-domain" onclick="filterWorkSection('domain')">&#x1F310; Domain Knowledge</button>
    <button class="fb" id="work-fb-soft" onclick="filterWorkSection('soft')">&#x1F5E3;&#xFE0F; Soft Skills</button>
  </div>

  <!-- MODE BANNER -->
  <div class="work-mode-banner" id="work-mode-banner">
    <span id="work-mode-text">Mode active</span>
    <span class="work-mode-cancel" onclick="setWorkMode('normal')">&#x2715; Cancel</span>
  </div>

  <!-- STATS -->
  <div class="work-stats">
    <div class="work-stats-row">
      <div class="work-stat-item active" id="wsi-total" onclick="filterWorkStat('all')" title="Click to show all">
        <span class="work-stat-num" id="wst-total">0</span> Total
      </div>
      <div class="tb-sep"></div>
      <div class="work-stat-item" id="wsi-type-cert" onclick="filterWorkStat('type','cert')" title="Filter by Certifications">
        <span class="work-stat-num" id="wst-cert" style="color:#60a5fa">0</span> &#x1F393; Certifications
      </div>
      <div class="work-stat-item" id="wsi-type-proj" onclick="filterWorkStat('type','proj')" title="Filter by Personal Projects">
        <span class="work-stat-num" id="wst-proj" style="color:#fb923c">0</span> &#x1F680; Personal Projects
      </div>
      <div class="work-stat-item" id="wsi-type-deployment_product" onclick="filterWorkStat('type','deployment_product')" title="Filter by Deployment Products">
        <span class="work-stat-num" id="wst-deployment" style="color:#2dd4bf">0</span> &#x1F6E0;&#xFE0F; Deployment Products
      </div>
      <div class="work-stat-item" id="wsi-type-sales_product" onclick="filterWorkStat('type','sales_product')" title="Filter by Sales Products">
        <span class="work-stat-num" id="wst-sales" style="color:#facc15">0</span> &#x1F4B0; Sales Products
      </div>
      <div class="work-stat-item" id="wsi-type-competition" onclick="filterWorkStat('type','competition')" title="Filter by Competitions">
        <span class="work-stat-num" id="wst-comp" style="color:#c084fc">0</span> &#x1F3C6; Competitions
      </div>
      <div class="work-stat-item" id="wsi-type-prof_exp" onclick="filterWorkStat('type','prof_exp')" title="Filter by Professional Experience">
        <span class="work-stat-num" id="wst-prof_exp" style="color:#38bdf8">0</span> &#x1F4BC; Professional Experience
      </div>
      <div class="work-stat-item" id="wsi-type-edu" onclick="filterWorkStat('type','edu')" title="Filter by Education">
        <span class="work-stat-num" id="wst-edu" style="color:#f472b6">0</span> &#x1F3EB; Education
      </div>
      <div class="work-stat-item" id="wsi-type-paper" onclick="filterWorkStat('type','paper')" title="Filter by Papers">
        <span class="work-stat-num" id="wst-paper" style="color:#4ade80">0</span> &#x1F4C4; Papers
      </div>
      <div class="work-stat-item" id="wsi-type-other" onclick="filterWorkStat('type','other')" title="Filter by Resources">
        <span class="work-stat-num" id="wst-other" style="color:#f87171">0</span> &#x1F4D6; Resources
      </div>
    </div>
    <div class="work-stats-row">
      <div class="work-stat-item" id="wsi-status-done" onclick="filterWorkStat('status','done')" title="Filter by Done">
        <span class="work-stat-num" id="wss-done" style="color:#22c55e">0</span> &#x1F7E2; Done
      </div>
      <div class="work-stat-item" id="wsi-status-progress" onclick="filterWorkStat('status','progress')" title="Filter by In Progress">
        <span class="work-stat-num" id="wss-progress" style="color:#f59e0b">0</span> &#x1F7E1; In Progress
      </div>
      <div class="work-stat-item" id="wsi-status-none" onclick="filterWorkStat('status','none')" title="Filter by Planned">
        <span class="work-stat-num" id="wss-none" style="color:#6b7280">0</span> &#x26AA; Planned
      </div>
      <div class="tb-sep"></div>
      <div id="work-ats-demand-bar" style="display:inline-flex;align-items:center;gap:12px;background:rgba(56,189,248,0.1);border:1px solid rgba(56,189,248,0.32);border-radius:8px;padding:4px 12px;font-size:11.5px;color:#e2e8f0;flex-wrap:wrap;" title="Aggregated ATS Market Demand across currently filtered My Work items (deduplicated positions)">
        <span style="font-size:10.5px;font-weight:700;color:#93c5fd;text-transform:uppercase;letter-spacing:.03em;">&#x1F4CA; ATS Market Demand:</span>
        <span>Positions: <strong id="work-ats-posts" style="color:#38bdf8;">0 posts</strong></span>
        <span>Proportion: <strong id="work-ats-prop" style="color:#93c5fd;">0%</strong></span>
        <span>Avg Salary: <strong id="work-ats-sal" style="color:#4ade80;">&mdash;</strong></span>
      </div>
    </div>
  </div>

    <!-- PROPORTION & SALARY MULTI-SELECT FILTERS (MY WORK) -->
  <div class="work-market-filters-row" style="display:flex;gap:12px;align-items:center;margin:8px 0 14px;padding:0 4px;flex-wrap:wrap;">
    <!-- Market Proportion Multi-Select -->
    <div class="ms-wrap" id="ms-work-prop">
      <div class="filter-select-btn" onclick="toggleMsDropdown('ms-work-prop')">
        <span class="ms-btn-text">All Proportions</span>
        <span class="ms-chevron">&#x25BC;</span>
      </div>
      <div class="ms-popup">
        <div class="ms-opt ms-opt-all" onclick="msToggleWorkPropAll()">
          <input type="checkbox" id="cb-all-work-prop" checked/> <span>All Proportions</span>
        </div>
        <div class="ms-opt" onclick="msToggleWorkPropItem('high', event)"><input type="checkbox" value="high"/> <span>High Demand (&ge; 12%)</span></div>
        <div class="ms-opt" onclick="msToggleWorkPropItem('mid', event)"><input type="checkbox" value="mid"/> <span>Moderate Demand (6% - 12%)</span></div>
        <div class="ms-opt" onclick="msToggleWorkPropItem('low', event)"><input type="checkbox" value="low"/> <span>Emerging / Niche (&lt; 6%)</span></div>
      </div>
    </div>

    <!-- Salary Range Multi-Select -->
    <div class="ms-wrap" id="ms-work-salary">
      <div class="filter-select-btn" onclick="toggleMsDropdown('ms-work-salary')">
        <span class="ms-btn-text">All Salaries</span>
        <span class="ms-chevron">&#x25BC;</span>
      </div>
      <div class="ms-popup">
        <div class="ms-opt ms-opt-all" onclick="msToggleWorkSalAll()">
          <input type="checkbox" id="cb-all-work-salary" checked/> <span>All Salaries</span>
        </div>
        <div class="ms-opt" onclick="msToggleWorkSalItem('lt60', event)"><input type="checkbox" value="lt60"/> <span>&lt; &euro;60,000</span></div>
        <div class="ms-opt" onclick="msToggleWorkSalItem('60-80', event)"><input type="checkbox" value="60-80"/> <span>&euro;60,000 &ndash; &euro;80,000</span></div>
        <div class="ms-opt" onclick="msToggleWorkSalItem('80-100', event)"><input type="checkbox" value="80-100"/> <span>&euro;80,000 &ndash; &euro;100,000</span></div>
        <div class="ms-opt" onclick="msToggleWorkSalItem('100-120', event)"><input type="checkbox" value="100-120"/> <span>&euro;100,000 &ndash; &euro;120,000</span></div>
        <div class="ms-opt" onclick="msToggleWorkSalItem('gt120', event)"><input type="checkbox" value="gt120"/> <span>&gt; &euro;120,000</span></div>
      </div>
    </div>
  </div>

  <!-- STICKY LEVEL HEADER BAR -->
  <div class="work-lvbar" id="work-lvbar"></div>

  <!-- ROADMAP GRID -->
  <div class="work-rw" id="work-roadmap"></div>
</div>

<!-- ============================================================ -->
<!-- PANE 2: LEARNING ROADMAP (TECHNICAL SYSTEM)                   -->
<!-- ============================================================ -->
<div class="working-pane" id="pane-learn">
  <!-- INDEPENDENT TOOLBAR FOR LEARNING ROADMAP (Exact Row Format from My Work) -->
  <div class="toolbar">
    <button class="tb-btn" id="learn-btn-undo" onclick="undoLearning()" title="Undo Learning Roadmap change" disabled>&#x21B6; Undo</button>
    <button class="tb-btn" id="learn-btn-redo" onclick="redoLearning()" title="Redo Learning Roadmap change" disabled>&#x21B7; Redo</button>
    <button class="tb-btn success" id="btn-save-learn" onclick="saveLearningStatus(true)" title="Save to browser &amp; database simultaneously">&#x1F4BE; Save</button>
    <div class="tb-sep"></div>
    <button class="tb-btn success" id="learn-btn-add-col" onclick="addLearnCol()">＋ Add Column</button>
    <button class="tb-btn danger" id="learn-btn-del-col" onclick="openBatchDeleteLearnColsModal()" title="Select one or multiple columns to delete">− Delete Column</button>
    <div class="tb-sep"></div>
    <button class="tb-btn success" id="learn-btn-add-row" onclick="addLearnRow()">＋ Add Row</button>
    <button class="tb-btn danger" id="learn-btn-del-row" onclick="openBatchDeleteLearnRowsModal()" title="Select one or multiple rows to delete">− Delete Row</button>
    <div class="tb-sep"></div>
    <a href="roadmap_system.xlsx" download class="tb-btn success" style="text-decoration:none;display:inline-flex;align-items:center;gap:6px;" title="Export Excel database">&#x1F4E5; Export Excel (.xlsx)</a>
    <button type="button" onclick="downloadWorkingSqlFile()" class="tb-btn" style="display:inline-flex;align-items:center;gap:6px;" title="Download SQL schema &amp; inserts">&#x1F4BE; Download SQL</button>
  </div>

  <!-- STATS -->
  <div class="stats-bar" id="stats-bar">
    <div class="stat-card" id="stat-card-total" onclick="filterLearnCard('all')">
      <div class="stat-val" id="stat-total">0</div>
      <div class="stat-lbl">Total Proper Nouns</div>
    </div>
    <div class="stat-card" id="stat-card-done" onclick="filterLearnCard('done')">
      <div class="stat-val" id="stat-done" style="color: #4ade80;">0</div>
      <div class="stat-lbl">&#x2714; Mastered</div>
    </div>
    <div class="stat-card" id="stat-card-progress" onclick="filterLearnCard('progress')">
      <div class="stat-val" id="stat-progress" style="color: #fbbf24;">0</div>
      <div class="stat-lbl">&#x25F7; In Progress</div>
    </div>
    <div class="stat-card" id="stat-card-none" onclick="filterLearnCard('none')">
      <div class="stat-val" id="stat-none" style="color: #94a3b8;">0</div>
      <div class="stat-lbl">&#x25CB; To Learn</div>
    </div>
    <div class="stat-card" id="stat-card-linked" onclick="filterLearnCard('linked')">
      <div class="stat-val" id="stat-linked" style="color: #fb923c;">0</div>
      <div class="stat-lbl">&#x1F4BC; Linked to Work</div>
    </div>
  </div>

  <!-- TRACK PILLS -->
  <div class="track-filter-bar" id="track-filter-bar"></div>
  <!-- PROPORTION & SALARY FILTERS + CONTINUOUS COLOR SCALE LEGEND (ROADMAP) -->
  <div style="display:flex;gap:12px;align-items:center;margin:8px auto 14px;max-width:1200px;padding:0 20px;flex-wrap:wrap;justify-content:center;">
    <!-- Market Proportion Multi-Select -->
    <div class="ms-wrap" id="ms-learn-prop">
      <div class="filter-select-btn" onclick="toggleMsDropdown('ms-learn-prop')">
        <span class="ms-btn-text">All Proportions</span>
        <span class="ms-chevron">&#x25BC;</span>
      </div>
      <div class="ms-popup">
        <div class="ms-opt ms-opt-all" onclick="msToggleLearnPropAll()">
          <input type="checkbox" id="cb-all-learn-prop" checked/> <span>All Proportions</span>
        </div>
        <div class="ms-opt" onclick="msToggleLearnPropItem('high', event)"><input type="checkbox" value="high"/> <span>High Demand (&ge; 12%)</span></div>
        <div class="ms-opt" onclick="msToggleLearnPropItem('mid', event)"><input type="checkbox" value="mid"/> <span>Moderate Demand (6% - 12%)</span></div>
        <div class="ms-opt" onclick="msToggleLearnPropItem('low', event)"><input type="checkbox" value="low"/> <span>Emerging / Niche (&lt; 6%)</span></div>
      </div>
    </div>

    <!-- Salary Range Multi-Select -->
    <div class="ms-wrap" id="ms-learn-salary">
      <div class="filter-select-btn" onclick="toggleMsDropdown('ms-learn-salary')">
        <span class="ms-btn-text">All Salaries</span>
        <span class="ms-chevron">&#x25BC;</span>
      </div>
      <div class="ms-popup">
        <div class="ms-opt ms-opt-all" onclick="msToggleLearnSalAll()">
          <input type="checkbox" id="cb-all-learn-salary" checked/> <span>All Salaries</span>
        </div>
        <div class="ms-opt" onclick="msToggleLearnSalItem('lt60', event)"><input type="checkbox" value="lt60"/> <span>&lt; &euro;60,000</span></div>
        <div class="ms-opt" onclick="msToggleLearnSalItem('60-80', event)"><input type="checkbox" value="60-80"/> <span>&euro;60,000 &ndash; &euro;80,000</span></div>
        <div class="ms-opt" onclick="msToggleLearnSalItem('80-100', event)"><input type="checkbox" value="80-100"/> <span>&euro;80,000 &ndash; &euro;100,000</span></div>
        <div class="ms-opt" onclick="msToggleLearnSalItem('100-120', event)"><input type="checkbox" value="100-120"/> <span>&euro;100,000 &ndash; &euro;120,000</span></div>
        <div class="ms-opt" onclick="msToggleLearnSalItem('gt120', event)"><input type="checkbox" value="gt120"/> <span>&gt; &euro;120,000</span></div>
      </div>
    </div>

    <!-- CONTINUOUS COLOR SCALE LEGEND & INTERACTIVE FILTER (With Hover Post Preview) -->
    <div class="color-scale-legend" id="color-scale-legend-container" style="display:inline-flex;align-items:center;gap:8px;padding:4px 14px;background:var(--bg2);border:1px solid var(--bdr);border-radius:8px;font-size:11px;position:relative;user-select:none;">
      <span style="color:var(--ts);font-weight:700;font-size:10.5px;text-transform:uppercase;">Demand Scale:</span>
      <span style="color:#94a3b8;font-size:10px;">0 posts</span>
      <div id="color-scale-bar" onclick="onColorScaleClick(event)" onmousemove="onColorScaleHover(event)" onmouseleave="onColorScaleLeave()" style="position:relative;width:120px;height:12px;border-radius:99px;background:linear-gradient(90deg, rgb(15,23,42) 0%, rgb(29,78,216) 50%, rgb(14,165,233) 100%);border:1px solid rgba(255,255,255,0.25);box-shadow:0 0 10px rgba(14,165,233,0.35);cursor:pointer;" title="Move mouse to preview &bull; Click to filter">
        <!-- Floating Hover Tooltip -->
        <div id="color-scale-hover-tip" style="display:none;position:absolute;bottom:18px;transform:translateX(-50%);background:#0f172a;color:#38bdf8;border:1px solid rgba(56,189,248,0.5);font-size:10px;font-weight:800;padding:2px 6px;border-radius:4px;white-space:nowrap;box-shadow:0 2px 8px rgba(0,0,0,0.6);pointer-events:none;z-index:50;">0 positions</div>
        <!-- Needle Marker -->
        <div id="color-scale-marker" style="display:none;position:absolute;top:-4px;width:3px;height:20px;background:#fff;border-radius:2px;box-shadow:0 0 8px #fff;pointer-events:none;transform:translateX(-50%);"></div>
      </div>
      <span style="color:#38bdf8;font-weight:800;font-size:10px;" id="color-scale-max-label">30+ posts</span>
      <span id="color-scale-hover-val" style="color:#38bdf8;font-weight:700;font-size:11px;min-width:65px;display:none;"></span>
      <span id="color-scale-active-badge" style="display:none;align-items:center;gap:5px;background:rgba(56,189,248,0.18);border:1px solid rgba(56,189,248,0.5);color:#38bdf8;padding:2px 8px;border-radius:6px;font-weight:700;font-size:11px;">
        <span id="color-scale-badge-text">Target: 15 posts</span>
        <span onclick="clearColorScaleFilter(event)" style="cursor:pointer;color:#94a3b8;margin-left:3px;font-size:12px;font-weight:bold;" title="Clear color filter">&times;</span>
      </span>
    </div>
  </div>



  <!-- SEARCH BAR -->
  <div class="search-action-bar" style="margin-bottom: 12px;">
    <div class="search-wrapper" style="width: 100%;">
      <span class="search-icon">&#x1F50D;</span>
      <input type="text" class="search-input" id="search-input" placeholder="Search proper nouns, formulas, topics, concepts..." oninput="onSearchInput(event)"/>
    </div>
  </div>

  <!-- STICKY LEVEL BAR -->
  <div id="level-bar" style="display:grid;position:sticky;top:0;z-index:40;background:rgba(7,9,14,0.96);backdrop-filter:blur(14px);border-bottom:1px solid var(--bdr);padding:0 36px;min-width:1400px;"></div>

  <!-- MAIN CONCEPTS GRID -->
  <div class="grid-container" id="grid-container"></div>
</div>

<!-- ============================================================ -->
<!-- PANE 3: PROPER NOUN DETECTOR (Requirement 1)                  -->
<!-- ============================================================ -->
<div class="working-pane" id="pane-detector">
  <div class="detector-container">
    <div class="detector-input-card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
        <div>
          <h2 style="font-family:'Outfit',sans-serif;font-size:20px;font-weight:700;color:#fff;">Course &amp; Content Proper Noun Detector</h2>
          <p style="font-size:12.5px;color:var(--ts);margin-top:2px;">Fetch content directly from any website/syllabus URL, or paste course text to automatically detect matching proper nouns from all curriculum terms.</p>
        </div>
        <div style="display:flex;gap:8px;">
          <button class="top-nav-btn" onclick="loadDetectorSample()">&#x1F4DA; Load Sample Course</button>
          <button class="top-nav-btn danger" style="background:rgba(239,68,68,0.18);border:1px solid rgba(239,68,68,0.4);color:#fca5a5;" onclick="clearDetector()">&#x1F5D1;&#xFE0F; Clear</button>
        </div>
      </div>

      <!-- URL INPUT OPTION (Requirement 1) -->
      <div style="background:var(--bg2);border:1px solid var(--bdr);border-radius:10px;padding:12px;margin-top:12px;display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
        <span style="font-size:12px;font-weight:700;color:#93c5fd;white-space:nowrap;">&#x1F310; Web URL:</span>
        <input id="detector-url-input" class="dlg-input" style="flex:1;min-width:260px;" placeholder="Paste course website or syllabus URL (e.g. https://www.coursera.org/learn/data-analysis-with-python)..." onkeydown="if(event.key==='Enter')fetchAndDetectUrl()"/>
        <button id="btn-fetch-detect" class="top-nav-btn primary" onclick="fetchAndDetectUrl()">&#x1F310; Fetch Website &amp; Detect</button>
      </div>

      <!-- FILE UPLOAD OPTION (Requirement 1) -->
      <div style="background:var(--bg2);border:1px solid var(--bdr);border-radius:10px;padding:12px;margin-top:8px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;">
        <span style="font-size:12px;font-weight:700;color:#93c5fd;white-space:nowrap;">&#x1F4C1; Upload File:</span>
        <input type="file" id="detector-file-input" accept=".txt,.md,.pdf,.docx,.pptx,.csv,.json,.html" onchange="handleDetectorFileUpload(event)" style="display:none;" />
        <button class="top-nav-btn primary" onclick="document.getElementById('detector-file-input').click()">&#x1F4C1; Select Syllabus / Outline File</button>
        <span id="detector-file-name" style="font-size:12px;color:var(--ts);">Supports .pdf, .docx, .pptx, .txt, .md, .csv, .json, .html</span>
      </div>

      <div style="display:flex;align-items:center;margin:12px 0 6px;gap:12px;">
        <div style="flex:1;height:1px;background:var(--bdr);"></div>
        <span style="font-size:10.5px;font-weight:600;color:var(--ts);letter-spacing:0.06em;text-transform:uppercase;">or paste raw syllabus / course outline text below</span>
        <div style="flex:1;height:1px;background:var(--bdr);"></div>
      </div>

      <textarea id="detector-input" class="detector-textarea" placeholder="Paste course content or syllabus here (e.g. Topics: Ordinary Least Squares (OLS), Split Conformal Prediction, SQL Joins, B-Tree Indexing, Containerization with Docker, FastAPI, Attention Mechanisms, etc.)..."></textarea>
      <div style="display:flex;justify-content:flex-end;">
        <button class="top-nav-btn danger" style="padding:10px 18px;font-size:13.5px;background:rgba(239,68,68,0.18);border:1px solid rgba(239,68,68,0.4);color:#fca5a5;margin-right:8px;" onclick="clearDetector()">&#x1F5D1;&#xFE0F; Clear Input &amp; Results</button>
        <button class="top-nav-btn primary" style="padding:10px 24px;font-size:13.5px;" onclick="runProperNounDetection()">&#x26A1; Detect Curriculum Proper Nouns</button>
      </div>
    </div>

    <!-- DETECTOR RESULTS -->
    <div class="detector-results-card" id="detector-results-card" style="display:none;">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
        <h3 style="font-family:'Outfit',sans-serif;font-size:17px;font-weight:700;color:#93c5fd;">Detection Results</h3>
        <div class="detector-stats-row">
          <div class="detector-stat-box">
            <span style="font-size:18px;font-weight:800;color:#fff;" id="det-stat-total">0</span>
            <span style="font-size:10px;color:var(--ts);text-transform:uppercase;">Detected</span>
          </div>
          <div class="detector-stat-box">
            <span style="font-size:18px;font-weight:800;color:#4ade80;" id="det-stat-done">0</span>
            <span style="font-size:10px;color:var(--ts);text-transform:uppercase;">Mastered</span>
          </div>
          <div class="detector-stat-box">
            <span style="font-size:18px;font-weight:800;color:#fbbf24;" id="det-stat-prog">0</span>
            <span style="font-size:10px;color:var(--ts);text-transform:uppercase;">In Progress</span>
          </div>
          <div class="detector-stat-box">
            <span style="font-size:18px;font-weight:800;color:#94a3b8;" id="det-stat-none">0</span>
            <span style="font-size:10px;color:var(--ts);text-transform:uppercase;">To Learn</span>
          </div>
        </div>
      </div>

      <div style="overflow-x:auto;">
        <table class="detector-table">
          <thead>
            <tr>
              <th style="width:40px;">#</th>
              <th>Curriculum Proper Noun</th>
              <th>Track</th>
              <th>Level</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody id="detector-results-tbody"></tbody>
        </table>
      </div>
    </div>
  </div>
</div>

<!-- ============================================================ -->
<!-- DELETE MODALS (Requirement 3)                                -->
<!-- ============================================================ -->
<!-- Delete Columns Modal -->
<div class="dialog-overlay" id="batch-cols-modal">
  <div class="dialog-box">
    <h3 style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:700;color:#fff;">Delete Column</h3>
    <p style="font-size:12px;color:var(--ts);">Select one or multiple columns to delete from My Work:</p>
    <div id="batch-cols-list" style="display:flex;flex-direction:column;gap:6px;max-height:220px;overflow-y:auto;background:var(--bg);border:1px solid var(--bdr);border-radius:8px;padding:10px;"></div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;">
      <button class="top-nav-btn" onclick="toggleSelectAllCols()">Select / Deselect All</button>
      <div style="display:flex;gap:8px;">
        <button class="top-nav-btn" onclick="closeBatchDeleteColsModal()">Cancel</button>
        <button class="top-nav-btn danger" onclick="confirmBatchDeleteCols()">Delete Selected</button>
      </div>
    </div>
  </div>
</div>

<!-- Delete Rows Modal -->
<div class="dialog-overlay" id="batch-rows-modal">
  <div class="dialog-box">
    <h3 style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:700;color:#fff;">Delete Row</h3>
    <p style="font-size:12px;color:var(--ts);">Select one or multiple rows to delete from My Work:</p>
    <div id="batch-rows-list" style="display:flex;flex-direction:column;gap:6px;max-height:260px;overflow-y:auto;background:var(--bg);border:1px solid var(--bdr);border-radius:8px;padding:10px;"></div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;">
      <button class="top-nav-btn" onclick="toggleSelectAllRows()">Select / Deselect All</button>
      <div style="display:flex;gap:8px;">
        <button class="top-nav-btn" onclick="closeBatchDeleteRowsModal()">Cancel</button>
        <button class="top-nav-btn danger" onclick="confirmBatchDeleteRows()">Delete Selected</button>
      </div>
    </div>
  </div>
</div>
<!-- Delete Learning Columns Modal -->
<div class="dialog-overlay" id="batch-learn-cols-modal">
  <div class="dialog-box">
    <h3 style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:700;color:#fff;">Delete Column</h3>
    <p style="font-size:12px;color:var(--ts);">Select one or multiple columns to delete from Learning Roadmap:</p>
    <div id="batch-learn-cols-list" style="display:flex;flex-direction:column;gap:6px;max-height:220px;overflow-y:auto;background:var(--bg);border:1px solid var(--bdr);border-radius:8px;padding:10px;"></div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;">
      <button class="top-nav-btn" onclick="toggleSelectAllLearnCols()">Select / Deselect All</button>
      <div style="display:flex;gap:8px;">
        <button class="top-nav-btn" onclick="closeBatchDeleteLearnColsModal()">Cancel</button>
        <button class="top-nav-btn danger" onclick="confirmBatchDeleteLearnCols()">Delete Selected</button>
      </div>
    </div>
  </div>
</div>

<!-- Delete Learning Rows Modal -->
<div class="dialog-overlay" id="batch-learn-rows-modal">
  <div class="dialog-box">
    <h3 style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:700;color:#fff;">Delete Row</h3>
    <p style="font-size:12px;color:var(--ts);">Select one or multiple tracks/rows to delete from Learning Roadmap:</p>
    <div id="batch-learn-rows-list" style="display:flex;flex-direction:column;gap:6px;max-height:260px;overflow-y:auto;background:var(--bg);border:1px solid var(--bdr);border-radius:8px;padding:10px;"></div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;">
      <button class="top-nav-btn" onclick="toggleSelectAllLearnRows()">Select / Deselect All</button>
      <div style="display:flex;gap:8px;">
        <button class="top-nav-btn" onclick="closeBatchDeleteLearnRowsModal()">Cancel</button>
        <button class="top-nav-btn danger" onclick="confirmBatchDeleteLearnRows()">Delete Selected</button>
      </div>
    </div>
  </div>
</div>

<!-- ============================================================ -->
<!-- ADD PROPER NOUN TO WORK MODAL (Requirement 3)                -->
<!-- ============================================================ -->
<div class="dialog-overlay" id="add-work-link-modal" onclick="if(event.target===this)closeAddWorkLinkModal()">
  <div class="dialog-box" style="width:520px;max-width:92vw;">
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <h3 style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:700;color:#fff;">Add Proper Noun to My Work</h3>
      <button onclick="closeAddWorkLinkModal()" style="background:none;border:none;color:var(--ts);font-size:18px;cursor:pointer;padding:2px 6px;">&times;</button>
    </div>
    <p style="font-size:12px;color:var(--ts);margin-top:2px;">Select an existing block in My Work to link this term, or type to create a new work item.</p>
    
    <div id="add-work-concept-banner" style="margin:12px 0;background:rgba(59,130,246,0.1);border:1px solid rgba(59,130,246,0.3);border-radius:8px;padding:10px 14px;">
      <div style="font-size:13.5px;font-weight:700;color:#93c5fd;" id="add-work-concept-title">Concept Name</div>
      <div style="font-size:11px;color:var(--ts);margin-top:3px;" id="add-work-concept-meta">Track &bull; Level</div>
    </div>

    <!-- SELECTION DROPDOWN OF ALL MY WORK BLOCKS -->
    <div style="display:flex;flex-direction:column;gap:5px;margin-bottom:12px;">
      <label style="font-size:12px;font-weight:600;color:var(--ts);">1. Choose Existing Block in My Work:</label>
      <select id="add-work-existing-select" class="dlg-input" style="width:100%;" onchange="onAddWorkExistingSelectChanged()"></select>
    </div>

    <!-- EDITABLE WORK NAME (for new work or editing name) -->
    <div style="display:flex;flex-direction:column;gap:5px;margin-bottom:14px;">
      <label style="font-size:12px;font-weight:600;color:var(--ts);">2. Selected / New Work Block Name (Editable):</label>
      <input type="text" id="add-work-target-input" class="dlg-input" list="add-work-tasks-datalist" placeholder="Select above or type new task name..." oninput="onAddWorkTargetInputChanged()"/>
      <datalist id="add-work-tasks-datalist"></datalist>
      <div id="add-work-target-hint" style="font-size:11.5px;color:#4ade80;font-weight:600;display:none;margin-top:2px;"></div>
    </div>

    <!-- Fields shown only if creating a NEW work block -->
    <div id="add-work-new-fields" style="background:var(--bg);border:1px solid var(--bdr);border-radius:8px;padding:12px;margin-bottom:14px;display:none;flex-direction:column;gap:10px;">
      <div style="font-size:11px;font-weight:700;color:#fb923c;text-transform:uppercase;">New Work Task Location</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
        <div>
          <label style="font-size:11.5px;color:var(--ts);display:block;margin-bottom:3px;">Section &amp; Row:</label>
          <select id="add-work-new-row-select" class="dlg-input" style="width:100%;"></select>
        </div>
        <div>
          <label style="font-size:11.5px;color:var(--ts);display:block;margin-bottom:3px;">Level / Column:</label>
          <select id="add-work-new-level-select" class="dlg-input" style="width:100%;"></select>
        </div>
      </div>
      <div>
        <label style="font-size:11.5px;color:var(--ts);display:block;margin-bottom:3px;">Block Type:</label>
        <select id="add-work-new-type-select" class="dlg-input" style="width:100%;">
          <option value="proj">&#x1F680; Personal Project</option>
          <option value="deployment_product">&#x1F6E0;&#xFE0F; Deployment Product</option>
          <option value="sales_product">&#x1F4B0; Sales Product</option>
          <option value="competition">&#x1F3C6; Competition</option>
          <option value="prof_exp">&#x1F4BC; Professional Experience</option>
          <option value="edu">&#x1F3EB; Education</option>
          <option value="cert">&#x1F393; Course / Certification</option>
          <option value="paper">&#x1F4C4; Paper Study</option>
          <option value="other">&#x1F4D6; Resource</option>
        </select>
      </div>
    </div>

    <div style="display:flex;justify-content:flex-end;gap:10px;">
      <button class="top-nav-btn" onclick="closeAddWorkLinkModal()">Cancel</button>
      <button class="top-nav-btn primary" id="btn-confirm-add-work" onclick="confirmAddWorkLink()">Confirm &amp; Add</button>
    </div>
  </div>
</div>

<!-- ============================================================ -->
<!-- EDIT BLOCK MODAL (MY WORK - Requirement 3 & 5 & 7)           -->
<!-- ============================================================ -->
<div class="dialog-overlay" id="work-dlg">
  <div class="dialog-box">
    <h3 id="work-dlg-title" style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:700;color:#fff;">Edit Block</h3>
    
    <div>
      <label style="display:block;margin-bottom:5px;font-size:11.5px;font-weight:600;color:var(--ts);text-transform:uppercase;">Block Text</label>
      <input id="work-dlg-text" class="dlg-input" placeholder="e.g. Statistics in Violin Learning"/>
    </div>

    <div>
      <label style="display:block;margin-bottom:5px;font-size:11.5px;font-weight:600;color:var(--ts);text-transform:uppercase;">Type</label>
      <select id="work-dlg-type" class="dlg-input">
        <option value="proj">&#x1F680; Personal Project</option>
        <option value="deployment_product">&#x1F6E0;&#xFE0F; Deployment Product</option>
        <option value="sales_product">&#x1F4B0; Sales Product</option>
        <option value="competition">&#x1F3C6; Competition</option>
        <option value="prof_exp">&#x1F4BC; Professional Experience</option>
        <option value="edu">&#x1F3EB; Education</option>
        <option value="cert">&#x1F393; Certification / Course</option>
        <option value="paper">&#x1F4C4; Paper Study</option>
        <option value="other">&#x1F4D6; Resource</option>
      </select>
    </div>

    <!-- PROPER NOUN SELECTION CONTAINER -->
    <div style="background:var(--bg);border:1px solid var(--bdr);border-radius:10px;padding:12px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <span style="font-size:12px;font-weight:700;color:#93c5fd;">&#x1F52C; Related Proper Nouns (Learning System)</span>
        <div style="display:flex;gap:8px;align-items:center;">
          <button type="button" class="top-nav-btn" style="padding:2px 8px;font-size:10.5px;" onclick="selectAllFilteredConcepts()" title="Select all filtered proper nouns">Select All</button>
          <span id="work-dlg-concept-count" style="font-size:11px;font-weight:600;color:var(--ts);">0 selected</span>
        </div>
      </div>

      <div style="display:grid;grid-template-columns: 1fr 1fr 1fr;gap:8px;margin-bottom:8px;">
        <div>
          <label style="font-size:10px;font-weight:600;color:var(--ts);text-transform:uppercase;">Subject</label>
          <select id="work-dlg-subject" class="dlg-input" style="padding:6px 8px;font-size:11.5px;" onchange="renderConceptCheckboxes()">
            <option value="all">All Subjects (All Tracks)</option>
          </select>
        </div>
        <div>
          <label style="font-size:10px;font-weight:600;color:var(--ts);text-transform:uppercase;">Level</label>
          <select id="work-dlg-level" class="dlg-input" style="padding:6px 8px;font-size:11.5px;" onchange="renderConceptCheckboxes()">
            <option value="all">All Levels (L1-L5)</option>
            <option value="L1">Level 1</option>
            <option value="L2">Level 2</option>
            <option value="L3">Level 3</option>
            <option value="L4">Level 4</option>
            <option value="L5">Level 5</option>
          </select>
        </div>
        <div>
          <label style="font-size:10px;font-weight:600;color:var(--ts);text-transform:uppercase;">Selection</label>
          <select id="work-dlg-selection" class="dlg-input" style="padding:6px 8px;font-size:11.5px;color:#38bdf8;font-weight:600;" onchange="renderConceptCheckboxes()">
            <option value="all">All Concepts</option>
            <option value="selected">&#x2705; Selected Only</option>
            <option value="unselected">&#x25CB; Unselected Only</option>
          </select>
        </div>
      </div>

      <div style="margin-bottom:8px;">
        <input id="work-dlg-search" class="dlg-input" style="padding:6px 10px;font-size:11.5px;" placeholder="&#x1F50D; Filter proper nouns..." oninput="renderConceptCheckboxes()"/>
      </div>

      <!-- Scrollable Multi-select list -->
      <div id="work-dlg-concept-list" style="max-height:150px;overflow-y:auto;background:var(--bg2);border:1px solid var(--bdr);border-radius:6px;padding:6px;display:flex;flex-direction:column;gap:4px;"></div>

      <!-- Selected Chips Display -->
      <div style="margin-top:10px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
          <span style="font-size:10.5px;font-weight:600;color:var(--ts);">Selected Proper Nouns:</span>
          <button type="button" class="top-nav-btn danger" style="padding:2px 8px;font-size:10.5px;" onclick="deleteAllSelectedConcepts()" title="Remove all selected proper nouns">Delete All</button>
        </div>
        <div id="work-dlg-chips" style="display:flex;flex-wrap:wrap;gap:5px;max-height:80px;overflow-y:auto;"></div>
      </div>
    </div>

    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:6px;">
      <button class="top-nav-btn" onclick="closeWorkDlg()">Cancel</button>
      <button class="top-nav-btn primary" id="work-dlg-confirm-btn" onclick="confirmWorkDlg()">Save</button>
    </div>
  </div>
</div>

<!-- ============================================================ -->
<!-- CONCEPT DEEP DIVE MODAL (WITH LANDMARK PAPERS - Req 6)       -->
<!-- ============================================================ -->
<div class="modal-overlay" id="modal-overlay" onclick="onModalBackdropClick(event)">
  <div class="modal-dialog">
    <div class="modal-header">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;">
        <h2 id="modal-title" style="font-family:'Outfit',sans-serif;font-size:24px;font-weight:800;color:#fff;">Concept</h2>
        <button onclick="closeConceptModal()" style="background:none;border:none;color:var(--ts);font-size:20px;cursor:pointer;">&times;</button>
      </div>
      <div id="modal-meta-row" style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
        <span id="modal-cat-badge" class="nav-pill" style="background:rgba(96,165,250,0.15);color:#93c5fd;font-weight:600;font-size:11px;padding:3px 10px;border-radius:99px;">Track</span>
        <span id="modal-level-badge" class="nav-pill" style="background:rgba(167,139,250,0.15);color:#c4b5fd;font-weight:600;font-size:11px;padding:3px 10px;border-radius:99px;">Level</span>
        <button id="modal-status-btn" class="nav-pill" onclick="toggleConceptModalStatus()" style="cursor:pointer;border:1px solid rgba(255,255,255,0.2);font-weight:600;font-size:11px;padding:3px 10px;border-radius:99px;">Status</button>
      </div>
    </div>
    <div class="modal-body" id="modal-view-body">
      <!-- SECTION: MARKET DEMAND (Requirement 4) -->
      <div class="concept-section" id="modal-market-section" style="border:1px solid rgba(56,189,248,0.35);background:rgba(56,189,248,0.04);border-radius:10px;margin-bottom:12px;"></div>

      <!-- SECTION: LANDMARK PAPERS (Requirement 6) -->
      <div class="concept-section" id="modal-papers-section" style="border:1px solid rgba(96,165,250,0.4);background:rgba(96,165,250,0.04);">
        <div class="cs-header" style="color:#93c5fd;">&#x1F4C4; Grounding Literature &amp; Landmark Papers</div>
        <div class="cs-content" id="modal-papers-content"></div>
      </div>

      <!-- SECTION: LINKED MY WORK (Requirement 3) -->
      <div class="concept-section" id="modal-work-section" style="border:1px solid rgba(249,115,22,0.4);background:rgba(249,115,22,0.04);">
        <div class="cs-header" style="color:#fb923c;">&#x1F4BC; Related My Work Tasks &amp; Projects</div>
        <div class="cs-content" id="modal-work-content"></div>
      </div>

      <!-- SECTION: PREREQUISITES -->
      <div class="concept-section">
        <div class="cs-header">&#x1F517; Upstream Prerequisites</div>
        <div class="cs-content" id="modal-prereq-content"></div>
      </div>

      <!-- SECTION: DEFINITION & FORMULAS -->
      <div class="concept-section" id="modal-def-section">
        <div class="cs-header">&#x1F4D6; Conceptual Definition &amp; Formula</div>
        <div class="cs-content" id="modal-def-content"></div>
      </div>

      <!-- SECTION: BACKGROUND & ORIGIN -->
      <div class="concept-section" id="modal-bg-section">
        <div class="cs-header">&#x1F4DA; Theoretical Background &amp; Literature</div>
        <div class="cs-content" id="modal-bg-content"></div>
      </div>

      <!-- SECTION: PRACTICAL EXAMPLE & CODE -->
      <div class="concept-section">
        <div class="cs-header">&#x1F4BB; Practical Implementation &amp; Code Example</div>
        <div class="cs-content" id="modal-example-content"></div>
      </div>

      <!-- SECTION: EXTENDED CONCEPTS -->
      <div class="concept-section">
        <div class="cs-header">&#x1F680; Downstream Concepts Enabled</div>
        <div class="cs-content" id="modal-ext-content"></div>
      </div>
    </div>
  </div>
</div>

<script>
// ============================================================
// DATA SOURCES & STORAGE KEYS
// ============================================================
const DEFAULT_DATABASE = __DATABASE_PLACEHOLDER__;
const DEFAULT_WORK_DATA = __WORK_DATA_PLACEHOLDER__;
const RAW_BASELINE_POSITIONS = __BASELINE_POSITIONS_PLACEHOLDER__;

// Dynamic Market Demand Engine linked with Information System (with high-performance cache & auto-sync)
let _cachedDemandData = null;
let _lastPositionsRaw = '';

function _mergePositionsDeltaV3(baseArr, deltaObj) {
  const base = Array.isArray(baseArr) ? baseArr.map(p => Object.assign({}, p)) : [];
  if (!deltaObj || typeof deltaObj !== 'object') return base;
  const byId = new Map(base.map((p, i) => [p.pos_id, i]));
  if (Array.isArray(deltaObj.updated)) {
    deltaObj.updated.forEach(u => {
      if (u && u.pos_id && byId.has(u.pos_id)) {
        Object.assign(base[byId.get(u.pos_id)], u);
      }
    });
  } else if (deltaObj.updated && typeof deltaObj.updated === 'object') {
    Object.entries(deltaObj.updated).forEach(([pid, u]) => {
      if (u && byId.has(pid)) {
        Object.assign(base[byId.get(pid)], u);
      }
    });
  }
  if (Array.isArray(deltaObj.added)) {
    deltaObj.added.forEach(a => {
      if (a && a.pos_id && !byId.has(a.pos_id)) {
        byId.set(a.pos_id, base.length);
        base.push(a);
      }
    });
  }
  return base;
}

const WS_STORAGE_KEY_POS = 'DS_INFO_POSITIONS_V4';
const WS_STORAGE_KEY_POS_DELTA = 'DS_INFO_POSITIONS_DELTA_V4';
const WS_SYNC_SERVER_BASE = 'http://127.0.0.1:8765';

function getMarketDemandData(forceRefresh) {
  let positions = [];
  const baseLen = (typeof RAW_BASELINE_POSITIONS !== 'undefined' && Array.isArray(RAW_BASELINE_POSITIONS)) ? RAW_BASELINE_POSITIONS.length : 0;
  try {
    if (window._IDB_POSITIONS_CACHE && Array.isArray(window._IDB_POSITIONS_CACHE) && window._IDB_POSITIONS_CACHE.length >= baseLen) {
      positions = window._IDB_POSITIONS_CACHE;
    } else {
      const savedDelta = localStorage.getItem(WS_STORAGE_KEY_POS_DELTA);
      const saved = localStorage.getItem(WS_STORAGE_KEY_POS);
      const sig = savedDelta || saved || '';
      if (sig && !forceRefresh && _cachedDemandData && _lastPositionsRaw === sig) {
        return _cachedDemandData;
      }
      if (savedDelta) {
        const dObj = JSON.parse(savedDelta);
        positions = _mergePositionsDeltaV3(RAW_BASELINE_POSITIONS, dObj);
        _lastPositionsRaw = savedDelta;
      } else if (saved) {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed) && parsed.length >= baseLen) {
          positions = parsed;
          _lastPositionsRaw = saved;
        }
      }
    }
  } catch (e) {
    console.warn("Could not read DS_INFO_POSITIONS_V4:", e);
  }

  if (positions.length === 0 && typeof RAW_BASELINE_POSITIONS !== 'undefined' && Array.isArray(RAW_BASELINE_POSITIONS)) {
    positions = RAW_BASELINE_POSITIONS;
  }

  const totalPositions = positions.length || 100;
  const demandMap = {};

  positions.forEach(pos => {
    const sal = Number(pos.salary) || 85000;
    (pos.skills || []).forEach(sk => {
      const pn = (sk.proper_noun || sk.name || sk['Proper Nouns'] || '').trim();
      if (!pn) return;
      const key = pn.toLowerCase();
      if (!demandMap[key]) {
        demandMap[key] = { posts: 0, totalSalary: 0, avgSalary: 0, proportion: 0 };
      }
      demandMap[key].posts += 1;
      demandMap[key].totalSalary += sal;
    });
  });

  for (const k in demandMap) {
    demandMap[k].avgSalary = Math.round(demandMap[k].totalSalary / demandMap[k].posts);
    demandMap[k].proportion = +(demandMap[k].posts / totalPositions * 100).toFixed(1);
  }

  _cachedDemandData = { demandMap, totalPositions, positionsList: positions };
  return _cachedDemandData;
}

function getConceptMarketDemand(name, conceptId) {
  if (!name && !conceptId) return { posts: 0, proportion: 0, avgSalary: 85000 };
  const { demandMap, totalPositions } = getMarketDemandData();
  
  const rawKey = (name || '').trim().toLowerCase();
  const idKey = (conceptId || '').trim().toLowerCase();
  const coreKey = rawKey.split('(')[0].trim();

  // Also resolve canonical name from conceptId if available
  let canonName = '';
  if (conceptId && DATABASE && DATABASE.concepts) {
    const cObj = DATABASE.concepts.find(c => c.id === conceptId);
    if (cObj && cObj.name) canonName = cObj.name.trim().toLowerCase();
  }
  const canonCore = canonName ? canonName.split('(')[0].trim() : '';

  // 1. Direct key match
  if (rawKey && demandMap[rawKey]) return demandMap[rawKey];
  if (canonName && demandMap[canonName]) return demandMap[canonName];
  if (coreKey && demandMap[coreKey]) return demandMap[coreKey];
  if (canonCore && demandMap[canonCore]) return demandMap[canonCore];

  // 2. Normalize and check mappings
  for (const [k, v] of Object.entries(demandMap)) {
    const kCore = k.split('(')[0].trim();
    if (rawKey && (k === rawKey || k.includes(rawKey) || rawKey.includes(k))) return v;
    if (canonName && (k === canonName || k.includes(canonName) || canonName.includes(k))) return v;
    if (coreKey && (kCore === coreKey || kCore.includes(coreKey) || coreKey.includes(kCore))) return v;
    if (canonCore && (kCore === canonCore || kCore.includes(canonCore) || canonCore.includes(kCore))) return v;
    
    // Fuzzy matching for "data cleaning & type enforcer" vs "data cleaning & type enforcement"
    if (rawKey && rawKey.startsWith('data cleaning') && k.startsWith('data cleaning')) return v;
    if (canonName && canonName.startsWith('data cleaning') && k.startsWith('data cleaning')) return v;
    if (idKey && (k.includes(idKey) || idKey.includes(k))) return v;
  }

  // 3. Fallback to static lookup if available
  if (typeof MARKET_DEMAND_LOOKUP !== 'undefined') {
    if (rawKey && MARKET_DEMAND_LOOKUP[rawKey]) return MARKET_DEMAND_LOOKUP[rawKey];
    if (canonName && MARKET_DEMAND_LOOKUP[canonName]) return MARKET_DEMAND_LOOKUP[canonName];
    if (coreKey && MARKET_DEMAND_LOOKUP[coreKey]) return MARKET_DEMAND_LOOKUP[coreKey];
    if (canonCore && MARKET_DEMAND_LOOKUP[canonCore]) return MARKET_DEMAND_LOOKUP[canonCore];
    for (const [k, v] of Object.entries(MARKET_DEMAND_LOOKUP)) {
      if (rawKey && (k.includes(rawKey) || rawKey.includes(k))) return v;
      if (canonName && (k.includes(canonName) || canonName.includes(k))) return v;
      if (rawKey && rawKey.startsWith('data cleaning') && k.startsWith('data cleaning')) return v;
    }
  }

  return { posts: 0, proportion: 0, avgSalary: 85000 };
}

function updateOpenModalMarketSection() {
  if (!_currentModalCid) return;
  const concept = getConceptById(_currentModalCid);
  if (!concept) return;
  const marketSec = document.getElementById('modal-market-section');
  if (!marketSec) return;
  const marketDemand = getConceptMarketDemand(concept.name, _currentModalCid);
  marketSec.innerHTML = `
    <div class="cs-header" style="color:#38bdf8;display:flex;justify-content:space-between;align-items:center;">
      <span>&#x1F4CA; ATS Market Intelligence &amp; Job Demand</span>
      <span style="font-size:11px;font-weight:600;color:var(--ts);">Live Synchronized</span>
    </div>
    <div class="cs-content" style="display:flex;gap:16px;flex-wrap:wrap;padding:12px 14px;background:rgba(56,189,248,0.06);border-radius:8px;">
      <div style="flex:1;min-width:140px;">
        <div style="font-size:10px;font-weight:700;color:var(--ts);text-transform:uppercase;">ATS Job Posts</div>
        <div style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:800;color:#fff;margin-top:2px;">${marketDemand.posts} positions</div>
      </div>
      <div style="flex:1;min-width:140px;">
        <div style="font-size:10px;font-weight:700;color:var(--ts);text-transform:uppercase;">Market Proportion</div>
        <div style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:800;color:#38bdf8;margin-top:2px;">${marketDemand.proportion}% of all jobs</div>
      </div>
      <div style="flex:1;min-width:140px;">
        <div style="font-size:10px;font-weight:700;color:var(--ts);text-transform:uppercase;">Benchmark Median Salary</div>
        <div style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:800;color:#4ade80;margin-top:2px;">&euro;${marketDemand.avgSalary.toLocaleString()} / year</div>
      </div>
    </div>
  `;
}

// Auto-sync when Information System updates positions in disk server / IndexedDB / localStorage
async function hydrateMarketPositionsFromSources() {
  const baseLen = (typeof RAW_BASELINE_POSITIONS !== 'undefined' && Array.isArray(RAW_BASELINE_POSITIONS)) ? RAW_BASELINE_POSITIONS.length : 0;
  let fresh = null;
  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 1200);
    const resp = await fetch(`${WS_SYNC_SERVER_BASE}/api/positions`, { signal: controller.signal });
    clearTimeout(timer);
    if (resp.ok) {
      const data = await resp.json();
      if (data && Array.isArray(data.positions) && data.positions.length >= baseLen) {
        fresh = data.positions;
      }
    }
  } catch (e) {}
  if (!fresh) {
    try {
      const idbPos = await idbGet(WS_STORAGE_KEY_POS);
      if (Array.isArray(idbPos) && idbPos.length >= baseLen) {
        fresh = idbPos;
      }
    } catch (e) {}
  }
  if (fresh) {
    window._IDB_POSITIONS_CACHE = fresh;
  }
  syncLatestMarketPositions();
}

function syncLatestMarketPositions() {
  getMarketDemandData(true); // Invalidate and refresh cache with new ATS data
  if (typeof renderGrid === 'function') renderGrid();
  if (typeof renderWorkRoadmap === 'function') renderWorkRoadmap();
  if (typeof updateStats === 'function') updateStats();
  if (typeof updateOpenModalMarketSection === 'function') updateOpenModalMarketSection();
}

window.addEventListener('storage', (e) => {
  if (e.key === WS_STORAGE_KEY_POS || e.key === WS_STORAGE_KEY_POS_DELTA) {
    window._IDB_POSITIONS_CACHE = null;
    hydrateMarketPositionsFromSources();
  }
});

window.addEventListener('focus', () => {
  hydrateMarketPositionsFromSources();
});

// ============================================================
// SHARED INDEXEDDB & CROSS-SYSTEM REAL-TIME SYNC ENGINE
// ============================================================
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

function broadcastSystemEvent(type, extra = {}) {
  try {
    if (typeof BroadcastChannel !== 'undefined') {
      const bc = new BroadcastChannel('DS_SYSTEM_SYNC');
      bc.postMessage({ type, ts: Date.now(), ...extra });
      bc.close();
    }
  } catch (e) {}
}

function buildCompactWorkSyncPayload() {
  const blocks = [];
  if (S_WORK && S_WORK.sections) {
    for (const sec of S_WORK.sections) {
      for (const row of sec.rows || []) {
        const rowLabel = ((row.col1 || '') + ' ' + (row.col2 || '')).trim();
        for (let li = 0; li < (row.cells || []).length; li++) {
          const lvlCode = (S_WORK.levels && S_WORK.levels[li]) || ('L' + (li + 1));
          for (const b of (row.cells[li] || [])) {
            blocks.push({
              id: b.id,
              x: b.x || '',
              t: b.t || 'other',
              s: b.s || 'none',
              rowId: row.id || '',
              rowLabel,
              levelCode: lvlCode,
              linkedConcepts: b.linkedConcepts || []
            });
          }
        }
      }
    }
  }
  return blocks;
}

function syncWorkingSummaryToSharedStorage() {
  try { localStorage.setItem('DS_LEARN_STATUSES_SYNC', JSON.stringify(STATUSES || {})); } catch (e) {}
  try { localStorage.setItem('DS_WORK_SYNC_V1', JSON.stringify(buildCompactWorkSyncPayload())); } catch (e) {}
  idbSet('DS_LEARN_STATUSES_SYNC', STATUSES || {});
  idbSet('DS_WORK_SYNC_V1', buildCompactWorkSyncPayload());
  idbSet('DS_WORKING_WORK_FULL', S_WORK);
}

// BroadcastChannel real-time tab-to-tab sync
try {
  if (typeof BroadcastChannel !== 'undefined') {
    const bc = new BroadcastChannel('DS_SYSTEM_SYNC');
    bc.onmessage = async (ev) => {
      if (!ev.data) return;
      if (ev.data.type === 'POSITIONS_UPDATED' || ev.data.type === 'POSITIONS_SYNC') {
        await hydrateMarketPositionsFromSources();
      } else if (ev.data.type === 'LEARN_STATUS_UPDATED') {
        try {
          const rawSt = localStorage.getItem(LEARN_STATUS_KEY) || localStorage.getItem('DS_LEARN_STATUSES_SYNC');
          const idbSt = await idbGet('DS_LEARN_STATUSES_SYNC');
          const merged = idbSt || (rawSt ? JSON.parse(rawSt) : null);
          if (merged && typeof merged === 'object') {
            STATUSES = merged;
            try { localStorage.setItem(LEARN_STATUS_KEY, JSON.stringify(STATUSES)); } catch(e){}
            if (typeof renderGrid === 'function') renderGrid();
            if (typeof updateStats === 'function') updateStats();
          }
        } catch(e) {}
      }
    };
  }
} catch(e) {}

// Override getMarketDemandData read priority to include IndexedDB hydrated cache
window._IDB_POSITIONS_CACHE = null;

// High-frequency polling (every 900ms) to ensure file:// tabs sync seamlessly without manual reload
setInterval(() => {
  try {
    const raw = localStorage.getItem(WS_STORAGE_KEY_POS_DELTA) || localStorage.getItem(WS_STORAGE_KEY_POS);
    if (raw && raw !== _lastPositionsRaw) {
      window._IDB_POSITIONS_CACHE = null;
      syncLatestMarketPositions();
    }
    const extStRaw = localStorage.getItem('DS_LEARN_STATUSES_SYNC');
    if (extStRaw && extStRaw !== window._lastExtStatusRaw) {
      window._lastExtStatusRaw = extStRaw;
      const extSt = JSON.parse(extStRaw);
      if (extSt && typeof extSt === 'object') {
        let changed = false;
        for (const k of Object.keys(extSt)) {
          if (STATUSES[k] !== extSt[k]) { STATUSES[k] = extSt[k]; changed = true; }
        }
        if (changed) {
          try { localStorage.setItem(LEARN_STATUS_KEY, JSON.stringify(STATUSES)); } catch(e){}
          if (typeof renderGrid === 'function') renderGrid();
          if (typeof updateStats === 'function') updateStats();
        }
      }
    }
  } catch(e) {}
}, 900);




// ============================================================
// MARKET DEMAND BENCHMARKS (120 ATS Positions Intelligence)
// ============================================================
const MARKET_DEMAND_LOOKUP = {"kto (kahneman-tversky optimization)": {"posts": 3, "proportion": 2.5, "avgSalary": 98000}, "temporal fusion transformer (tft)": {"posts": 2, "proportion": 1.7, "avgSalary": 103000}, "memory-augmented generation": {"posts": 7, "proportion": 5.8, "avgSalary": 99143}, "token compression & context compaction algorithms": {"posts": 10, "proportion": 8.3, "avgSalary": 87600}, "common table expressions (ctes) & recursive ctes": {"posts": 8, "proportion": 6.7, "avgSalary": 76875}, "support vector machines (svm & kernel trick)": {"posts": 2, "proportion": 1.7, "avgSalary": 86000}, "data cleaning & type enforcement (imputation, zero-filling invariant vectors, string normalization)": {"posts": 21, "proportion": 17.5, "avgSalary": 84000}, "native function calling & multi-hop code interpreter": {"posts": 10, "proportion": 8.3, "avgSalary": 100100}, "tool execution sandboxes (dockerized code execution, isolated virtual environments)": {"posts": 8, "proportion": 6.7, "avgSalary": 94750}, "managed container platforms (aws ecs, google cloud run)": {"posts": 15, "proportion": 12.5, "avgSalary": 100333}, "serverless function compute (aws lambda, google cloud functions, event triggers)": {"posts": 9, "proportion": 7.5, "avgSalary": 91000}, "infrastructure-as-code (iac) (terraform state management, hcl modules)": {"posts": 11, "proportion": 9.2, "avgSalary": 97545}, "git version control & branching strategies (commit hygiene, merge, rebase, pr workflows)": {"posts": 12, "proportion": 10.0, "avgSalary": 88917}, "data clutter reduction & storytelling with data principles (data-to-ink ratio, gestalt principles)": {"posts": 12, "proportion": 10.0, "avgSalary": 91833}, "distributed hash table (dht) & consistent hashing": {"posts": 4, "proportion": 3.3, "avgSalary": 90250}, "having vs. where filtering": {"posts": 9, "proportion": 7.5, "avgSalary": 82222}, "select, where & logical filtering (and, or, not, in, between)": {"posts": 8, "proportion": 6.7, "avgSalary": 88500}, "hybrid neural retrieval": {"posts": 7, "proportion": 5.8, "avgSalary": 94714}, "window framing (rows / range between preceding and following)": {"posts": 8, "proportion": 6.7, "avgSalary": 79375}, "restful api design & routing (fastapi / flask, path/query parameters, middleware)": {"posts": 11, "proportion": 9.2, "avgSalary": 100727}, "score-based generative sdes (itô calculus & stochastic differential equations)": {"posts": 2, "proportion": 1.7, "avgSalary": 100000}, "causal inference": {"posts": 3, "proportion": 2.5, "avgSalary": 95667}, "unit testing, assertions & mocking frameworks (pytest, unittest.mock)": {"posts": 13, "proportion": 10.8, "avgSalary": 93385}, "functional programming primitives (lambdas, map/filter/reduce, list comprehensions, generators/iterators)": {"posts": 10, "proportion": 8.3, "avgSalary": 91000}, "basic exploratory chart types (bar, line, scatter plot, histogram, boxplot)": {"posts": 15, "proportion": 12.5, "avgSalary": 84133}, "tree ensemble methods": {"posts": 3, "proportion": 2.5, "avgSalary": 83000}, "model-agnostic api abstraction layers (unified client interfaces across claude, gpt, deepseek, local models)": {"posts": 13, "proportion": 10.8, "avgSalary": 98000}, "container orchestration (kubernetes pods, deployments, services, ingress controllers)": {"posts": 14, "proportion": 11.7, "avgSalary": 91143}, "containerization fundamentals (dockerfiles, multi-stage builds, container registries)": {"posts": 14, "proportion": 11.7, "avgSalary": 88214}, "feature stores (feast, hopsworks)": {"posts": 15, "proportion": 12.5, "avgSalary": 90933}, "basic ddl & dml (create, alter, insert, update, delete)": {"posts": 11, "proportion": 9.2, "avgSalary": 85000}, "virtual environments & dependency pinning (venv, poetry, pyproject.toml)": {"posts": 4, "proportion": 3.3, "avgSalary": 95000}, "tabular scoring pipeline": {"posts": 3, "proportion": 2.5, "avgSalary": 96000}, "visual coordinate grounding & computer use api": {"posts": 5, "proportion": 4.2, "avgSalary": 103200}, "dynamic stopping criteria & early-exit convergence checks": {"posts": 5, "proportion": 4.2, "avgSalary": 98600}, "fp8 mixed-precision distributed training pipelines": {"posts": 2, "proportion": 1.7, "avgSalary": 117500}, "high-availability distributed systems design (multi-az, multi-region replication, failover)": {"posts": 3, "proportion": 2.5, "avgSalary": 98667}, "state graphs, nodes, channels & conditional routing edges": {"posts": 1, "proportion": 0.8, "avgSalary": 113000}, "file i/o & character encodings (utf-8, text/binary streams, defensive path fallbacks)": {"posts": 11, "proportion": 9.2, "avgSalary": 83818}, "file & object storage layouts (hierarchical folder naming, parquet vs. csv partitioning)": {"posts": 9, "proportion": 7.5, "avgSalary": 77111}, "web app state management & caching decorators (@st.cache_data, session state)": {"posts": 8, "proportion": 6.7, "avgSalary": 69750}, "b-tree / b+ tree primary indexing": {"posts": 14, "proportion": 11.7, "avgSalary": 81214}, "offset & value analytic functions (lead(), lag(), first_value())": {"posts": 8, "proportion": 6.7, "avgSalary": 82000}, "cosine similarity": {"posts": 1, "proportion": 0.8, "avgSalary": 60000}, "core in-memory data structures (lists/arrays, dictionaries/hash maps, sets, tuples)": {"posts": 9, "proportion": 7.5, "avgSalary": 79889}, "control flow structures (conditionals if-else, loops for, while)": {"posts": 18, "proportion": 15.0, "avgSalary": 85000}, "business intelligence canvas tools (power bi, tableau, finebi, finereport)": {"posts": 16, "proportion": 13.3, "avgSalary": 75438}, "visual perception & cognitive channels (position, length, angle, area, color hue/saturation)": {"posts": 16, "proportion": 13.3, "avgSalary": 78125}, "metadata indexing": {"posts": 10, "proportion": 8.3, "avgSalary": 64800}, "markov decision processes (mdps)": {"posts": 2, "proportion": 1.7, "avgSalary": 75500}, "regression discontinuity design (rdd)": {"posts": 2, "proportion": 1.7, "avgSalary": 79000}, "exchangeability assumption & permutation invariance": {"posts": 2, "proportion": 1.7, "avgSalary": 80000}, "monte carlo sampling & empirical distributions (prerequisite for l4 & l5 search)": {"posts": 5, "proportion": 4.2, "avgSalary": 81400}, "cross-validation split": {"posts": 7, "proportion": 5.8, "avgSalary": 93714}, "application load balancers (albs) & reverse proxies (ssl/tls termination)": {"posts": 8, "proportion": 6.7, "avgSalary": 88375}, "variable scoping & primitive data types (integers, floats, strings, booleans)": {"posts": 15, "proportion": 12.5, "avgSalary": 81933}, "relational model & relational algebra (selection, projection, join)": {"posts": 6, "proportion": 5.0, "avgSalary": 75167}, "distributed compute abstraction (mapreduce / apache spark rdds & dataframes)": {"posts": 10, "proportion": 8.3, "avgSalary": 85000}, "cap theorem & pacelc theorem": {"posts": 4, "proportion": 3.3, "avgSalary": 93750}, "crud": {"posts": 10, "proportion": 8.3, "avgSalary": 84300}, "embedding layers (word2vec / glove)": {"posts": 2, "proportion": 1.7, "avgSalary": 74500}, "state-space model (ssm)": {"posts": 2, "proportion": 1.7, "avgSalary": 79000}, "grid layouts & visual hierarchy systems (card components, responsive breakpoints)": {"posts": 10, "proportion": 8.3, "avgSalary": 72200}, "dynamic grammar-of-graphics compilation (llm-generated vega-lite & plotly schema payloads)": {"posts": 4, "proportion": 3.3, "avgSalary": 77500}, "dynamic chart-type recommendation algorithms (inferring ideal marks from schema datatypes)": {"posts": 2, "proportion": 1.7, "avgSalary": 79000}, "static ip addressing & network address translation (nat gateways)": {"posts": 8, "proportion": 6.7, "avgSalary": 89000}, "compute instances / virtual machines (aws ec2, gcp compute engine, vcpu, ram)": {"posts": 4, "proportion": 3.3, "avgSalary": 84000}, "split (inductive) conformal prediction": {"posts": 1, "proportion": 0.8, "avgSalary": 75000}, "basic relational crud operations & integrity constraints (not null, check, unique)": {"posts": 23, "proportion": 19.2, "avgSalary": 77565}, "test-driven synthesis loops (self-correction on test failure, lint-feedback cycles)": {"posts": 3, "proportion": 2.5, "avgSalary": 91333}, "ringattention & distributed context parallelism": {"posts": 6, "proportion": 5.0, "avgSalary": 94000}, "reciprocal rank fusion (rrf)": {"posts": 7, "proportion": 5.8, "avgSalary": 92857}, "systolic array": {"posts": 11, "proportion": 9.2, "avgSalary": 93727}, "concurrency models (multithreading vs. multiprocessing vs. asynchronous i/o asyncio)": {"posts": 11, "proportion": 9.2, "avgSalary": 92545}, "gradient vector": {"posts": 12, "proportion": 10.0, "avgSalary": 86250}, "abstract base classes (abcs), interfaces & method overriding": {"posts": 7, "proportion": 5.8, "avgSalary": 88714}, "client-server architecture & osi model basics (ip addressing, subnets, ports, dns)": {"posts": 2, "proportion": 1.7, "avgSalary": 91500}, "color accessibility standards (color-blind friendly palettes, wcag contrast standards)": {"posts": 17, "proportion": 14.2, "avgSalary": 77294}, "exploratory scripting plot engines (python matplotlib, seaborn)": {"posts": 17, "proportion": 14.2, "avgSalary": 73412}, "ordinary least squares (ols) linear regression": {"posts": 1, "proportion": 0.8, "avgSalary": 80000}, "instruction tuning & supervised fine-tuning (sft)": {"posts": 1, "proportion": 0.8, "avgSalary": 80000}, "masked language modeling (bert) vs. causal autoregressive modeling (gpt)": {"posts": 2, "proportion": 1.7, "avgSalary": 78500}, "cloud monitoring & metric alarms (aws cloudwatch, datadog basic metrics)": {"posts": 6, "proportion": 5.0, "avgSalary": 87333}, "managed relational & nosql datastores (aws rds, dynamodb, cloud sql)": {"posts": 4, "proportion": 3.3, "avgSalary": 81250}, "asynchronous task queues & workers (celery, redis queue, event loops)": {"posts": 9, "proportion": 7.5, "avgSalary": 94889}, "aggregation functions (count, sum, avg, min, max) & group by": {"posts": 9, "proportion": 7.5, "avgSalary": 80889}, "hybrid retrieval & re-ranking (bm25 lexical + dense vector, cross-encoder re-rankers)": {"posts": 4, "proportion": 3.3, "avgSalary": 90500}, "acid properties (atomicity, consistency, isolation, durability)": {"posts": 7, "proportion": 5.8, "avgSalary": 84857}, "dimensional modeling (star schema, snowflake schema, fact & dimension tables)": {"posts": 8, "proportion": 6.7, "avgSalary": 82375}, "automated linting, formatting & pre-commit hooks (ruff, black, mypy)": {"posts": 7, "proportion": 5.8, "avgSalary": 99714}, "connection pooling & defensive network clients (httpx, requests session retries, exponential backoff)": {"posts": 3, "proportion": 2.5, "avgSalary": 102000}, "data observability metrics (freshness, volume, distribution drift, pipeline failures)": {"posts": 2, "proportion": 1.7, "avgSalary": 108000}, "data contracts (defining upstream producer vs. downstream consumer schemas & slas)": {"posts": 3, "proportion": 2.5, "avgSalary": 103667}, "weighted empirical risk": {"posts": 1, "proportion": 0.8, "avgSalary": 109000}, "gradient boosting machine (gbm)": {"posts": 3, "proportion": 2.5, "avgSalary": 94333}, "tabular ingestion hygiene (defensive path resolution, dynamic multi-sheet fallbacks)": {"posts": 16, "proportion": 13.3, "avgSalary": 85312}, "local agent state persistence (sqlite/redis checkpointing across multi-turn iterations)": {"posts": 4, "proportion": 3.3, "avgSalary": 104000}, "standard modules & script cli execution (sys.argv, argparse, environment variables)": {"posts": 16, "proportion": 13.3, "avgSalary": 82125}, "columnar storage formats (parquet, orc)": {"posts": 8, "proportion": 6.7, "avgSalary": 73000}, "probabilistic ranking principle (prp)": {"posts": 8, "proportion": 6.7, "avgSalary": 77375}, "enterprise metadata catalogs & data dictionaries (alation, atlan, apache atlas)": {"posts": 12, "proportion": 10.0, "avgSalary": 69750}, "schema drift detection & evolution governance": {"posts": 6, "proportion": 5.0, "avgSalary": 66167}, "python analytical web application frameworks (streamlit, gradio, plotly dash)": {"posts": 12, "proportion": 10.0, "avgSalary": 65250}, "multi-head latent attention (mla)": {"posts": 2, "proportion": 1.7, "avgSalary": 105500}, "multi-head attention (mha)": {"posts": 2, "proportion": 1.7, "avgSalary": 90500}, "context window prompt caching & code repository chunking": {"posts": 3, "proportion": 2.5, "avgSalary": 97333}, "dynamic code execution sandboxes & isolation (subprocess jails, wasm/webassembly, gvisor)": {"posts": 1, "proportion": 0.8, "avgSalary": 93000}, "cloud identity & access management (iam policies, roles, service accounts, least privilege)": {"posts": 12, "proportion": 10.0, "avgSalary": 86833}, "database engine architecture": {"posts": 6, "proportion": 5.0, "avgSalary": 84500}, "generative adversarial networks (gan & minimax formulation)": {"posts": 4, "proportion": 3.3, "avgSalary": 89500}, "rate limiting, throttling & circuit breakers (token bucket, leaky bucket algorithms)": {"posts": 2, "proportion": 1.7, "avgSalary": 90500}, "non-exchangeable conformal inference": {"posts": 2, "proportion": 1.7, "avgSalary": 87500}, "neural scene reconstruction models (nerf & 3d gaussian splatting)": {"posts": 5, "proportion": 4.2, "avgSalary": 86000}, "asymptotic saturation": {"posts": 8, "proportion": 6.7, "avgSalary": 87000}, "transaction isolation levels & concurrency control (read committed, repeatable read, serializable)": {"posts": 8, "proportion": 6.7, "avgSalary": 83000}, "multi-token prediction (mtp)": {"posts": 4, "proportion": 3.3, "avgSalary": 87250}, "parameter-efficient fine-tuning (peft / lora)": {"posts": 4, "proportion": 3.3, "avgSalary": 91000}, "convolutional layer": {"posts": 2, "proportion": 1.7, "avgSalary": 82000}, "document-oriented datastores & json/bson storage (mongodb)": {"posts": 8, "proportion": 6.7, "avgSalary": 92125}, "object-oriented programming (classes, objects, inheritance, encapsulation, polymorphism)": {"posts": 6, "proportion": 5.0, "avgSalary": 85333}, "nonconformity score functions (absolute residuals, pinball violations, softmax non-conformity)": {"posts": 4, "proportion": 3.3, "avgSalary": 78000}, "defensive execution boundary hooks (timeout enforcers, rate-limit handlers, fallback chains)": {"posts": 12, "proportion": 10.0, "avgSalary": 89167}, "bootstrapping & empirical distribution functions": {"posts": 5, "proportion": 4.2, "avgSalary": 80600}, "angular distance": {"posts": 2, "proportion": 1.7, "avgSalary": 65500}, "interactive filtering & cross-filtering logic (client-side vs. server-side callbacks)": {"posts": 9, "proportion": 7.5, "avgSalary": 70000}, "exception handling & error propagation (try-except-finally, custom exceptions)": {"posts": 15, "proportion": 12.5, "avgSalary": 80267}, "inverse document frequency (idf)": {"posts": 10, "proportion": 8.3, "avgSalary": 82300}, "rational function approximation": {"posts": 6, "proportion": 5.0, "avgSalary": 79167}, "pii identification, data masking & tokenization (hashing, pseudonymization)": {"posts": 7, "proportion": 5.8, "avgSalary": 75714}, "retrieval-augmented generation": {"posts": 6, "proportion": 5.0, "avgSalary": 85833}, "dense vector retrieval pipelines (bi-encoder embeddings, top-k search)": {"posts": 5, "proportion": 4.2, "avgSalary": 82400}, "relational schema normalization (primary keys, foreign keys, 1nf, 2nf, 3nf)": {"posts": 14, "proportion": 11.7, "avgSalary": 84643}, "type hints & runtime schema validation (typing, pydantic models)": {"posts": 9, "proportion": 7.5, "avgSalary": 90667}, "overparameterization & generalization bounds": {"posts": 4, "proportion": 3.3, "avgSalary": 85750}, "table joins (inner join, left / right outer join, full outer join, cross join)": {"posts": 7, "proportion": 5.8, "avgSalary": 81571}, "unified lakehouse platform orchestration (databricks workspaces, unity catalog)": {"posts": 8, "proportion": 6.7, "avgSalary": 94750}, "string manipulation, regex & delimiter parsing": {"posts": 10, "proportion": 8.3, "avgSalary": 83600}, "instrumental variables (two-stage least squares - 2sls)": {"posts": 3, "proportion": 2.5, "avgSalary": 97667}, "dropout & batch / layer normalization": {"posts": 3, "proportion": 2.5, "avgSalary": 84667}, "particle filtering (sequential monte carlo)": {"posts": 2, "proportion": 1.7, "avgSalary": 106500}, "extended kalman filter (ekf)": {"posts": 4, "proportion": 3.3, "avgSalary": 96250}, "schema validation for llms (pydantic v2 field definitions & error handling)": {"posts": 1, "proportion": 0.8, "avgSalary": 95000}, "chain-of-thought (cot) prompting": {"posts": 2, "proportion": 1.7, "avgSalary": 102000}, "python packaging & modular distribution (building installable packages, setup.cfg, pypi wheels)": {"posts": 7, "proportion": 5.8, "avgSalary": 88857}, "arithmetic intensity": {"posts": 3, "proportion": 2.5, "avgSalary": 88000}, "virtual machine disk storage & snapshots (ebs, persistent disks)": {"posts": 4, "proportion": 3.3, "avgSalary": 93500}, "ssh key authentication & remote terminal session management": {"posts": 2, "proportion": 1.7, "avgSalary": 91000}, "large language model coding apis & token streaming": {"posts": 3, "proportion": 2.5, "avgSalary": 97333}, "react paradigm (reasoning → action → observation iterative cycles)": {"posts": 3, "proportion": 2.5, "avgSalary": 109000}, "input/output data guardrail interceptors (validating parameters before tool execution)": {"posts": 14, "proportion": 11.7, "avgSalary": 88786}, "confidence binning": {"posts": 2, "proportion": 1.7, "avgSalary": 79500}, "selection bias foundations": {"posts": 4, "proportion": 3.3, "avgSalary": 76250}, "eventual consistency & base properties": {"posts": 5, "proportion": 4.2, "avgSalary": 92000}, "subqueries (correlated vs. uncorrelated) & set operators (union, intersect, except)": {"posts": 8, "proportion": 6.7, "avgSalary": 94250}, "tf-idf": {"posts": 7, "proportion": 5.8, "avgSalary": 86000}, "cross-validation & roc-auc / pr curves": {"posts": 4, "proportion": 3.3, "avgSalary": 92750}, "cache-augmented generation": {"posts": 3, "proportion": 2.5, "avgSalary": 94333}, "logging & diagnostic observability (logging levels, rotating file handlers)": {"posts": 9, "proportion": 7.5, "avgSalary": 89778}, "basic firewall rules & security groups (inbound/outbound port routing)": {"posts": 4, "proportion": 3.3, "avgSalary": 97500}, "conversational memory paradigms (sliding-window memory, summary buffers, scratchpads)": {"posts": 8, "proportion": 6.7, "avgSalary": 88625}, "mlops experiment & model tracking (mlflow registry, weights & biases)": {"posts": 12, "proportion": 10.0, "avgSalary": 92333}, "plan-and-solve / decomposed execution strategies": {"posts": 4, "proportion": 3.3, "avgSalary": 106500}, "http protocol foundations & methods (get, post, put, delete, status codes, headers)": {"posts": 6, "proportion": 5.0, "avgSalary": 94333}, "gemm (general matrix multiply)": {"posts": 3, "proportion": 2.5, "avgSalary": 106000}, "loss functions & stochastic gradient descent (sgd / adam)": {"posts": 3, "proportion": 2.5, "avgSalary": 99333}, "retinanet": {"posts": 4, "proportion": 3.3, "avgSalary": 87000}, "automated self-correction loops (syntax/unit test iteration, output schema repair)": {"posts": 3, "proportion": 2.5, "avgSalary": 99667}, "bm25 ranking algorithm": {"posts": 9, "proportion": 7.5, "avgSalary": 90778}, "conformal risk control (crc)": {"posts": 3, "proportion": 2.5, "avgSalary": 101000}, "robertson-spärck jones weighting": {"posts": 9, "proportion": 7.5, "avgSalary": 90333}, "cloud object storage (aws s3, gcs buckets, blob lifecycles, presigned urls)": {"posts": 6, "proportion": 5.0, "avgSalary": 84167}, "context window management & chunking strategies (fixed-size, recursive character, semantic chunking)": {"posts": 6, "proportion": 5.0, "avgSalary": 85500}, "term frequency saturation": {"posts": 4, "proportion": 3.3, "avgSalary": 81000}, "script-level data validation (basic assertions, python data hygiene checkers)": {"posts": 20, "proportion": 16.7, "avgSalary": 79000}, "bradley-terry preference modeling (moved here: pairwise preference likelihood for alignment)": {"posts": 3, "proportion": 2.5, "avgSalary": 84333}, "autoregressive lagging": {"posts": 2, "proportion": 1.7, "avgSalary": 75000}, "functions, pure functions & parameter passing (positional, keyword, default)": {"posts": 8, "proportion": 6.7, "avgSalary": 77500}, "front-end theming & design tokens (consistent typography, dark/light mode design systems)": {"posts": 3, "proportion": 2.5, "avgSalary": 60667}, "automated data quality testing & assertions (great expectations, dbt test, soda core)": {"posts": 8, "proportion": 6.7, "avgSalary": 73500}, "managed machine learning workstations (amazon sagemaker notebooks, vertex ai workbench)": {"posts": 9, "proportion": 7.5, "avgSalary": 86556}, "document metadata tagging & structured filtering for rag": {"posts": 5, "proportion": 4.2, "avgSalary": 84400}, "random-access memory": {"posts": 5, "proportion": 4.2, "avgSalary": 81200}, "manski nonparametric bounds under partial identification": {"posts": 2, "proportion": 1.7, "avgSalary": 90500}, "direct preference optimization (dpo)": {"posts": 1, "proportion": 0.8, "avgSalary": 88000}, "human-in-the-loop (hitl) code review hooks & diff generation": {"posts": 2, "proportion": 1.7, "avgSalary": 89000}, "high-performance relational query aggregation for dashboards (pushdown predicates, index tuning)": {"posts": 5, "proportion": 4.2, "avgSalary": 70400}, "dot product": {"posts": 2, "proportion": 1.7, "avgSalary": 80500}, "llm system prompts, user prompts & developer role formatting": {"posts": 1, "proportion": 0.8, "avgSalary": 68000}, "abstract syntax trees (ast parsing, node traversal, dynamic code synthesis)": {"posts": 2, "proportion": 1.7, "avgSalary": 88000}, "automated refactoring & static code analysis engines (semgrep rules, sonarqube quality gates)": {"posts": 2, "proportion": 1.7, "avgSalary": 88500}, "primary key, foreign key & unique constraints": {"posts": 7, "proportion": 5.8, "avgSalary": 77429}, "relational normalization (1nf, 2nf, 3nf / bcnf)": {"posts": 8, "proportion": 6.7, "avgSalary": 86000}, "api gateway clustering & cdn edge caching (cloudflare, aws cloudfront)": {"posts": 2, "proportion": 1.7, "avgSalary": 88500}, "reinforcement learning from human feedback (rlhf / ppo)": {"posts": 2, "proportion": 1.7, "avgSalary": 91500}, "inverted file index": {"posts": 6, "proportion": 5.0, "avgSalary": 92667}, "vanishing / exploding gradients": {"posts": 1, "proportion": 0.8, "avgSalary": 89000}, "potential outcomes framework (rubin causal model)": {"posts": 1, "proportion": 0.8, "avgSalary": 89000}, "probabilistic inverse document frequency": {"posts": 10, "proportion": 8.3, "avgSalary": 84500}, "random forest & bootstrap aggregation (bagging)": {"posts": 3, "proportion": 2.5, "avgSalary": 69667}, "linear programming (simplex)": {"posts": 3, "proportion": 2.5, "avgSalary": 80333}, "vector space model": {"posts": 3, "proportion": 2.5, "avgSalary": 93667}, "key-value stores & in-memory caching (redis)": {"posts": 8, "proportion": 6.7, "avgSalary": 93375}, "unscented kalman filter (ukf)": {"posts": 2, "proportion": 1.7, "avgSalary": 95500}, "ridge & lasso regularization (l1 / l2 penalties)": {"posts": 2, "proportion": 1.7, "avgSalary": 86500}, "k-means clustering": {"posts": 5, "proportion": 4.2, "avgSalary": 69200}, "convolutional neural networks (cnn)": {"posts": 3, "proportion": 2.5, "avgSalary": 96000}, "prompt injection defenses & system prompt hardening": {"posts": 4, "proportion": 3.3, "avgSalary": 88500}, "recurrent neural networks (rnn) & lstm / gru": {"posts": 2, "proportion": 1.7, "avgSalary": 101000}, "multi-agent workspace orchestration & swarms": {"posts": 1, "proportion": 0.8, "avgSalary": 122000}, "kv-cache compression & state caching": {"posts": 1, "proportion": 0.8, "avgSalary": 122000}, "structured error reflection wrappers (feeding raw shell/python/api tracebacks back to model context)": {"posts": 14, "proportion": 11.7, "avgSalary": 92286}, "modern lakehouse storage layers & acid on object storage (delta lake, apache iceberg)": {"posts": 7, "proportion": 5.8, "avgSalary": 93571}, "self-attention mechanism (scaled dot-product)": {"posts": 3, "proportion": 2.5, "avgSalary": 94333}, "class-balanced loss": {"posts": 3, "proportion": 2.5, "avgSalary": 82333}, "kalman filter": {"posts": 3, "proportion": 2.5, "avgSalary": 95000}, "serialization & deserialization protocols (json, protocol buffers, flatbuffers)": {"posts": 7, "proportion": 5.8, "avgSalary": 90571}, "bellman dynamic programming equation": {"posts": 4, "proportion": 3.3, "avgSalary": 86000}, "multimodal joint embeddings (clip contrastive alignment)": {"posts": 1, "proportion": 0.8, "avgSalary": 90000}, "deterministic state machines & while-loop control flow": {"posts": 5, "proportion": 4.2, "avgSalary": 94400}, "sensor telemetry": {"posts": 3, "proportion": 2.5, "avgSalary": 92667}, "swiglu & geglu non-linearities": {"posts": 1, "proportion": 0.8, "avgSalary": 90000}, "tensor core": {"posts": 1, "proportion": 0.8, "avgSalary": 80000}, "window functions (row_number(), rank(), dense_rank())": {"posts": 7, "proportion": 5.8, "avgSalary": 78286}, "sliding window attention (swa)": {"posts": 3, "proportion": 2.5, "avgSalary": 95667}, "residual networks (resnet & identity mapping)": {"posts": 3, "proportion": 2.5, "avgSalary": 94333}, "causal forest & heterogeneous treatment effects (hte)": {"posts": 1, "proportion": 0.8, "avgSalary": 94000}, "corpus average length": {"posts": 8, "proportion": 6.7, "avgSalary": 75750}, "event streaming & write-ahead distributed logs (apache kafka)": {"posts": 7, "proportion": 5.8, "avgSalary": 86143}, "transfer learning & representation embeddings": {"posts": 5, "proportion": 4.2, "avgSalary": 85600}, "context window scaling (rope interpolation / yarn)": {"posts": 1, "proportion": 0.8, "avgSalary": 121000}, "structural causal models (scms) & pearl's do-calculus": {"posts": 4, "proportion": 3.3, "avgSalary": 98000}, "slowly changing dimensions (scd type 1, type 2, type 3)": {"posts": 6, "proportion": 5.0, "avgSalary": 89167}, "role-based & attribute-based access control (rbac, abac, dynamic row/column-level security)": {"posts": 1, "proportion": 0.8, "avgSalary": 121000}, "invariant causal prediction (icp)": {"posts": 1, "proportion": 0.8, "avgSalary": 94000}, "solid design principles": {"posts": 10, "proportion": 8.3, "avgSalary": 93100}, "moving averages": {"posts": 1, "proportion": 0.8, "avgSalary": 94000}, "automated pipeline dag schedulers (apache airflow, prefect, dagster)": {"posts": 7, "proportion": 5.8, "avgSalary": 94857}, "roc auc": {"posts": 2, "proportion": 1.7, "avgSalary": 74000}, "brownian motion": {"posts": 4, "proportion": 3.3, "avgSalary": 87750}, "mondrian (conditional) conformal prediction": {"posts": 3, "proportion": 2.5, "avgSalary": 88000}, "locally adaptive conformal prediction (lacp)": {"posts": 2, "proportion": 1.7, "avgSalary": 90000}, "database execution plans & cost-based optimizer (index scan, seq scan, hash join, merge join)": {"posts": 4, "proportion": 3.3, "avgSalary": 76750}, "master data management (mdm) & golden record identification": {"posts": 6, "proportion": 5.0, "avgSalary": 73167}, "class weighting": {"posts": 1, "proportion": 0.8, "avgSalary": 61000}, "linear attention & delta rules (kimi delta attention / kda)": {"posts": 2, "proportion": 1.7, "avgSalary": 89500}, "interactive chatbot dashboard widgets & co-pilots": {"posts": 4, "proportion": 3.3, "avgSalary": 81500}, "text-to-sql-to-visualization execution pipelines": {"posts": 2, "proportion": 1.7, "avgSalary": 72500}, "faster r-cnn": {"posts": 2, "proportion": 1.7, "avgSalary": 87500}, "adaptive conformal inference (aci for distribution drift)": {"posts": 1, "proportion": 0.8, "avgSalary": 93000}, "confounder identification": {"posts": 1, "proportion": 0.8, "avgSalary": 100000}, "in-context metric summarization & natural language chart insights generation": {"posts": 2, "proportion": 1.7, "avgSalary": 99000}, "interactive declarative visual engines (plotly.js, bokeh, vega-lite json specs)": {"posts": 7, "proportion": 5.8, "avgSalary": 77000}, "empirical risk minimization (erm)": {"posts": 3, "proportion": 2.5, "avgSalary": 89333}, "finite-sample multi-hypothesis testing (benjamini-hochberg fdr, family-wise error rate - fwer)": {"posts": 2, "proportion": 1.7, "avgSalary": 99000}, "fill-in-the-middle (fim) pre-training": {"posts": 1, "proportion": 0.8, "avgSalary": 103000}, "odds ratio preference optimization (orpo)": {"posts": 2, "proportion": 1.7, "avgSalary": 104000}, "structured state-space models (s4)": {"posts": 2, "proportion": 1.7, "avgSalary": 101500}, "sparse mixture-of-experts (moe)": {"posts": 3, "proportion": 2.5, "avgSalary": 96667}, "dense decoder-only transformer": {"posts": 2, "proportion": 1.7, "avgSalary": 96500}, "marginal coverage guarantees (1 - alpha risk level)": {"posts": 2, "proportion": 1.7, "avgSalary": 73000}, "wide-column distributed datastores (apache cassandra, hbase)": {"posts": 3, "proportion": 2.5, "avgSalary": 89667}, "focal loss": {"posts": 3, "proportion": 2.5, "avgSalary": 91333}, "regulatory compliance foundations (gdpr subject access requests, hipaa safeguards)": {"posts": 6, "proportion": 5.0, "avgSalary": 70500}, "continuous normalizing flows (cnfs) & optimal transport flow matching": {"posts": 1, "proportion": 0.8, "avgSalary": 93000}, "autoencoders & variational autoencoders (vae & reparameterization trick)": {"posts": 2, "proportion": 1.7, "avgSalary": 92500}, "average treatment effect (ate)": {"posts": 1, "proportion": 0.8, "avgSalary": 93000}, "softmax function": {"posts": 2, "proportion": 1.7, "avgSalary": 73500}, "decision trees (cart: gini / entropy splits)": {"posts": 2, "proportion": 1.7, "avgSalary": 80000}, "identity preference optimisation (ipo)": {"posts": 3, "proportion": 2.5, "avgSalary": 95333}, "monte carlo tree search (mcts: uct selection, expansion, rollouts for reasoning tokens)": {"posts": 1, "proportion": 0.8, "avgSalary": 105000}, "data governance frameworks (dama-dmbok2 domains, data stewardship roles)": {"posts": 3, "proportion": 2.5, "avgSalary": 96667}, "conversion rate": {"posts": 10, "proportion": 8.3, "avgSalary": 84300}, "marginal distribution": {"posts": 3, "proportion": 2.5, "avgSalary": 77333}, "denoising diffusion probabilistic models (ddpm)": {"posts": 2, "proportion": 1.7, "avgSalary": 86500}, "full (transductive) conformal prediction": {"posts": 1, "proportion": 0.8, "avgSalary": 81000}, "logistic regression & cross-entropy loss": {"posts": 3, "proportion": 2.5, "avgSalary": 77333}, "risk-controlling prediction sets (rcps)": {"posts": 1, "proportion": 0.8, "avgSalary": 81000}, "proximal policy optimization (ppo)": {"posts": 3, "proportion": 2.5, "avgSalary": 94333}, "front-door criterion & mediation analysis": {"posts": 3, "proportion": 2.5, "avgSalary": 94000}, "plackett-luce ranking & non-transitive preference models (advanced preference math: multi-candidate lists, intransitive cycles, nash equilibria)": {"posts": 1, "proportion": 0.8, "avgSalary": 119000}, "formal verification & theorem-proving rl loops": {"posts": 1, "proportion": 0.8, "avgSalary": 119000}, "calibration under covariate shift": {"posts": 2, "proportion": 1.7, "avgSalary": 102500}, "bias-variance tradeoff": {"posts": 1, "proportion": 0.8, "avgSalary": 69000}, "gpu cluster provisioning & orchestration (nvidia triton inference server, vllm, tensorrt-llm)": {"posts": 1, "proportion": 0.8, "avgSalary": 86000}, "proper scoring rule": {"posts": 3, "proportion": 2.5, "avgSalary": 92667}, "massively parallel processing (mpp) query engines (presto / trino, snowflake)": {"posts": 4, "proportion": 3.3, "avgSalary": 87500}, "cloud cost allocation & finops (spot instances, reserved instances, cold-start optimization)": {"posts": 3, "proportion": 2.5, "avgSalary": 89333}, "selective state spaces (mamba)": {"posts": 1, "proportion": 0.8, "avgSalary": 91000}, "sparse autoencoders": {"posts": 1, "proportion": 0.8, "avgSalary": 94000}, "tokenization (byte-pair encoding / wordpiece)": {"posts": 2, "proportion": 1.7, "avgSalary": 93000}, "end-to-end automated data lineage (openlineage standard, column-level provenance graphs)": {"posts": 3, "proportion": 2.5, "avgSalary": 103333}, "xgboost / lightgbm": {"posts": 1, "proportion": 0.8, "avgSalary": 61000}, "data mesh principles (domain-oriented decentralization, data-as-a-product, federated governance)": {"posts": 1, "proportion": 0.8, "avgSalary": 107000}, "query tokenization": {"posts": 1, "proportion": 0.8, "avgSalary": 107000}, "hybrid multimodal vector fabrics (governed vector stores inheriting warehouse row-level security)": {"posts": 1, "proportion": 0.8, "avgSalary": 98000}, "distributed cache clusters & read replicas (redis cluster, memcached)": {"posts": 2, "proportion": 1.7, "avgSalary": 83000}, "data sla/slo monitoring & incident management alerting": {"posts": 3, "proportion": 2.5, "avgSalary": 97667}, "natural language querying (nlq) interfaces (translating user prompts to analytical queries)": {"posts": 2, "proportion": 1.7, "avgSalary": 96500}, "in-context learning (zero-shot, few-shot exemplar formatting)": {"posts": 1, "proportion": 0.8, "avgSalary": 56000}, "principal component analysis (pca & svd)": {"posts": 1, "proportion": 0.8, "avgSalary": 75000}, "message brokers & backpressure management (rabbitmq, kafka partitioning & consumer groups)": {"posts": 1, "proportion": 0.8, "avgSalary": 86000}, "doubly robust estimation": {"posts": 1, "proportion": 0.8, "avgSalary": 71000}, "quantile regression & pinball (check) loss (prerequisite for cqr in l4)": {"posts": 2, "proportion": 1.7, "avgSalary": 78000}, "native omnimodal neural network": {"posts": 1, "proportion": 0.8, "avgSalary": 83000}, "fused multiply-add (fma)": {"posts": 1, "proportion": 0.8, "avgSalary": 95000}, "probability calibration": {"posts": 1, "proportion": 0.8, "avgSalary": 98000}, "continuous integration / continuous deployment (ci/cd) automated action hooks (github actions)": {"posts": 1, "proportion": 0.8, "avgSalary": 90000}, "rotary positional embeddings (rope)": {"posts": 1, "proportion": 0.8, "avgSalary": 90000}, "finite-sample calibration (rank order quantile bounding)": {"posts": 1, "proportion": 0.8, "avgSalary": 93000}, "discrete random walks": {"posts": 1, "proportion": 0.8, "avgSalary": 62000}};

// (Duplicate getConceptMarketDemand removed; dynamic version utilized)

const WORK_SAVE_KEY = 'working-system-work-v1';
const LEARN_STATUS_KEY = 'ds-learning-statuses-v1';

let DATABASE = null;
let STATUSES = {};
let S_WORK = null;

const LEARN_CUSTOM_CONCEPTS_KEY = 'ds-custom-concepts-v2';

const LEARN_CUSTOM_CONCEPTS_DELTA_KEY = 'ds-custom-concepts-delta-v3';

function _applyCustomConceptPatches(patchList) {
  if (!Array.isArray(patchList) || !DATABASE || !DATABASE.concepts) return;
  const baseIds = new Set(DATABASE.concepts.map(c => c.id));
  const patchMap = new Map();
  patchList.forEach(item => { if (item && item.id) patchMap.set(item.id, item); });
  DATABASE.concepts.forEach(c => {
    if (patchMap.has(c.id)) {
      const custom = patchMap.get(c.id);
      if (custom.name) c.name = custom.name;
      if (custom.category) c.category = custom.category;
      if (custom.level) c.level = custom.level;
      if (custom.prerequisites) c.prerequisites = custom.prerequisites;
      if (custom.extended) c.extended = custom.extended;
      if (custom.sections) c.sections = custom.sections;
      if (custom.papers) c.papers = custom.papers;
    }
  });
  patchList.forEach(item => {
    if (item && item.id && item._isNew && !baseIds.has(item.id)) {
      DATABASE.concepts.push(item);
    }
  });
}

function loadCustomConceptsState() {
  if (!DATABASE || !DATABASE.concepts) return;
  try {
    const deltaRaw = localStorage.getItem(LEARN_CUSTOM_CONCEPTS_DELTA_KEY);
    if (deltaRaw) {
      const deltaObj = JSON.parse(deltaRaw);
      if (deltaObj && Array.isArray(deltaObj.patches)) _applyCustomConceptPatches(deltaObj.patches);
      if (deltaObj && Array.isArray(deltaObj.categories) && deltaObj.categories.length > 0) DATABASE.categories = deltaObj.categories;
      if (deltaObj && Array.isArray(deltaObj.levels) && deltaObj.levels.length > 0) DATABASE.levels = deltaObj.levels;
      if (deltaObj && deltaObj.subheaders) DATABASE.subheaders = deltaObj.subheaders;
      if (deltaObj && Array.isArray(deltaObj.deletedIds) && deltaObj.deletedIds.length > 0) {
        const del = new Set(deltaObj.deletedIds);
        DATABASE.concepts = DATABASE.concepts.filter(c => !del.has(c.id));
      }
      return;
    }
  } catch (e) { console.warn("Could not parse delta custom concepts state:", e); }
  const saved = localStorage.getItem(LEARN_CUSTOM_CONCEPTS_KEY);
  if (saved) {
    try {
      const customList = JSON.parse(saved);
      _applyCustomConceptPatches(customList);
    } catch (e) {
      console.warn("Could not parse custom concepts state:", e);
    }
  }
}

function _computeCustomConceptDelta() {
  const baseMap = new Map();
  ((DEFAULT_DATABASE && DEFAULT_DATABASE.concepts) || []).forEach(c => baseMap.set(c.id, c));
  const curIds = new Set((DATABASE.concepts || []).map(c => c.id));
  const patches = [];
  (DATABASE.concepts || []).forEach(c => {
    const b = baseMap.get(c.id);
    if (!b) {
      patches.push({ ...c, _isNew: true });
    } else {
      const patch = { id: c.id };
      let changed = false;
      if (c.name !== b.name) { patch.name = c.name; changed = true; }
      if (c.category !== b.category) { patch.category = c.category; changed = true; }
      if (c.level !== b.level) { patch.level = c.level; changed = true; }
      if (JSON.stringify(c.prerequisites || []) !== JSON.stringify(b.prerequisites || [])) { patch.prerequisites = c.prerequisites; changed = true; }
      if (JSON.stringify(c.extended || []) !== JSON.stringify(b.extended || [])) { patch.extended = c.extended; changed = true; }
      if (JSON.stringify(c.sections || {}) !== JSON.stringify(b.sections || {})) { patch.sections = c.sections; changed = true; }
      if (JSON.stringify(c.papers || []) !== JSON.stringify(b.papers || [])) { patch.papers = c.papers; changed = true; }
      if (changed) patches.push(patch);
    }
  });
  const deletedIds = Array.from(baseMap.keys()).filter(id => !curIds.has(id));
  const out = { patches, deletedIds };
  if (JSON.stringify(DATABASE.categories || []) !== JSON.stringify((DEFAULT_DATABASE && DEFAULT_DATABASE.categories) || [])) out.categories = DATABASE.categories;
  if (JSON.stringify(DATABASE.levels || []) !== JSON.stringify((DEFAULT_DATABASE && DEFAULT_DATABASE.levels) || [])) out.levels = DATABASE.levels;
  if (JSON.stringify(DATABASE.subheaders || {}) !== JSON.stringify((DEFAULT_DATABASE && DEFAULT_DATABASE.subheaders) || {})) out.subheaders = DATABASE.subheaders;
  return out;
}

function saveCustomConceptsState() {
  if (!DATABASE || !DATABASE.concepts) return;
  const delta = _computeCustomConceptDelta();
  try {
    localStorage.removeItem(LEARN_CUSTOM_CONCEPTS_KEY);
    localStorage.setItem(LEARN_CUSTOM_CONCEPTS_DELTA_KEY, JSON.stringify(delta));
  } catch (e) {
    console.warn("Delta save localStorage warning:", e);
  }
  idbSet(LEARN_CUSTOM_CONCEPTS_DELTA_KEY, delta);
  idbSet('DS_LEARN_CONCEPTS_META', (DATABASE.concepts || []).map(c => ({ id: c.id, name: c.name, category: c.category, level: c.level })));
  broadcastSystemEvent('LEARN_CONCEPTS_UPDATED');
  scheduleWorkingAutoSave('Learning Roadmap');
}


// ============================================================
// SYSTEM TAB SWITCHING (3 Tabs)
// ============================================================
let _activeSystemTab = 'work';

function switchSystemTab(tab) {
  _activeSystemTab = tab;
  document.getElementById('pane-work').classList.toggle('active', tab === 'work');
  document.getElementById('pane-learn').classList.toggle('active', tab === 'learn');
  document.getElementById('pane-detector').classList.toggle('active', tab === 'detector');

  document.getElementById('btn-tab-work').classList.toggle('active', tab === 'work');
  document.getElementById('btn-tab-learn').classList.toggle('active', tab === 'learn');
  document.getElementById('btn-tab-detector').classList.toggle('active', tab === 'detector');

  if (tab === 'learn') {
    renderAllLearning();
  } else if (tab === 'work') {
    renderWorkRoadmap();
  }
}

// ============================================================
// REAL-TIME DUAL SAVE TO LOCAL DISK, HTML REBUILD & GITHUB SYNC
// ============================================================
let _workingBootComplete = false;
let _workingAutoSaveTimer = null;
let _workingOfflineWarned = false;
let _ghPollTimer = null;

function scheduleWorkingAutoSave(sourceLabel = 'Working System') {
  if (!_workingBootComplete) return;
  if (_workingAutoSaveTimer) clearTimeout(_workingAutoSaveTimer);
  _workingAutoSaveTimer = setTimeout(() => {
    _workingAutoSaveTimer = null;
    saveToDatabaseServer({ source: sourceLabel }, { silent: true });
  }, 850);
}

function _pollGithubSyncCompletion(expectedSavedAt) {
  if (_ghPollTimer) clearTimeout(_ghPollTimer);
  let attempts = 0;
  const check = async () => {
    attempts++;
    try {
      const r = await fetch('http://127.0.0.1:8765/api/working_sync_status');
      if (r.ok) {
        const st = await r.json();
        if (st.github_status === 'synced') {
          showToast(`&#x2705; Local files &amp; GitHub updated! (commit ${st.last_commit_sha || 'ok'})`, '#22c55e');
          return;
        }
        if (st.github_status === 'error') {
          showToast(`&#x26A0;&#xFE0F; Saved locally, but GitHub sync failed: ${st.last_error || 'check token'}`, '#f59e0b');
          return;
        }
        if (st.github_status === 'token_missing') {
          return;
        }
      }
    } catch (e) { return; }
    if (attempts < 30) {
      _ghPollTimer = setTimeout(check, 1500);
    }
  };
  _ghPollTimer = setTimeout(check, 1800);
}

async function saveToDatabaseServer(extraPayload = {}, options = {}) {
  if (_workingAutoSaveTimer) {
    clearTimeout(_workingAutoSaveTimer);
    _workingAutoSaveTimer = null;
  }
  const silent = !!(options && options.silent);
  try {
    const payload = {
      workData: S_WORK ? { levels: S_WORK.levels, sections: S_WORK.sections, counter: S_WORK.counter } : null,
      statuses: STATUSES || {},
      learningDatabase: DATABASE ? {
        categories: DATABASE.categories || [],
        levels: DATABASE.levels || [],
        subheaders: DATABASE.subheaders || {},
        concepts: DATABASE.concepts || [],
        default_statuses: STATUSES || {}
      } : null,
      ...extraPayload
    };
    const res = await fetch('http://127.0.0.1:8765/api/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (res.ok) {
      _workingOfflineWarned = false;
      const data = await res.json().catch(() => ({}));
      if (data && data.github_configured) {
        showToast('&#x2601;&#xFE0F; Saved locally — rebuilding HTML &amp; syncing to GitHub...', '#38bdf8');
        _pollGithubSyncCompletion(data.saved_at);
      } else {
        showToast('&#x2705; Saved to local files &amp; rebuilding HTML! (Add token in github_sync_config.json for GitHub auto-push)', '#22c55e');
      }
      return true;
    }
  } catch (e) {
    if (!silent || !_workingOfflineWarned) {
      _workingOfflineWarned = true;
      showToast('&#x1F4BE; Saved to browser! (Run start_sync_server.bat to auto-sync to local files &amp; GitHub)', '#60a5fa');
    }
  }
  return false;
}

// ============================================================
// CROSS-SYSTEM LINKING ENGINE
// ============================================================
function getConceptToWorkMap() {
  const map = {};
  if (!S_WORK || !S_WORK.sections) return map;

  for (const sec of S_WORK.sections) {
    for (const row of sec.rows || []) {
      for (let li = 0; li < (row.cells || []).length; li++) {
        const blocks = row.cells[li] || [];
        const lvlCode = S_WORK.levels[li] || ('L' + (li + 1));
        for (const b of blocks) {
          const cids = b.linkedConcepts || [];
          for (const cid of cids) {
            if (!map[cid]) map[cid] = [];
            const taskName = (b.x || '').trim();
            const key = taskName.toLowerCase();
            const existing = map[cid].find(item => (item.text || '').trim().toLowerCase() === key);
            const placement = `${(row.col1 + ' ' + (row.col2||'')).trim()} (${lvlCode})`;
            if (!existing) {
              map[cid].push({
                blockId: b.id,
                text: taskName,
                type: b.t || 'other',
                status: b.s || 'none',
                sectionTitle: sec.title,
                rowLabel: (row.col1 + ' ' + (row.col2||'')).trim(),
                levelCode: lvlCode,
                placements: [placement]
              });
            } else {
              if (!existing.placements.includes(placement)) {
                existing.placements.push(placement);
              }
              if (b.s === 'done') existing.status = 'done';
              else if (b.s === 'progress' && existing.status !== 'done') existing.status = 'progress';
            }
          }
        }
      }
    }
  }
  return map;
}

function getWorkBlock(bid) {
  if (!S_WORK || !S_WORK.sections) return null;
  for (const sec of S_WORK.sections) {
    for (const row of sec.rows || []) {
      for (const cell of row.cells || []) {
        for (const b of cell) {
          if (b.id === bid) return { block: b, row, sec };
        }
      }
    }
  }
  return null;
}

// ============================================================
// MY WORK TAB IMPLEMENTATION
// ============================================================
const H_WORK = { stack: [], idx: -1 };

function pushWorkHistory() {
  const snap = JSON.parse(JSON.stringify({ levels: S_WORK.levels, sections: S_WORK.sections }));
  H_WORK.stack.splice(H_WORK.idx + 1);
  H_WORK.stack.push(snap);
  H_WORK.idx = H_WORK.stack.length - 1;
  const bu = document.getElementById('work-btn-undo'); if (bu) bu.disabled = (H_WORK.idx <= 0);
  const br = document.getElementById('work-btn-redo'); if (br) br.disabled = (H_WORK.idx >= H_WORK.stack.length - 1);
  if (_workingBootComplete) {
    try { localStorage.setItem(WORK_SAVE_KEY, JSON.stringify(S_WORK)); } catch (e) {}
    syncWorkingSummaryToSharedStorage();
    scheduleWorkingAutoSave('My Work');
  }
}

function undoWork() {
  if (H_WORK.idx <= 0) return;
  H_WORK.idx--;
  const snap = H_WORK.stack[H_WORK.idx];
  S_WORK.levels = JSON.parse(JSON.stringify(snap.levels));
  S_WORK.sections = JSON.parse(JSON.stringify(snap.sections));
  renderWorkRoadmap();
  try { localStorage.setItem(WORK_SAVE_KEY, JSON.stringify(S_WORK)); } catch (e) {}
  syncWorkingSummaryToSharedStorage();
  scheduleWorkingAutoSave('My Work');
  showToast('Undo executed in My Work');
}

function redoWork() {
  if (H_WORK.idx >= H_WORK.stack.length - 1) return;
  H_WORK.idx++;
  const snap = H_WORK.stack[H_WORK.idx];
  S_WORK.levels = JSON.parse(JSON.stringify(snap.levels));
  S_WORK.sections = JSON.parse(JSON.stringify(snap.sections));
  renderWorkRoadmap();
  try { localStorage.setItem(WORK_SAVE_KEY, JSON.stringify(S_WORK)); } catch (e) {}
  syncWorkingSummaryToSharedStorage();
  scheduleWorkingAutoSave('My Work');
  showToast('Redo executed in My Work');
}

function saveWorkState(triggerServer = false) {
  try {
    localStorage.setItem(WORK_SAVE_KEY, JSON.stringify(S_WORK));
    localStorage.setItem('roadmap-dashboard-v3', JSON.stringify({
      levels: S_WORK.levels,
      sections: S_WORK.sections,
      counter: S_WORK.counter
    }));
  } catch (err) { console.warn('Work save warning:', err); }
  syncWorkingSummaryToSharedStorage();
  broadcastSystemEvent('WORK_UPDATED');
  if (triggerServer) {
    saveToDatabaseServer();
  } else {
    showToast('&#x2705; My Work saved to browser!');
  }
}

function getRowCategory(r) {
  if (!r || r.type === 'inh') return '';
  const rid = (r.id || '').toLowerCase().trim();
  const c1 = (r.col1 || '').toLowerCase().trim();
  const c2 = (r.col2 || '').toLowerCase().trim();
  const text = (c1 + ' ' + c2).trim();

  // 1. Exact ID & known legacy/generated row IDs first
  if (rid === 'prog') return 'prog';
  if (rid === 'sql') return 'sql';
  if (rid === 'stats') return 'stats';
  if (rid === 'cloud') return 'cloud';
  if (rid === 'viz' || rid === 'data_viz' || rid === 'rowb502' || rid === 'rowb501') return 'viz';
  if (rid === 'gov' || rid === 'data_gov' || rid === 'rowb503' || rid === 'rowb505') return 'gov';
  if (rid === 'agent' || rid === 'agent_orch') return 'agent';
  if (rid === 'ai_str') return 'ai_str';
  if (rid === 'ai_imp') return 'ai_imp';
  if (rid === 'auto_dyn' || rid === 'ind_dyn' || rid === 'quant_dyn' || rid === 'energy_dyn') return 'ind_dyn';
  if (rid === 'auto_mgmt' || rid === 'ind_mgmt' || rid === 'quant_mgmt' || rid === 'energy_mgmt') return 'ind_mgmt';
  if (rid === 'auto_ind' || rid === 'ind_model' || rid === 'quant_ind' || rid === 'energy_ind') return 'ind_model';
  if (rid === 'comm') return 'comm';
  if (rid === 'pres') return 'pres';
  if (rid === 'proj_own') return 'proj_own';

  // 2. Safe label-based fallback (specific phrases before generic ones)
  if (text.includes('visual') || text.includes('viz')) return 'viz';
  if (text.includes('governance') || text.includes('architecture')) return 'gov';
  if (text.includes('agent') || text.includes('orchestrat')) return 'agent';
  if (text.includes('ai ecosystem') || text.includes('strategy')) return 'ai_str';
  if (text.includes('impact') && text.includes('application')) return 'ai_imp';
  if (text.includes('industry dynamics')) return 'ind_dyn';
  if (text.includes('management') && (text.includes('org') || text.includes('invest'))) return 'ind_mgmt';
  if (text.includes('industrial model') || text.includes('industry model')) return 'ind_model';
  if (text.includes('prog')) return 'prog';
  if (text.includes('sql') || text.includes('database')) return 'sql';
  if (text.includes('cloud') || text.includes('infra')) return 'cloud';
  if (text.includes('stat') || text.includes('model')) return 'stats';
  if (text.includes('communication') || text.includes('collaboration')) return 'comm';
  if (text.includes('presentation')) return 'pres';
  if (text.includes('project ownership') || text.includes('ownership')) return 'proj_own';
  return rid;
}

function findWorkRowForCategory(catId, workData = null) {
  const wd = workData || S_WORK;
  if (!wd || !Array.isArray(wd.sections) || !catId) return null;
  let normCat = String(catId).toLowerCase().trim();
  if (normCat === 'data_viz') normCat = 'viz';
  if (normCat === 'data_gov') normCat = 'gov';

  // Pass 1: exact row ID match
  for (const sec of wd.sections) {
    for (const rw of (sec.rows || [])) {
      if (rw.type === 'inh') continue;
      if ((rw.id || '').toLowerCase().trim() === normCat) return rw;
    }
  }
  // Pass 2: semantic category match (handles rowb502 -> viz, rowb503 -> gov, auto_dyn -> ind_dyn, custom IDs, etc.)
  for (const sec of wd.sections) {
    for (const rw of (sec.rows || [])) {
      if (rw.type === 'inh') continue;
      if (getRowCategory(rw) === normCat) return rw;
    }
  }
  // Pass 3: match against DATABASE.categories name (handles custom 16th+ tracks or renamed rows)
  if (typeof DATABASE !== 'undefined' && DATABASE && Array.isArray(DATABASE.categories)) {
    const catObj = DATABASE.categories.find(c => (c.id || '').toLowerCase().trim() === normCat);
    if (catObj && catObj.name) {
      const catName = catObj.name.toLowerCase().trim();
      for (const sec of wd.sections) {
        for (const rw of (sec.rows || [])) {
          if (rw.type === 'inh') continue;
          const rwName = ((rw.col1 || '') + ' ' + (rw.col2 || '')).toLowerCase().trim();
          if (rwName && (rwName === catName || rwName.includes(catName) || catName.includes(rwName))) {
            return rw;
          }
        }
      }
    }
  }
  return null;
}

function backfillLinkedWorkBlocks() {
  if (!S_WORK || !Array.isArray(S_WORK.sections) || !DATABASE || !Array.isArray(DATABASE.concepts)) return 0;
  const statusRank = { done: 2, progress: 1, none: 0 };
  const projectMap = new Map();

  for (const sec of S_WORK.sections) {
    for (const row of (sec.rows || [])) {
      if (row.type === 'inh') continue;
      for (const cell of (row.cells || [])) {
        for (const b of (cell || [])) {
          const title = (b && b.x ? String(b.x).trim() : '');
          if (!title) continue;
          const key = title.toLowerCase();
          const linked = Array.isArray(b.linkedConcepts) ? b.linkedConcepts : [];
          if (!projectMap.has(key)) {
            projectMap.set(key, {
              title,
              type: b.t || 'proj',
              status: b.s || 'none',
              linked: new Set(linked)
            });
          } else {
            const entry = projectMap.get(key);
            linked.forEach(cid => entry.linked.add(cid));
            if ((statusRank[b.s || 'none'] || 0) > (statusRank[entry.status || 'none'] || 0)) {
              entry.status = b.s;
            }
            if ((!entry.type || entry.type === 'other') && b.t) entry.type = b.t;
          }
        }
      }
    }
  }

  let totalAdded = 0;
  for (const entry of projectMap.values()) {
    if (entry.linked.size === 0) continue;
    const { autoAddedCount } = syncProjectAcrossMyWork(entry.title, entry.type, Array.from(entry.linked));
    totalAdded += (autoAddedCount || 0);
  }
  return totalAdded;
}

function parseWorkLevelIndex(levelStr, workData = null) {
  const wd = workData || S_WORK;
  const maxIdx = Math.max(0, ((wd && wd.levels && wd.levels.length) || 5) - 1);
  const m = String(levelStr || 'L1').match(/\d+/);
  const idx = m ? (parseInt(m[0], 10) - 1) : 0;
  return Math.max(0, Math.min(isNaN(idx) ? 0 : idx, maxIdx));
}

function migrateWorkStructure(workData) {
  if (!workData || !Array.isArray(workData.sections)) return workData;

  const statusRank = { done: 2, progress: 1, none: 0 };
  const mergeBlocksIntoCell = (targetCell, sourceBlocks) => {
    for (const b of (sourceBlocks || [])) {
      if (!b) continue;
      const key = (b.x || '').trim().toLowerCase();
      const existing = key ? targetCell.find(eb => (eb.x || '').trim().toLowerCase() === key) : null;
      if (existing) {
        const mergedSet = new Set([...(existing.linkedConcepts || []), ...(b.linkedConcepts || [])]);
        existing.linkedConcepts = Array.from(mergedSet);
        const r1 = statusRank[existing.s || 'none'] || 0;
        const r2 = statusRank[b.s || 'none'] || 0;
        if (r2 > r1) existing.s = b.s;
        if ((!existing.t || existing.t === 'other') && b.t) existing.t = b.t;
      } else {
        targetCell.push(JSON.parse(JSON.stringify(b)));
      }
    }
  };

  // 1. Ensure Technical section contains viz, gov, and agent rows if missing in older localStorage saves
  const techSec = workData.sections.find(s => s.id === 'tech');
  const defTech = (typeof DEFAULT_WORK_DATA !== 'undefined' && DEFAULT_WORK_DATA && DEFAULT_WORK_DATA.sections)
    ? DEFAULT_WORK_DATA.sections.find(s => s.id === 'tech')
    : null;
  if (techSec && defTech && Array.isArray(techSec.rows)) {
    for (const defRow of (defTech.rows || [])) {
      if (defRow.type === 'inh') continue;
      const cat = getRowCategory(defRow);
      if (!findWorkRowForCategory(cat, workData)) {
        techSec.rows.push(JSON.parse(JSON.stringify(defRow)));
      }
    }
  }

  // 2. Combine Automotive & Physical AI, Quantum Computing, and Energy & Plastics into Industrial Framework
  const domSec = workData.sections.find(s => s.id === 'domain');
  if (domSec && Array.isArray(domSec.rows)) {
    const legacyIds = new Set(['quanth', 'quant_dyn', 'quant_mgmt', 'quant_ind', 'energyh', 'energy_dyn', 'energy_mgmt', 'energy_ind']);
    const hasLegacy = domSec.rows.some(r => legacyIds.has(r.id) || (r.id === 'autoh' && r.label !== 'Industrial Framework'));
    if (hasLegacy) {
      const findRow = (id) => domSec.rows.find(r => r.id === id);
      const autoh = findRow('autoh');
      if (autoh) {
        autoh.label = 'Industrial Framework';
        autoh.icon = '&#x1F3ED;';
        autoh.color = '#fb923c';
        autoh.bg = 'rgba(251,146,60,.06)';
      }
      const mergeGroups = [
        ['auto_dyn', ['quant_dyn', 'energy_dyn']],
        ['auto_mgmt', ['quant_mgmt', 'energy_mgmt']],
        ['auto_ind', ['quant_ind', 'energy_ind']]
      ];
      for (const [targetId, srcIds] of mergeGroups) {
        const targetRow = findRow(targetId);
        if (!targetRow) continue;
        if (!Array.isArray(targetRow.cells)) targetRow.cells = [[], [], [], [], []];
        for (const srcId of srcIds) {
          const srcRow = findRow(srcId);
          if (!srcRow || !Array.isArray(srcRow.cells)) continue;
          for (let li = 0; li < srcRow.cells.length; li++) {
            while (targetRow.cells.length <= li) targetRow.cells.push([]);
            mergeBlocksIntoCell(targetRow.cells[li], srcRow.cells[li]);
          }
        }
      }
      domSec.rows = domSec.rows.filter(r => !legacyIds.has(r.id));
    }
  }

  return workData;
}

function loadWorkState() {
  try {
    const raw = localStorage.getItem(WORK_SAVE_KEY) || localStorage.getItem('roadmap-dashboard-v3');
    if (raw) {
      const data = JSON.parse(raw);
      if (data.sections && data.levels) {
        return migrateWorkStructure({
          counter: data.counter || 600,
          mode: 'normal',
          levels: data.levels,
          activeSection: 'all',
          activeType: 'all',
          activeStatus: 'all',
          sections: data.sections
        });
      }
    }
  } catch (e) {}
  return migrateWorkStructure(JSON.parse(JSON.stringify({
    counter: 600,
    mode: 'normal',
    levels: DEFAULT_WORK_DATA.levels,
    activeSection: 'all',
    activeType: 'all',
    activeStatus: 'all',
    sections: DEFAULT_WORK_DATA.sections
  })));
}

function filterWorkSection(secId) {
  S_WORK.activeSection = secId;
  document.querySelectorAll('.fbar .fb').forEach(b => b.classList.remove('on'));
  const btn = document.getElementById('work-fb-' + secId);
  if (btn) btn.classList.add('on');
  renderWorkRoadmap();
}

function filterWorkStat(kind, val) {
  if (kind === 'all') {
    S_WORK.activeType = 'all';
    S_WORK.activeStatus = 'all';
  } else if (kind === 'type') {
    S_WORK.activeType = (S_WORK.activeType === val) ? 'all' : val;
  } else if (kind === 'status') {
    S_WORK.activeStatus = (S_WORK.activeStatus === val) ? 'all' : val;
  }
  renderWorkRoadmap();
}

function renderWorkLevelBar() {
  const lb = document.getElementById('work-lvbar');
  if (!lb) return;
  const levels = S_WORK.levels;
  const n = levels.length;
  lb.style.gridTemplateColumns = '120px 100px repeat(' + n + ', minmax(140px, 1fr))';
  
  lb.innerHTML = '<div class="work-lvlbl" style="grid-column:1/3">Category / Sub-category</div>' +
    levels.map((l, i) => {
      const cls = 'work-lv' + Math.min(i + 1, 5);
      return `<div class="work-lvh ${cls}" onclick="onWorkColClick(event, ${i})" ondblclick="editWorkLevelHeader(event, ${i})">
        <span class="work-lvn">${escapeHtml(l)}</span>
      </div>`;
    }).join('');
}

function renderWorkRoadmap() {
  renderWorkLevelBar();
  const wrap = document.getElementById('work-roadmap');
  if (!wrap) return;

  const conceptMap = {};
  const conceptMetaMap = {};
  for (const c of (DATABASE.concepts || [])) {
    conceptMap[c.id] = c.name;
    conceptMetaMap[c.id] = {
      name: c.name,
      category: c.category,
      level: c.level
    };
  }

  const catMetaMap = {};
  for (const cat of (DATABASE.categories || [])) {
    catMetaMap[cat.id] = cat;
  }

  const { totalPositions } = getMarketDemandData();

  // Helper to calculate market demand for a work block's linked concepts
  // Deduplicates distinct ATS positions so overlapping skills never double-count!
  function getWorkBlockDemand(b) {
    const linked = b.linkedConcepts || [];
    if (linked.length === 0) {
      return { aggPosts: 0, avgSalary: 85000, proportion: 0 };
    }

    const { positionsList, totalPositions } = getMarketDemandData();
    const linkedNames = new Set(linked.map(cid => (conceptMap[cid] || cid).trim().toLowerCase()));

    // Find all distinct ATS positions that require ANY of this work block's skills
    const matchingPositions = positionsList.filter(p => {
      return (p.skills || []).some(sk => {
        const pn = (sk.proper_noun || '').trim().toLowerCase();
        return pn && linkedNames.has(pn);
      });
    });

    const aggPosts = matchingPositions.length;
    let salSum = 0;
    matchingPositions.forEach(p => {
      salSum += (Number(p.salary) || 85000);
    });
    const avgSalary = aggPosts > 0 ? Math.round(salSum / aggPosts) : 85000;
    const proportion = totalPositions > 0 ? +((aggPosts / totalPositions) * 100).toFixed(1) : 0;

    return { aggPosts, avgSalary, proportion };
  }

  // 1. Collect UNIQUE tasks across relevant sections (deduplicated by task name)
  const uniqueTasks = new Map();
  for (const sec of S_WORK.sections) {
    if (S_WORK.activeSection !== 'all' && S_WORK.activeSection !== sec.id) continue;
    for (const row of (sec.rows || [])) {
      for (const cell of (row.cells || [])) {
        for (const b of (cell || [])) {
          const name = (b.x || '').trim();
          const key = name ? name.toLowerCase() : (b.id || Math.random().toString());
          const dem = getWorkBlockDemand(b);
          if (!uniqueTasks.has(key)) {
            uniqueTasks.set(key, {
              name: name,
              type: b.t || 'other',
              status: b.s || 'none',
              dem: dem,
              linkedConcepts: new Set(b.linkedConcepts || [])
            });
          } else {
            const existing = uniqueTasks.get(key);
            if (b.s === 'done') existing.status = 'done';
            else if (b.s === 'progress' && existing.status !== 'done') existing.status = 'progress';
            if (b.t && b.t !== 'other') existing.type = b.t;
            if (dem.aggPosts > existing.dem.aggPosts) existing.dem = dem;
            for (const cid of (b.linkedConcepts || [])) existing.linkedConcepts.add(cid);
          }
        }
      }
    }
  }

  // 2. Dynamic stats calculation on UNIQUE tasks matching active filters (including Prop & Salary!)
  const normWorkType = (t) => (!t ? 'other' : (t === 'personal_project' ? 'proj' : t));
  let totalCount = 0;
  const typeCounts = { cert: 0, proj: 0, deployment_product: 0, sales_product: 0, competition: 0, prof_exp: 0, edu: 0, paper: 0, other: 0 };
  const statusCounts = { done: 0, progress: 0, none: 0 };
  const filteredLinkedConceptIds = new Set();

  for (const task of uniqueTasks.values()) {
    const bt = normWorkType(task.type);
    const bs = task.status || 'none';
    const dem = task.dem;

    const matchType = (S_WORK.activeType === 'all' || normWorkType(S_WORK.activeType) === bt);
    const matchStatus = (S_WORK.activeStatus === 'all' || S_WORK.activeStatus === bs);

    // Proportion multi-select filter check (My Work)
    let matchProp = true;
    if (WORK_MS_FILTERS.prop.size > 0) {
      matchProp = false;
      if (WORK_MS_FILTERS.prop.has('high') && dem.proportion >= 12) matchProp = true;
      if (WORK_MS_FILTERS.prop.has('mid') && dem.proportion >= 6 && dem.proportion < 12) matchProp = true;
      if (WORK_MS_FILTERS.prop.has('low') && dem.proportion < 6) matchProp = true;
    }

    // Salary multi-select filter check (My Work)
    let matchSal = true;
    if (WORK_MS_FILTERS.salary.size > 0) {
      matchSal = false;
      const sal = dem.avgSalary;
      if (WORK_MS_FILTERS.salary.has('lt60') && sal < 60000) matchSal = true;
      if (WORK_MS_FILTERS.salary.has('60-80') && sal >= 60000 && sal < 80000) matchSal = true;
      if (WORK_MS_FILTERS.salary.has('80-100') && sal >= 80000 && sal < 100000) matchSal = true;
      if (WORK_MS_FILTERS.salary.has('100-120') && sal >= 100000 && sal < 120000) matchSal = true;
      if (WORK_MS_FILTERS.salary.has('gt120') && sal >= 120000) matchSal = true;
    }

    const matchesMarket = matchProp && matchSal;

    if (matchType && matchStatus && matchesMarket) {
      totalCount++;
      if (task.linkedConcepts) {
        for (const cid of task.linkedConcepts) filteredLinkedConceptIds.add(cid);
      }
    }

    if (matchStatus && matchesMarket) {
      if (S_WORK.activeType === 'all' || S_WORK.activeType === bt) {
        if (typeCounts[bt] !== undefined) typeCounts[bt]++;
        else typeCounts.other++;
      }
    }

    if (matchType && matchesMarket) {
      if (S_WORK.activeStatus === 'all' || S_WORK.activeStatus === bs) {
        if (statusCounts[bs] !== undefined) statusCounts[bs]++;
        else statusCounts.none++;
      }
    }
  }

  // Compute deduplicated ATS Market Demand across all currently filtered My Work items
  const { positionsList: allAtsPositions, totalPositions: totalAtsPosCount } = getMarketDemandData();
  const filteredLinkedNames = new Set(
    Array.from(filteredLinkedConceptIds).map(cid => (conceptMap[cid] || cid).trim().toLowerCase())
  );
  let workAtsPosts = 0;
  let workAtsSalSum = 0;
  if (filteredLinkedNames.size > 0 && Array.isArray(allAtsPositions)) {
    for (const p of allAtsPositions) {
      const matched = (p.skills || []).some(sk => {
        const pn = (sk.proper_noun || '').trim().toLowerCase();
        return pn && filteredLinkedNames.has(pn);
      });
      if (matched) {
        workAtsPosts++;
        workAtsSalSum += (Number(p.salary) || 85000);
      }
    }
  }
  const workAtsProp = totalAtsPosCount > 0 ? +((workAtsPosts / totalAtsPosCount) * 100).toFixed(1) : 0;
  const workAtsAvgSal = workAtsPosts > 0 ? Math.round(workAtsSalSum / workAtsPosts) : 0;

  wrap.innerHTML = S_WORK.sections.map(sec => {
    if (S_WORK.activeSection !== 'all' && S_WORK.activeSection !== sec.id) return '';
    const n = S_WORK.levels.length;
    const gc = '120px 100px repeat(' + n + ', minmax(140px, 1fr))';

    const rowsHtml = sec.rows.map((row, ri) => {
      if (row.type === 'inh') {
        return `<div class="work-inh" style="grid-template-columns:${gc}">
          <div class="work-inht" style="background:${row.bg};color:${row.color};grid-column:1/3">
            ${row.icon} <span>${escapeHtml(row.label)}</span>
          </div>
          <div style="grid-column:3/${n+3}"></div>
        </div>`;
      }

      const hasCol1 = !!(row.col1 && row.col1.trim());
      const hasCol2 = !!(row.col2 && row.col2.trim());
      const rowCatKey = getRowCategory(row);
      const catMeta = catMetaMap[rowCatKey] || {};
      const catColor = catMeta.color || '#60a5fa';
      const catIcon = catMeta.icon || '&#x1F4DA;';
      const rowBlockCount = (row.cells || []).reduce((acc, cell) => acc + (cell ? cell.length : 0), 0);
      const editField = hasCol1 ? 'col1' : 'col2';
      let colHtml = '';
      if (hasCol1 && hasCol2) {
        colHtml = `<div class="work-cl" style="grid-column:1/2;border-left:4px solid ${catColor};" ondblclick="editWorkColLabel(event,'${sec.id}','${row.id}','col1')">
          <span class="row-drag-handle" draggable="true" ondragstart="onWorkRowDragStart(event,'${sec.id}','${row.id}')" title="Drag to reorder row">&#x22EE;</span>
          <span class="work-cl-icon">${catIcon}</span>
          <span class="work-cl-title">${escapeHtml(row.col1)}</span>
        </div>
        <div class="work-cl" style="grid-column:2/3;padding:12px 12px;" ondblclick="editWorkColLabel(event,'${sec.id}','${row.id}','col2')">
          <span class="work-cl-title" style="font-size:12.5px;font-weight:700;">${escapeHtml(row.col2)}</span>
          <span class="work-cl-count">${rowBlockCount} ${rowBlockCount === 1 ? 'item' : 'items'}</span>
        </div>`;
      } else {
        colHtml = `<div class="work-cl" style="grid-column:1/3;border-left:4px solid ${catColor};" ondblclick="editWorkColLabel(event,'${sec.id}','${row.id}','${editField}')">
          <span class="row-drag-handle" draggable="true" ondragstart="onWorkRowDragStart(event,'${sec.id}','${row.id}')" title="Drag to reorder row">&#x22EE;</span>
          <span class="work-cl-icon">${catIcon}</span>
          <span class="work-cl-title">${escapeHtml(row.col1 || row.col2 || '')}</span>
          <span class="work-cl-count">${rowBlockCount} ${rowBlockCount === 1 ? 'item' : 'items'}</span>
        </div>`;
      }

      const cellsHtml = S_WORK.levels.map((_, li) => {
        const blocks = (row.cells && row.cells[li]) ? row.cells[li] : [];
        const lname = (row.levelNames || [])[li] || '';

        const blockPills = blocks.map(b => {
          const bt = (b.t === 'personal_project' ? 'proj' : (b.t || 'other'));
          const st = b.s || 'none';

          // Type & Status filters
          const actTypeNorm = (S_WORK.activeType === 'personal_project' ? 'proj' : S_WORK.activeType);
          if (S_WORK.activeType !== 'all' && actTypeNorm !== bt) return '';
          if (S_WORK.activeStatus !== 'all' && S_WORK.activeStatus !== st) return '';

          // Market demand for linked concepts
          const dem = getWorkBlockDemand(b);

          // Proportion multi-select filter check on work block pill
          if (WORK_MS_FILTERS.prop.size > 0) {
            let matchedProp = false;
            if (WORK_MS_FILTERS.prop.has('high') && dem.proportion >= 12) matchedProp = true;
            if (WORK_MS_FILTERS.prop.has('mid') && dem.proportion >= 6 && dem.proportion < 12) matchedProp = true;
            if (WORK_MS_FILTERS.prop.has('low') && dem.proportion < 6) matchedProp = true;
            if (!matchedProp) return '';
          }

          // Salary multi-select filter check on work block pill
          if (WORK_MS_FILTERS.salary.size > 0) {
            const sal = dem.avgSalary;
            let matchedSal = false;
            if (WORK_MS_FILTERS.salary.has('lt60') && sal < 60000) matchedSal = true;
            if (WORK_MS_FILTERS.salary.has('60-80') && sal >= 60000 && sal < 80000) matchedSal = true;
            if (WORK_MS_FILTERS.salary.has('80-100') && sal >= 80000 && sal < 100000) matchedSal = true;
            if (WORK_MS_FILTERS.salary.has('100-120') && sal >= 100000 && sal < 120000) matchedSal = true;
            if (WORK_MS_FILTERS.salary.has('gt120') && sal >= 120000) matchedSal = true;
            if (!matchedSal) return '';
          }

          const tClass = 'tc-' + (b.t || 'other');
          const linked = b.linkedConcepts || [];
          let tagHtml = '';
          if (linked.length > 0) {
            const rowCat = getRowCategory(row);
            const colLvlCode = (S_WORK.levels && S_WORK.levels[li]) || ('L' + (li + 1));
            const colLvlAlt = 'Level' + (li + 1);

            let cellLinkedCount = 0;
            const cellConceptNames = [];
            linked.forEach(cid => {
              const cMeta = conceptMetaMap[cid];
              if (cMeta) {
                const catMatch = (!rowCat || cMeta.category === rowCat);
                const lvlMatch = (cMeta.level === colLvlCode || cMeta.level === colLvlAlt || cMeta.level === ('L' + (li + 1)));
                if (catMatch && lvlMatch) {
                  cellLinkedCount++;
                  cellConceptNames.push(cMeta.name);
                }
              }
            });

            const totalLinked = linked.length;
            const allNames = linked.map(id => (conceptMetaMap[id] ? conceptMetaMap[id].name : id)).join(', ');
            const tooltip = `Linked: ${cellLinkedCount}/${totalLinked} in this category & level (${cellConceptNames.join(', ') || 'none at this level'})\nTotal linked in project (${totalLinked}): ${allNames}`;
            tagHtml = `<span class="work-p-concept-tag" style="cursor:pointer;" title="${escapeHtml(tooltip)}">&#x1F52C; ${cellLinkedCount}/${totalLinked} linked</span>`;
          }

          // Requirement 2: Market Proportion & Average salary badges on the work block pill, identical in format to learning roadmap
          const propBadge = dem.aggPosts > 0 ?
            `<span class="work-link-badge prop-badge" style="background:rgba(56,189,248,0.16);border-color:rgba(56,189,248,0.38);color:#7dd3fc;font-size:9.5px;padding:1px 6px;border-radius:10px;margin-left:4px;" title="ATS Market Proportion: ${dem.proportion}% (${dem.aggPosts} positions)">&#x1F4CA; ${dem.proportion}%</span>` : '';

          const salaryBadge = dem.aggPosts > 0 ? 
            `<span class="work-link-badge salary-badge" style="background:rgba(16,185,129,0.18);border-color:rgba(16,185,129,0.4);color:#6ee7b7;font-size:9.5px;padding:1px 6px;border-radius:10px;margin-left:4px;" title="ATS Benchmark Salary: &euro;${dem.avgSalary.toLocaleString()}/yr (${dem.aggPosts} posts)">&#x1F4B6; &euro;${Math.round(dem.avgSalary/1000)}k</span>` : '';

          const typeIcons = {
            'proj': '&#x1F680;',
            'deployment_product': '&#x1F6E0;&#xFE0F;',
            'sales_product': '&#x1F4B0;',
            'competition': '&#x1F3C6;',
            'prof_exp': '&#x1F4BC;',
            'edu': '&#x1F3EB;',
            'cert': '&#x1F393;',
            'paper': '&#x1F4C4;',
            'other': '&#x1F4D6;'
          };
          const bIcon = typeIcons[bt] || typeIcons[b.t] || '&#x1F4D6;';

          return `<div class="work-p ${tClass}" data-bid="${b.id}" data-status="${st}"
                       draggable="true"
                       ondragstart="onWorkBlockDragStart(event,'${b.id}')"
                       ondragend="onWorkBlockDragEnd(event)"
                       onclick="onWorkBlockClick(event,'${b.id}')"
                       ondblclick="openEditWorkBlock(event,'${b.id}')">
            <button class="work-blk-del" onclick="deleteWorkBlock(event,'${b.id}')" title="Delete block">&times;</button>
            <span class="work-p-text"><span class="work-type-icon" style="margin-right:4px;">${bIcon}</span>${escapeHtml(b.x)}</span>
            ${tagHtml}
            ${propBadge}
            ${salaryBadge}
            <span class="work-blk-status" data-s="${st}" onclick="cycleWorkStatus(event,'${b.id}')" title="Status: ${st}"></span>
          </div>`;
        }).join('');

        return `<div class="work-lc" data-sec="${sec.id}" data-row="${row.id}" data-li="${li}"
                     onclick="onWorkCellClick(event,'${sec.id}','${row.id}',${li})"
                     ondragover="onWorkCellDragOver(event)"
                     ondragleave="onWorkCellDragLeave(event)"
                     ondrop="onWorkCellDrop(event,'${sec.id}','${row.id}',${li})">
          ${lname ? `<div class="work-lname" ondblclick="editWorkLevelName(event,'${sec.id}','${row.id}',${li})">${escapeHtml(lname)}</div>` : ''}
          ${blockPills}
          <button class="cell-add-btn" onclick="openAddWorkBlockDlg(event,'${row.id}',${li})">+ Add Block</button>
        </div>`;
      }).join('');

      return `<div class="work-db" data-row="${row.id}">
        <div class="work-sr" style="grid-template-columns:${gc}">
          ${colHtml}
          ${cellsHtml}
        </div>
      </div>`;
    }).join('');

    return `<div class="work-sg" data-s="${sec.id}">
      <div class="work-sgh">
        <span class="work-sgi">${sec.icon}</span>
        <span class="work-sgt">${escapeHtml(sec.title)}</span>
        <span class="work-sgm">${sec.rows.filter(r=>!r.type).length} rows &middot; ${S_WORK.levels.length} levels</span>
      </div>
      ${rowsHtml}
    </div>`;
  }).join('');

  document.getElementById('wst-total').textContent = totalCount;
  document.getElementById('wst-cert').textContent = typeCounts.cert;
  document.getElementById('wst-proj').textContent = typeCounts.proj;
  if (document.getElementById('wst-deployment')) document.getElementById('wst-deployment').textContent = typeCounts.deployment_product || 0;
  if (document.getElementById('wst-sales')) document.getElementById('wst-sales').textContent = typeCounts.sales_product || 0;
  if (document.getElementById('wst-comp')) document.getElementById('wst-comp').textContent = typeCounts.competition || 0;
  if (document.getElementById('wst-prof_exp')) document.getElementById('wst-prof_exp').textContent = typeCounts.prof_exp || 0;
  if (document.getElementById('wst-edu')) document.getElementById('wst-edu').textContent = typeCounts.edu || 0;
  document.getElementById('wst-paper').textContent = typeCounts.paper;
  document.getElementById('wst-other').textContent = typeCounts.other;
  document.getElementById('wss-done').textContent = statusCounts.done;
  document.getElementById('wss-progress').textContent = statusCounts.progress;
  document.getElementById('wss-none').textContent = statusCounts.none;

  // Update ATS Market Demand bar next to the status lights (interconnected with all top filters)
  const atsPostsEl = document.getElementById('work-ats-posts');
  const atsPropEl = document.getElementById('work-ats-prop');
  const atsSalEl = document.getElementById('work-ats-sal');
  if (atsPostsEl) atsPostsEl.textContent = `${workAtsPosts.toLocaleString()} posts`;
  if (atsPropEl) atsPropEl.textContent = `${workAtsProp}%`;
  if (atsSalEl) atsSalEl.textContent = workAtsPosts > 0 ? `\u20AC${workAtsAvgSal.toLocaleString()}/yr` : '\u2014';

  // Keep active highlight in sync across top filter buttons (Total, Types, Status lights)
  document.querySelectorAll('.work-stat-item').forEach(el => el.classList.remove('active'));
  if (S_WORK.activeType === 'all' && S_WORK.activeStatus === 'all') {
    const tEl = document.getElementById('wsi-total');
    if (tEl) tEl.classList.add('active');
  } else {
    if (S_WORK.activeType !== 'all') {
      const tyEl = document.getElementById('wsi-type-' + normWorkType(S_WORK.activeType));
      if (tyEl) tyEl.classList.add('active');
    }
    if (S_WORK.activeStatus !== 'all') {
      const stEl = document.getElementById('wsi-status-' + S_WORK.activeStatus);
      if (stEl) stEl.classList.add('active');
    }
  }
}


function onWorkBlockDragStart(e, bid) {
  _draggedWorkBid = bid;
  e.dataTransfer.setData('text/plain', bid);
  e.dataTransfer.effectAllowed = 'move';
  e.stopPropagation();
}
function onWorkBlockDragEnd(e) {
  _draggedWorkBid = null;
  document.querySelectorAll('.work-lc.drop-target').forEach(el => el.classList.remove('drop-target'));
}
function onWorkCellDragOver(e) {
  e.preventDefault();
  e.currentTarget.classList.add('drop-target');
}
function onWorkCellDragLeave(e) {
  e.currentTarget.classList.remove('drop-target');
}
function onWorkCellDrop(e, secId, rowId, li) {
  e.preventDefault();
  e.currentTarget.classList.remove('drop-target');
  if (!_draggedWorkBid) return;

  const found = getWorkBlock(_draggedWorkBid);
  if (!found) return;

  // Remove from old cell
  const oldCell = found.row.cells[found.row.cells.findIndex(c => c.some(b => b.id === _draggedWorkBid))];
  if (oldCell) {
    const idx = oldCell.findIndex(b => b.id === _draggedWorkBid);
    if (idx !== -1) oldCell.splice(idx, 1);
  }

  // Find target row
  const targetSec = S_WORK.sections.find(s => s.id === secId);
  if (!targetSec) return;
  const targetRow = targetSec.rows.find(r => r.id === rowId);
  if (!targetRow) return;

  while (targetRow.cells.length <= li) targetRow.cells.push([]);
  targetRow.cells[li].push(found.block);

  pushWorkHistory();
  renderWorkRoadmap();
  showToast('Moved ' + found.block.x);
}

function cycleWorkStatus(e, bid) {
  e.stopPropagation();
  const found = getWorkBlock(bid);
  if (!found) return;
  const cur = found.block.s || 'none';
  const nxt = (cur === 'none') ? 'progress' : (cur === 'progress' ? 'done' : 'none');
  const targetName = (found.block.x || '').trim().toLowerCase();

  // Sync status light across ALL blocks sharing this project/task name in My Work!
  if (targetName) {
    for (const sec of S_WORK.sections) {
      for (const row of sec.rows || []) {
        for (const cell of row.cells || []) {
          for (const b of cell) {
            if ((b.x || '').trim().toLowerCase() === targetName) {
              b.s = nxt;
            }
          }
        }
      }
    }
  } else {
    found.block.s = nxt;
  }
  pushWorkHistory();
  renderWorkRoadmap();
  saveWorkState(true);
}

// ============================================================
// ENHANCED EDIT BLOCK MODAL (WITH SYNC & AUTO-EXPANSION - Req 3 & 5 & 7)
// ============================================================
let _workEditBid = null;
let _workPendingCell = null;
let _selectedConceptIds = new Set();

function populateWorkDlgSubjectDropdown() {
  const sel = document.getElementById('work-dlg-subject');
  if (!sel) return;
  const prev = sel.value || 'all';
  const cats = (typeof DATABASE !== 'undefined' && DATABASE && Array.isArray(DATABASE.categories)) ? DATABASE.categories : [];
  const opts = [`<option value="all">All Subjects (${cats.length} Tracks)</option>`];
  for (const cat of cats) {
    const icon = cat.icon ? (cat.icon + ' ') : '';
    opts.push(`<option value="${escapeHtml(cat.id)}">${icon}${escapeHtml(cat.name)}</option>`);
  }
  sel.innerHTML = opts.join('');
  if (Array.from(sel.options).some(o => o.value === prev)) {
    sel.value = prev;
  } else {
    sel.value = 'all';
  }

  const lvlSel = document.getElementById('work-dlg-level');
  if (lvlSel && typeof DATABASE !== 'undefined' && DATABASE && Array.isArray(DATABASE.levels) && DATABASE.levels.length > 0) {
    const prevLvl = lvlSel.value || 'all';
    const lvlOpts = [`<option value="all">All Levels (L1-L${DATABASE.levels.length})</option>`];
    for (const l of DATABASE.levels) {
      lvlOpts.push(`<option value="${escapeHtml(l.id)}">${escapeHtml(l.name || l.id)}</option>`);
    }
    lvlSel.innerHTML = lvlOpts.join('');
    if (Array.from(lvlSel.options).some(o => o.value === prevLvl)) {
      lvlSel.value = prevLvl;
    } else {
      lvlSel.value = 'all';
    }
  }
}

function openAddWorkBlockDlg(e, rowId, li) {
  if (e) e.stopPropagation();
  _workEditBid = null;
  _workPendingCell = { rowId, li };
  _selectedConceptIds = new Set();

  populateWorkDlgSubjectDropdown();
  document.getElementById('work-dlg-title').textContent = 'Add Block';
  document.getElementById('work-dlg-confirm-btn').textContent = 'Add Block';
  document.getElementById('work-dlg-text').value = '';
  document.getElementById('work-dlg-type').value = 'proj';
  document.getElementById('work-dlg-search').value = '';
  document.getElementById('work-dlg-subject').value = 'all';
  document.getElementById('work-dlg-level').value = 'all';

  renderConceptCheckboxes();
  renderSelectedConceptChips();
  document.getElementById('work-dlg').classList.add('show');
}

function deleteWorkBlock(e, bid) {
  e.stopPropagation();
  let blockName = '';
  for (const sec of S_WORK.sections) {
    for (const row of sec.rows) {
      if (!row.cells) continue;
      for (const cell of row.cells) {
        const found = cell.find(b => b.id === bid);
        if (found) { blockName = found.x; break; }
      }
    }
  }
  if (!confirm(`Delete task "${blockName || 'this block'}" from My Work?`)) return;
  for (const sec of S_WORK.sections) {
    for (const row of sec.rows) {
      if (!row.cells) continue;
      for (const cell of row.cells) {
        const idx = cell.findIndex(b => b.id === bid);
        if (idx !== -1) {
          cell.splice(idx, 1);
          pushWorkHistory();
          renderWorkRoadmap();
          showToast(`&#x1F5D1;&#xFE0F; Deleted "${blockName || 'block'}" from My Work`);
          return;
        }
      }
    }
  }
}

function onWorkBlockClick(e, bid) {
  if (e.target.closest('.work-blk-del') || e.target.closest('.work-blk-status')) return;
  
  // If clicking on concept tag inside work block, open concept pop-up screen!
  if (e.target.closest('.work-p-concept-tag')) {
    e.stopPropagation();
    const found = getWorkBlock(bid);
    const linked = (found && found.block && found.block.linkedConcepts) || [];
    if (linked.length > 0) {
      openConceptModal(linked[0]);
      return;
    }
  }
  
  // Open Edit Block pop-up screen on single click
  openEditWorkBlock(e, bid);
}

function openEditWorkBlock(e, bid) {
  if (e) e.stopPropagation();
  _workEditBid = bid;
  _workPendingCell = null;

  const found = getWorkBlock(bid);
  if (!found) return;

  _selectedConceptIds = new Set(found.block.linkedConcepts || []);

  populateWorkDlgSubjectDropdown();
  document.getElementById('work-dlg-title').textContent = 'Edit Block';
  document.getElementById('work-dlg-confirm-btn').textContent = 'Save';
  document.getElementById('work-dlg-text').value = found.block.x || '';
  document.getElementById('work-dlg-type').value = found.block.t || 'proj';
  document.getElementById('work-dlg-search').value = '';
  document.getElementById('work-dlg-subject').value = 'all';
  document.getElementById('work-dlg-level').value = 'all';

  renderConceptCheckboxes();
  renderSelectedConceptChips();
  document.getElementById('work-dlg').classList.add('show');
}

function closeWorkDlg() {
  document.getElementById('work-dlg').classList.remove('show');
  _workEditBid = null;
  _workPendingCell = null;
}

function renderConceptCheckboxes() {
  const listEl = document.getElementById('work-dlg-concept-list');
  if (!listEl) return;

  const subject = document.getElementById('work-dlg-subject').value;
  const level = document.getElementById('work-dlg-level').value;
  const selFilter = (document.getElementById('work-dlg-selection')?.value || 'all');
  const query = (document.getElementById('work-dlg-search').value || '').toLowerCase().trim();

  // Update selection option with live count
  const selOption = document.querySelector('#work-dlg-selection option[value="selected"]');
  if (selOption) selOption.textContent = `\u2705 Selected Only (${_selectedConceptIds.size})`;

  const concepts = DATABASE.concepts || [];
  const filtered = concepts.filter(c => {
    const isChecked = _selectedConceptIds.has(c.id);
    if (selFilter === 'selected' && !isChecked) return false;
    if (selFilter === 'unselected' && isChecked) return false;
    if (subject !== 'all' && c.category !== subject) return false;
    if (level !== 'all' && c.level !== level) return false;
    if (query && !c.name.toLowerCase().includes(query) && !c.id.toLowerCase().includes(query)) return false;
    return true;
  });

  if (filtered.length === 0) {
    listEl.innerHTML = '<div style="font-size:11px;color:var(--ts);padding:8px;text-align:center;">No proper nouns match your filter.</div>';
    return;
  }

  listEl.innerHTML = filtered.map(c => {
    const isChecked = _selectedConceptIds.has(c.id);
    return `<label style="display:flex;align-items:center;gap:8px;font-size:11px;color:#cbd5e1;padding:4px 6px;border-radius:4px;cursor:pointer;" onmouseover="this.style.background='rgba(255,255,255,0.05)'" onmouseout="this.style.background='none'">
      <input type="checkbox" ${isChecked ? 'checked' : ''} onchange="toggleConceptSelection('${c.id}')"/>
      <span style="font-weight:600;color:#93c5fd;font-size:9.5px;min-width:32px;">${c.level}</span>
      <span style="flex:1;">${escapeHtml(c.name)}</span>
    </label>`;
  }).join('');
}

function selectAllFilteredConcepts() {
  const subject = document.getElementById('work-dlg-subject').value;
  const level = document.getElementById('work-dlg-level').value;
  const query = (document.getElementById('work-dlg-search').value || '').toLowerCase().trim();

  const concepts = DATABASE.concepts || [];
  const filtered = concepts.filter(c => {
    if (subject !== 'all' && c.category !== subject) return false;
    if (level !== 'all' && c.level !== level) return false;
    if (query && !c.name.toLowerCase().includes(query) && !c.id.toLowerCase().includes(query)) return false;
    return true;
  });

  filtered.forEach(c => _selectedConceptIds.add(c.id));
  renderConceptCheckboxes();
  renderSelectedConceptChips();
}

function deleteAllSelectedConcepts() {
  _selectedConceptIds.clear();
  renderConceptCheckboxes();
  renderSelectedConceptChips();
}

function toggleConceptSelection(cid) {
  if (_selectedConceptIds.has(cid)) {
    _selectedConceptIds.delete(cid);
  } else {
    _selectedConceptIds.add(cid);
  }
  renderSelectedConceptChips();
  renderConceptCheckboxes();
}

function removeConceptSelection(cid) {
  _selectedConceptIds.delete(cid);
  renderConceptCheckboxes();
  renderSelectedConceptChips();
}

function renderSelectedConceptChips() {
  const container = document.getElementById('work-dlg-chips');
  const countEl = document.getElementById('work-dlg-concept-count');
  if (!container) return;

  countEl.textContent = `${_selectedConceptIds.size} selected`;

  if (_selectedConceptIds.size === 0) {
    container.innerHTML = '<span style="font-size:11px;color:var(--tm);font-style:italic;">None selected yet.</span>';
    return;
  }

  const conceptMap = {};
  for (const c of (DATABASE.concepts || [])) conceptMap[c.id] = c;

  // Compute aggregate market demand across all selected proper nouns
  // Requirement: DEDUPLICATE distinct ATS positions so overlapping skills never exceed total positions (Fixes 522 bug)
  const { positionsList, totalPositions } = getMarketDemandData();
  const selectedConceptObjs = Array.from(_selectedConceptIds).map(cid => conceptMap[cid] || { id: cid, name: cid });
  const selectedNames = new Set(selectedConceptObjs.map(c => (c.name || '').trim().toLowerCase()));

  // Find all distinct ATS positions requiring ANY of the selected concepts
  const matchingPositions = positionsList.filter(p => {
    return (p.skills || []).some(sk => {
      const pn = (sk.proper_noun || '').trim().toLowerCase();
      if (!pn) return false;
      if (selectedNames.has(pn)) return true;
      for (const sn of selectedNames) {
        if (sn.includes(pn) || pn.includes(sn)) return true;
      }
      return false;
    });
  });

  const totalPosts = matchingPositions.length;
  let totalSalarySum = 0;
  matchingPositions.forEach(p => {
    totalSalarySum += (Number(p.salary) || 85000);
  });
  const avgSalSelected = totalPosts > 0 ? Math.round(totalSalarySum / totalPosts) : 85000;
  const overallProp = totalPositions > 0 ? +((totalPosts / totalPositions) * 100).toFixed(1) : 0;

  const demandBannerHtml = `
    <div style="background:rgba(56,189,248,0.1);border:1px solid rgba(56,189,248,0.3);border-radius:8px;padding:8px 12px;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <div style="font-size:11px;font-weight:700;color:#93c5fd;text-transform:uppercase;">&#x1F4CA; ATS Market Demand:</div>
      <div style="display:flex;gap:12px;font-size:11.5px;color:#fff;">
        <span>Positions: <strong style="color:#38bdf8;">${totalPosts} posts</strong></span>
        <span>Proportion: <strong style="color:#93c5fd;">${overallProp}%</strong></span>
        <span>Avg Salary: <strong style="color:#4ade80;">&euro;${avgSalSelected.toLocaleString()}/yr</strong></span>
      </div>
    </div>
  `;

  container.innerHTML = demandBannerHtml + '<div style="display:flex;flex-wrap:wrap;gap:5px;">' + Array.from(_selectedConceptIds).map(cid => {
    const c = conceptMap[cid];
    const label = c ? `${c.level}: ${c.name}` : cid;
    const d = c ? getConceptMarketDemand(c.name) : { posts: 0, avgSalary: 85000 };
    return `<span class="concept-chip" style="cursor:pointer;" title="Market: ${d.posts} positions &bull; &euro;${d.avgSalary.toLocaleString()}/yr">
      <span onclick="openConceptModal('${cid}')">${escapeHtml(label)}</span>
      <span style="font-size:10px;opacity:0.75;margin-left:4px;">(&euro;${Math.round(d.avgSalary/1000)}k)</span>
      <button class="concept-chip-remove" onclick="removeConceptSelection('${cid}')" title="Remove">&times;</button>
    </span>`;
  }).join('') + '</div>';
}

// Sync all identical task blocks & auto-expand across covered subjects & levels (Req 3 & 7)
function syncProjectAcrossMyWork(titleText, blockType = 'proj', linkedArray = []) {
  if (!linkedArray || !Array.isArray(linkedArray)) linkedArray = [];
  const normTitle = titleText.trim().toLowerCase();
  let syncCount = 0;
  let autoAddedCount = 0;

  // Find existing status if any
  let currentStatus = 'none';
  if (_workEditBid) {
    const orig = getWorkBlock(_workEditBid);
    if (orig && orig.block && orig.block.s && orig.block.s !== 'none') {
      currentStatus = orig.block.s;
    }
  }
  if (currentStatus === 'none') {
    for (const sec of S_WORK.sections) {
      for (const row of sec.rows || []) {
        for (const cell of row.cells || []) {
          for (const b of cell) {
            if (b.x && b.x.trim().toLowerCase() === normTitle && b.s && b.s !== 'none') {
              currentStatus = b.s;
              break;
            }
          }
        }
      }
    }
  }

  // 1. Update all existing blocks with identical name (Requirement 7)
  for (const sec of S_WORK.sections) {
    for (const row of sec.rows || []) {
      for (const cell of row.cells || []) {
        for (const b of cell) {
          if (b && (b.x || '').trim().toLowerCase() === normTitle) {
            b.linkedConcepts = [...linkedArray];
            b.t = blockType;
            if (currentStatus !== 'none') b.s = currentStatus;
            syncCount++;
          }
        }
      }
    }
  }

  // 2. Identify all (subject, level) combinations covered by the linked proper nouns (Requirement 3)
  const conceptMap = {};
  for (const c of (DATABASE.concepts || [])) conceptMap[c.id] = c;

  const targetPlacements = new Set(); // set of "catId::levelIndex"
  for (const cid of linkedArray) {
    const c = conceptMap[cid];
    if (!c) continue;

    const catId = (c.category || '').toLowerCase().trim();
    if (!catId) continue;

    // Safe level index parsing (handles L1..L5, Level1..Level5)
    const li = parseWorkLevelIndex(c.level);

    targetPlacements.add(`${catId}::${li}`);
  }

  // 3. For each target placement, check if project already exists in that row and level. If not, auto-add!
  for (const placement of targetPlacements) {
    const [catId, liStr] = placement.split('::');
    const li = parseInt(liStr, 10);

    let foundInCell = false;
    const targetRow = findWorkRowForCategory(catId);

    if (targetRow) {
      if (!Array.isArray(targetRow.cells)) targetRow.cells = [[], [], [], [], []];
      while (targetRow.cells.length <= li) targetRow.cells.push([]);
      if (targetRow.cells[li].some(b => b.x && b.x.trim().toLowerCase() === normTitle)) {
        foundInCell = true;
      }
    }

    if (!foundInCell && targetRow) {
      targetRow.cells[li].push({
        id: 'b' + (++S_WORK.counter),
        x: titleText,
        t: blockType,
        s: currentStatus,
        linkedConcepts: [...linkedArray]
      });
      autoAddedCount++;
    }
  }

  return { syncCount, autoAddedCount };
}

function confirmWorkDlg() {
  const text = document.getElementById('work-dlg-text').value.trim();
  const type = document.getElementById('work-dlg-type').value;
  if (!text) {
    alert('Please enter block text');
    return;
  }

  const linkedArr = Array.from(_selectedConceptIds);

  if (_workEditBid) {
    const found = getWorkBlock(_workEditBid);
    if (found) {
      found.block.x = text;
      found.block.t = type;
      found.block.linkedConcepts = linkedArr;
    }
  } else if (_workPendingCell) {
    const { rowId, li } = _workPendingCell;
    for (const sec of S_WORK.sections) {
      const row = sec.rows.find(r => r.id === rowId);
      if (row) {
        while (row.cells.length <= li) row.cells.push([]);
        const newId = 'b' + (++S_WORK.counter);
        row.cells[li].push({
          id: newId,
          x: text,
          t: type,
          s: 'none',
          linkedConcepts: linkedArr
        });
        break;
      }
    }
  }

  // Execute cross-task synchronization & multi-subject auto-expansion (Req 3 & 7)
  const { syncCount, autoAddedCount } = syncProjectAcrossMyWork(text, type, linkedArr);

  pushWorkHistory();
  renderWorkRoadmap();
  renderAllLearning();
  saveWorkState(true); // Save to browser & trigger real-time database sync

  let msg = `&#x2705; Saved "${text}"!`;
  if (syncCount > 1) msg += ` Synced ${syncCount} matching blocks.`;
  if (autoAddedCount > 0) msg += ` Auto-added to ${autoAddedCount} covered subject/level cells.`;
  showToast(msg);

  closeWorkDlg();
}

// Mode toggles
function setWorkMode(mode) {
  S_WORK.mode = mode;
  const banner = document.getElementById('work-mode-banner');
  const txt = document.getElementById('work-mode-text');
  if (mode === 'normal') {
    banner.classList.remove('show');
  } else {
    banner.classList.add('show');
    txt.textContent = 'Mode: ' + mode.toUpperCase() + ' (Click target item)';
  }
}
function toggleWorkMode(mode) {
  if (S_WORK.mode === mode) setWorkMode('normal');
  else setWorkMode(mode);
}

function onWorkCellClick(e, secId, rowId, li) {
  if (S_WORK.mode === 'add-block') {
    openAddWorkBlockDlg(e, rowId, li);
    setWorkMode('normal');
  }
}

function onWorkColClick(e, li) {
  if (S_WORK.mode === 'delete-col') {
    if (confirm(`Delete column ${S_WORK.levels[li]} from My Work?`)) {
      S_WORK.levels.splice(li, 1);
      for (const s of S_WORK.sections) {
        for (const r of s.rows) {
          if (r.cells && r.cells.length > li) r.cells.splice(li, 1);
          if (r.levelNames && r.levelNames.length > li) r.levelNames.splice(li, 1);
        }
      }
      pushWorkHistory();
      renderWorkRoadmap();
      saveWorkState(true);
    }
    setWorkMode('normal');
  } else if (S_WORK.mode === 'add-col') {
    const name = prompt('New column name:', 'L' + (S_WORK.levels.length + 1));
    if (name) {
      S_WORK.levels.splice(li + 1, 0, name);
      for (const s of S_WORK.sections) {
        for (const r of s.rows) {
          if (r.cells) r.cells.splice(li + 1, 0, []);
          if (r.levelNames) r.levelNames.splice(li + 1, 0, 'New Level');
        }
      }
      pushWorkHistory();
      renderWorkRoadmap();
      saveWorkState(true);
    }
    setWorkMode('normal');
  }
}

function delWorkRow(e, secId, ri) {
  e.stopPropagation();
  if (confirm('Delete this row?')) {
    const sec = S_WORK.sections.find(s => s.id === secId);
    if (sec) {
      sec.rows.splice(ri, 1);
      pushWorkHistory();
      renderWorkRoadmap();
      saveWorkState(true);
    }
  }
}

function editWorkLevelHeader(e, li) {
  e.stopPropagation();
  const cur = S_WORK.levels[li];
  const val = prompt('Edit Column Level Name:', cur);
  if (val && val.trim()) {
    S_WORK.levels[li] = val.trim();
    pushWorkHistory();
    renderWorkRoadmap();
    saveWorkState(true);
  }
}

function editWorkLevelName(e, secId, rowId, li) {
  e.stopPropagation();
  const sec = S_WORK.sections.find(s => s.id === secId);
  const row = sec ? sec.rows.find(r => r.id === rowId) : null;
  if (!row) return;
  const cur = (row.levelNames || [])[li] || '';
  const val = prompt('Edit Level Subtitle:', cur);
  if (val !== null) {
    if (!row.levelNames) row.levelNames = [];
    while (row.levelNames.length <= li) row.levelNames.push('');
    row.levelNames[li] = val.trim();
    pushWorkHistory();
    renderWorkRoadmap();
    saveWorkState(true);
  }
}

function editWorkColLabel(e, secId, rowId, colKey) {
  e.stopPropagation();
  const sec = S_WORK.sections.find(s => s.id === secId);
  const row = sec ? sec.rows.find(r => r.id === rowId) : null;
  if (!row) return;
  const cur = row[colKey] || '';
  const val = prompt('Edit row label:', cur);
  if (val !== null) {
    row[colKey] = val.trim();
    pushWorkHistory();
    renderWorkRoadmap();
    saveWorkState(true);
  }
}

let _workDragRow = null;
function onWorkRowDragStart(e, secId, rowId) {
  _workDragRow = { secId, rowId };
  e.dataTransfer.effectAllowed = 'move';
  e.stopPropagation();
}

// ============================================================
// BATCH DELETE ROWS & COLUMNS (Requirement 4)
// ============================================================
function openBatchDeleteColsModal() {
  const list = document.getElementById('batch-cols-list');
  list.innerHTML = S_WORK.levels.map((lvl, idx) => `
    <label style="display:flex;align-items:center;gap:10px;font-size:12px;cursor:pointer;padding:4px 6px;border-radius:4px;" onmouseover="this.style.background='rgba(255,255,255,0.05)'" onmouseout="this.style.background='none'">
      <input type="checkbox" class="batch-col-cb" data-idx="${idx}" />
      <span style="font-weight:700;color:var(--cc);min-width:40px;">${escapeHtml(lvl)}</span>
      <span style="color:var(--ts);font-size:11px;">(Column index: ${idx + 1})</span>
    </label>
  `).join('');
  document.getElementById('batch-cols-modal').classList.add('show');
}

function closeBatchDeleteColsModal() {
  document.getElementById('batch-cols-modal').classList.remove('show');
}

function toggleSelectAllCols() {
  const cbs = document.querySelectorAll('.batch-col-cb');
  const allChecked = Array.from(cbs).every(cb => cb.checked);
  cbs.forEach(cb => cb.checked = !allChecked);
}

function confirmBatchDeleteCols() {
  const checked = Array.from(document.querySelectorAll('.batch-col-cb:checked')).map(cb => parseInt(cb.dataset.idx));
  if (checked.length === 0) {
    alert('Please select at least one column to delete.');
    return;
  }
  if (!confirm(`Are you sure you want to delete ${checked.length} selected column(s)? This will delete all blocks within them.`)) return;

  // Delete in descending index order so subsequent indices stay valid
  checked.sort((a, b) => b - a);
  for (const idx of checked) {
    S_WORK.levels.splice(idx, 1);
    for (const sec of S_WORK.sections) {
      for (const row of sec.rows || []) {
        if (row.cells && row.cells.length > idx) row.cells.splice(idx, 1);
        if (row.levelNames && row.levelNames.length > idx) row.levelNames.splice(idx, 1);
      }
    }
  }

  pushWorkHistory();
  renderWorkRoadmap();
  saveWorkState(true);
  closeBatchDeleteColsModal();
  showToast(`&#x2705; Deleted ${checked.length} column(s) successfully!`);
}

function openBatchDeleteRowsModal() {
  const list = document.getElementById('batch-rows-list');
  let html = '';
  for (const sec of S_WORK.sections) {
    html += `<div style="font-size:11px;font-weight:700;color:#93c5fd;margin-top:6px;border-bottom:1px solid rgba(255,255,255,0.06);padding-bottom:2px;">${sec.icon} ${escapeHtml(sec.title)}</div>`;
    for (const row of sec.rows || []) {
      if (row.type === 'inh') continue;
      const label = (row.col1 + ' ' + (row.col2 || '')).trim() || row.id;
      const blockCount = (row.cells || []).reduce((acc, c) => acc + (c ? c.length : 0), 0);
      html += `
        <label style="display:flex;align-items:center;gap:10px;font-size:12px;cursor:pointer;padding:4px 6px;border-radius:4px;" onmouseover="this.style.background='rgba(255,255,255,0.05)'" onmouseout="this.style.background='none'">
          <input type="checkbox" class="batch-row-cb" data-sec="${sec.id}" data-row="${row.id}" />
          <span style="font-weight:600;color:#f1f5f9;flex:1;">${escapeHtml(label)}</span>
          <span style="color:var(--ts);font-size:11px;">(${blockCount} tasks)</span>
        </label>
      `;
    }
  }
  list.innerHTML = html;
  document.getElementById('batch-rows-modal').classList.add('show');
}

function closeBatchDeleteRowsModal() {
  document.getElementById('batch-rows-modal').classList.remove('show');
}

function toggleSelectAllRows() {
  const cbs = document.querySelectorAll('.batch-row-cb');
  const allChecked = Array.from(cbs).every(cb => cb.checked);
  cbs.forEach(cb => cb.checked = !allChecked);
}

function confirmBatchDeleteRows() {
  const checked = Array.from(document.querySelectorAll('.batch-row-cb:checked')).map(cb => ({
    secId: cb.dataset.sec,
    rowId: cb.dataset.row
  }));
  if (checked.length === 0) {
    alert('Please select at least one row to delete.');
    return;
  }
  if (!confirm(`Are you sure you want to delete ${checked.length} selected row(s)?`)) return;

  for (const { secId, rowId } of checked) {
    const sec = S_WORK.sections.find(s => s.id === secId);
    if (sec) {
      const idx = sec.rows.findIndex(r => r.id === rowId);
      if (idx !== -1) sec.rows.splice(idx, 1);
    }
  }

  pushWorkHistory();
  renderWorkRoadmap();
  saveWorkState(true);
  closeBatchDeleteRowsModal();
  showToast(`&#x2705; Deleted ${checked.length} row(s) successfully!`);
}

// ============================================================
// LEARNING ROADMAP IMPLEMENTATION (WITH PREREQ HOVER HIGHLIGHTING - Req 2)
// ============================================================
let S_LEARN = {
  activeCat: 'all',
  activeStatus: 'all',
  linkFilter: false,
  statusFilter: 'all',
  activeProp: 'all',
  activeSalary: 'all',
  searchQuery: ''
};

function getStatus(cid) {
  return STATUSES[cid] || 'none';
}

function setStatus(cid, st) {
  if (st === 'none') delete STATUSES[cid];
  else STATUSES[cid] = st;
  pushLearnHistory();
}

function cycleStatus(e, cid) {
  if (e) e.stopPropagation();
  const cur = getStatus(cid);
  const next = (cur === 'none') ? 'progress' : (cur === 'progress' ? 'done' : 'none');
  setStatus(cid, next);
  saveStatuses();
  renderGrid();
  updateStats();
}

function saveStatuses() {
  try {
    localStorage.setItem(LEARN_STATUS_KEY, JSON.stringify(STATUSES));
  } catch (e) {}
  try {
    localStorage.setItem('DS_LEARN_STATUSES_SYNC', JSON.stringify(STATUSES));
  } catch (e) {}
  idbSet(LEARN_STATUS_KEY, STATUSES);
  idbSet('DS_LEARN_STATUSES_SYNC', STATUSES);
  broadcastSystemEvent('LEARN_STATUS_UPDATED');
  scheduleWorkingAutoSave('Learning Roadmap');
}


// ============================================================
// LEARNING ROADMAP UNDO / REDO HISTORY ENGINE
// ============================================================
const H_LEARN = { stack: [], idx: -1 };

function pushLearnHistory() {
  const snap = {
    statuses: JSON.parse(JSON.stringify(STATUSES || {})),
    categories: JSON.parse(JSON.stringify(DATABASE.categories || [])),
    levels: JSON.parse(JSON.stringify(DATABASE.levels || [])),
    subheaders: JSON.parse(JSON.stringify(DATABASE.subheaders || {})),
    concepts: JSON.parse(JSON.stringify(DATABASE.concepts || []))
  };
  H_LEARN.stack.splice(H_LEARN.idx + 1);
  H_LEARN.stack.push(snap);
  if (H_LEARN.stack.length > 50) {
    H_LEARN.stack.shift();
  }
  H_LEARN.idx = H_LEARN.stack.length - 1;
  updateLearnUndoRedoBtns();
}

function undoLearning() {
  if (H_LEARN.idx <= 0) return;
  H_LEARN.idx--;
  const snap = H_LEARN.stack[H_LEARN.idx];
  applyLearnSnapshot(snap);
  updateLearnUndoRedoBtns();
  showToast('\u21B6 Undo applied in Learning Roadmap');
}

function redoLearning() {
  if (H_LEARN.idx >= H_LEARN.stack.length - 1) return;
  H_LEARN.idx++;
  const snap = H_LEARN.stack[H_LEARN.idx];
  applyLearnSnapshot(snap);
  updateLearnUndoRedoBtns();
  showToast('\u21B7 Redo applied in Learning Roadmap');
}

function applyLearnSnapshot(snap) {
  if (snap.statuses) {
    STATUSES = JSON.parse(JSON.stringify(snap.statuses));
    saveStatuses();
  }
  if (snap.categories) {
    DATABASE.categories = JSON.parse(JSON.stringify(snap.categories));
  }
  if (snap.levels) {
    DATABASE.levels = JSON.parse(JSON.stringify(snap.levels));
  }
  if (snap.subheaders) {
    DATABASE.subheaders = JSON.parse(JSON.stringify(snap.subheaders));
  }
  if (snap.concepts) {
    DATABASE.concepts = JSON.parse(JSON.stringify(snap.concepts));
    saveCustomConceptsState();
  }
  renderAllLearning();
}

function updateLearnUndoRedoBtns() {
  const uBtn = document.getElementById('learn-btn-undo');
  const rBtn = document.getElementById('learn-btn-redo');
  if (uBtn) uBtn.disabled = (H_LEARN.idx <= 0);
  if (rBtn) rBtn.disabled = (H_LEARN.idx >= H_LEARN.stack.length - 1);
}

// ============================================================
// LEARNING ROADMAP ADD / DELETE COLUMN & ROW FUNCTIONS
// ============================================================
function addLearnCol() {
  const nextNum = (DATABASE.levels || []).length + 1;
  const colName = prompt('New Level column name:', `Level ${nextNum}`);
  if (!colName || !colName.trim()) return;
  const newLvlId = 'L' + nextNum;
  if (!DATABASE.levels) DATABASE.levels = [];
  DATABASE.levels.push({ id: newLvlId, name: colName.trim() });
  
  if (!DATABASE.subheaders) DATABASE.subheaders = {};
  for (const cat of (DATABASE.categories || [])) {
    if (!DATABASE.subheaders[cat.id]) DATABASE.subheaders[cat.id] = [];
    DATABASE.subheaders[cat.id].push('Advanced Topics');
  }

  saveCustomConceptsState();
  pushLearnHistory();
  renderAllLearning();
  showToast(`&#x2705; Added column "${colName.trim()}" in Learning Roadmap`);
}

function openBatchDeleteLearnColsModal() {
  const list = document.getElementById('batch-learn-cols-list');
  if (!list) return;
  list.innerHTML = (DATABASE.levels || []).map((lvl, idx) => `
    <label style="display:flex;align-items:center;gap:10px;font-size:12px;cursor:pointer;padding:4px 6px;border-radius:4px;" onmouseover="this.style.background='rgba(255,255,255,0.05)'" onmouseout="this.style.background='none'">
      <input type="checkbox" class="batch-learn-col-cb" data-idx="${idx}" data-id="${lvl.id}" />
      <span style="font-weight:700;color:var(--cc);min-width:40px;">${escapeHtml(lvl.name || lvl.id)}</span>
      <span style="color:var(--ts);font-size:11px;">(Column ID: ${lvl.id})</span>
    </label>
  `).join('');
  document.getElementById('batch-learn-cols-modal').classList.add('show');
}

function closeBatchDeleteLearnColsModal() {
  const m = document.getElementById('batch-learn-cols-modal');
  if (m) m.classList.remove('show');
}

function toggleSelectAllLearnCols() {
  const cbs = document.querySelectorAll('.batch-learn-col-cb');
  const allChecked = Array.from(cbs).every(cb => cb.checked);
  cbs.forEach(cb => cb.checked = !allChecked);
}

function confirmBatchDeleteLearnCols() {
  const checked = Array.from(document.querySelectorAll('.batch-learn-col-cb:checked')).map(cb => ({
    idx: parseInt(cb.dataset.idx),
    id: cb.dataset.id
  }));
  if (checked.length === 0) {
    alert('Please select at least one column to delete.');
    return;
  }
  if (!confirm(`Are you sure you want to delete ${checked.length} selected column(s)? This will remove concepts in those columns.`)) return;

  checked.sort((a, b) => b.idx - a.idx);
  const deletedIds = new Set(checked.map(c => c.id));
  
  for (const c of checked) {
    DATABASE.levels.splice(c.idx, 1);
  }
  DATABASE.concepts = (DATABASE.concepts || []).filter(c => !deletedIds.has(c.level));

  saveCustomConceptsState();
  pushLearnHistory();
  renderAllLearning();
  closeBatchDeleteLearnColsModal();
  showToast(`&#x2705; Deleted ${checked.length} column(s) from Learning Roadmap.`);
}

function addLearnRow() {
  const name = prompt('New Track / Category name:', 'New Track');
  if (!name || !name.trim()) return;
  const slug = name.trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '') || ('cat_' + Date.now().toString(36));
  if (!DATABASE.categories) DATABASE.categories = [];
  DATABASE.categories.push({
    id: slug,
    name: name.trim(),
    icon: '&#x1F4DA;',
    color: '#38bdf8'
  });
  if (!DATABASE.subheaders) DATABASE.subheaders = {};
  DATABASE.subheaders[slug] = (DATABASE.levels || []).map(() => 'Core Concepts');

  saveCustomConceptsState();
  pushLearnHistory();
  renderAllLearning();
  showToast(`&#x2705; Added track "${name.trim()}" in Learning Roadmap`);
}

function openBatchDeleteLearnRowsModal() {
  const list = document.getElementById('batch-learn-rows-list');
  if (!list) return;
  list.innerHTML = (DATABASE.categories || []).map((cat, idx) => `
    <label style="display:flex;align-items:center;gap:10px;font-size:12px;cursor:pointer;padding:4px 6px;border-radius:4px;" onmouseover="this.style.background='rgba(255,255,255,0.05)'" onmouseout="this.style.background='none'">
      <input type="checkbox" class="batch-learn-row-cb" data-idx="${idx}" data-id="${cat.id}" />
      <span style="font-weight:700;color:var(--cc);min-width:40px;">${escapeHtml(cat.name)}</span>
      <span style="color:var(--ts);font-size:11px;">(ID: ${cat.id})</span>
    </label>
  `).join('');
  document.getElementById('batch-learn-rows-modal').classList.add('show');
}

function closeBatchDeleteLearnRowsModal() {
  const m = document.getElementById('batch-learn-rows-modal');
  if (m) m.classList.remove('show');
}

function toggleSelectAllLearnRows() {
  const cbs = document.querySelectorAll('.batch-learn-row-cb');
  const allChecked = Array.from(cbs).every(cb => cb.checked);
  cbs.forEach(cb => cb.checked = !allChecked);
}

function confirmBatchDeleteLearnRows() {
  const checked = Array.from(document.querySelectorAll('.batch-learn-row-cb:checked')).map(cb => ({
    idx: parseInt(cb.dataset.idx),
    id: cb.dataset.id
  }));
  if (checked.length === 0) {
    alert('Please select at least one row/category to delete.');
    return;
  }
  if (!confirm(`Are you sure you want to delete ${checked.length} selected row(s)? This will remove all concepts in those categories.`)) return;

  checked.sort((a, b) => b.idx - a.idx);
  const deletedCatIds = new Set(checked.map(c => c.id));
  
  for (const c of checked) {
    DATABASE.categories.splice(c.idx, 1);
  }
  DATABASE.concepts = (DATABASE.concepts || []).filter(c => !deletedCatIds.has(c.category));

  saveCustomConceptsState();
  pushLearnHistory();
  renderAllLearning();
  closeBatchDeleteLearnRowsModal();
  showToast(`&#x2705; Deleted ${checked.length} row(s) from Learning Roadmap.`);
}

function saveLearningStatus(triggerServer = true) {
  saveStatuses();
  if (triggerServer) {
    saveToDatabaseServer({ statuses: STATUSES });
  } else {
    showToast('&#x2705; Learning status saved!');
  }
}

function saveAllChanges(triggerServer = false) {
  saveStatuses();
  saveWorkState(false);
  if (triggerServer) {
    saveToDatabaseServer();
  } else {
    showToast('&#x2705; All changes saved successfully!');
  }
}

function resetToDefaults() {
  if (confirm('Reset learning progress to defaults?')) {
    STATUSES = JSON.parse(JSON.stringify(DATABASE.default_statuses || {}));
    saveStatuses();
    renderAllLearning();
    saveToDatabaseServer();
    showToast('Reset to defaults');
  }
}


function onSearchInput(e) {
  S_LEARN.searchQuery = (e.target.value || '').toLowerCase().trim();
  renderGrid();
}

// MULTI-SELECT FILTER ENGINE FOR LEARNING ROADMAP & MY WORK
const LEARN_MS_FILTERS = {
  prop: new Set(),
  salary: new Set()
};

const WORK_MS_FILTERS = {
  prop: new Set(),
  salary: new Set()
};

function toggleMsDropdown(dropdownId) {
  const dd = document.getElementById(dropdownId);
  if (!dd) return;
  const menu = dd.querySelector('.ms-popup');
  if (!menu) return;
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

// Learning Roadmap: Proportion
function msToggleLearnPropAll() {
  const dd = document.getElementById('ms-learn-prop');
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-learn-prop');
  const targetAll = !allCb.checked;
  allCb.checked = targetAll;

  LEARN_MS_FILTERS.prop.clear();
  dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]').forEach(cb => cb.checked = false);
  updateMsFilterBtnTitle('ms-learn-prop', LEARN_MS_FILTERS.prop, 'All Proportions');
  renderGrid();
  updateStats();
}

function msToggleLearnPropItem(val, event) {
  if (event && event.target.tagName !== 'INPUT') {
    const cb = event.currentTarget.querySelector('input[type="checkbox"]');
    if (cb) cb.checked = !cb.checked;
  }
  const dd = document.getElementById('ms-learn-prop');
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-learn-prop');
  const cbs = dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]');

  LEARN_MS_FILTERS.prop.clear();
  let anyChecked = false;
  cbs.forEach(cb => {
    if (cb.checked) {
      LEARN_MS_FILTERS.prop.add(cb.value);
      anyChecked = true;
    }
  });
  if (allCb) allCb.checked = !anyChecked;
  updateMsFilterBtnTitle('ms-learn-prop', LEARN_MS_FILTERS.prop, 'All Proportions');
  renderGrid();
  updateStats();
}

// Learning Roadmap: Salary
function msToggleLearnSalAll() {
  const dd = document.getElementById('ms-learn-salary');
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-learn-salary');
  const targetAll = !allCb.checked;
  allCb.checked = targetAll;

  LEARN_MS_FILTERS.salary.clear();
  dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]').forEach(cb => cb.checked = false);
  updateMsFilterBtnTitle('ms-learn-salary', LEARN_MS_FILTERS.salary, 'All Salaries');
  renderGrid();
  updateStats();
}

function msToggleLearnSalItem(val, event) {
  if (event && event.target.tagName !== 'INPUT') {
    const cb = event.currentTarget.querySelector('input[type="checkbox"]');
    if (cb) cb.checked = !cb.checked;
  }
  const dd = document.getElementById('ms-learn-salary');
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-learn-salary');
  const cbs = dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]');

  LEARN_MS_FILTERS.salary.clear();
  let anyChecked = false;
  cbs.forEach(cb => {
    if (cb.checked) {
      LEARN_MS_FILTERS.salary.add(cb.value);
      anyChecked = true;
    }
  });
  if (allCb) allCb.checked = !anyChecked;
  updateMsFilterBtnTitle('ms-learn-salary', LEARN_MS_FILTERS.salary, 'All Salaries');
  renderGrid();
  updateStats();
}

// My Work: Proportion
function msToggleWorkPropAll() {
  const dd = document.getElementById('ms-work-prop');
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-work-prop');
  const targetAll = !allCb.checked;
  allCb.checked = targetAll;

  WORK_MS_FILTERS.prop.clear();
  dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]').forEach(cb => cb.checked = false);
  updateMsFilterBtnTitle('ms-work-prop', WORK_MS_FILTERS.prop, 'All Proportions');
  renderWorkRoadmap();
}

function msToggleWorkPropItem(val, event) {
  if (event && event.target.tagName !== 'INPUT') {
    const cb = event.currentTarget.querySelector('input[type="checkbox"]');
    if (cb) cb.checked = !cb.checked;
  }
  const dd = document.getElementById('ms-work-prop');
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-work-prop');
  const cbs = dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]');

  WORK_MS_FILTERS.prop.clear();
  let anyChecked = false;
  cbs.forEach(cb => {
    if (cb.checked) {
      WORK_MS_FILTERS.prop.add(cb.value);
      anyChecked = true;
    }
  });
  if (allCb) allCb.checked = !anyChecked;
  updateMsFilterBtnTitle('ms-work-prop', WORK_MS_FILTERS.prop, 'All Proportions');
  renderWorkRoadmap();
}

// My Work: Salary
function msToggleWorkSalAll() {
  const dd = document.getElementById('ms-work-salary');
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-work-salary');
  const targetAll = !allCb.checked;
  allCb.checked = targetAll;

  WORK_MS_FILTERS.salary.clear();
  dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]').forEach(cb => cb.checked = false);
  updateMsFilterBtnTitle('ms-work-salary', WORK_MS_FILTERS.salary, 'All Salaries');
  renderWorkRoadmap();
}

function msToggleWorkSalItem(val, event) {
  if (event && event.target.tagName !== 'INPUT') {
    const cb = event.currentTarget.querySelector('input[type="checkbox"]');
    if (cb) cb.checked = !cb.checked;
  }
  const dd = document.getElementById('ms-work-salary');
  if (!dd) return;
  const allCb = dd.querySelector('#cb-all-work-salary');
  const cbs = dd.querySelectorAll('.ms-opt:not(.ms-opt-all) input[type="checkbox"]');

  WORK_MS_FILTERS.salary.clear();
  let anyChecked = false;
  cbs.forEach(cb => {
    if (cb.checked) {
      WORK_MS_FILTERS.salary.add(cb.value);
      anyChecked = true;
    }
  });
  if (allCb) allCb.checked = !anyChecked;
  updateMsFilterBtnTitle('ms-work-salary', WORK_MS_FILTERS.salary, 'All Salaries');
  renderWorkRoadmap();
}

const PROP_LABELS = {
  high: 'High Demand (≥12%)',
  mid: 'Moderate (6%-12%)',
  low: 'Niche (<6%)'
};

const SAL_LABELS = {
  lt60: '< €60k',
  '60-80': '€60k - €80k',
  '80-100': '€80k - €100k',
  '100-120': '€100k - €120k',
  gt120: '> €120k'
};

function updateMsFilterBtnTitle(ddId, filterSet, defaultLabel) {
  const dd = document.getElementById(ddId);
  if (!dd) return;
  const btn = dd.querySelector('.filter-select-btn');
  const textEl = dd.querySelector('.ms-btn-text');
  const count = filterSet.size;

  if (count === 0) {
    textEl.textContent = defaultLabel;
    btn.classList.remove('active');
  } else if (count === 1) {
    const val = Array.from(filterSet)[0];
    textEl.textContent = PROP_LABELS[val] || SAL_LABELS[val] || val;
    btn.classList.add('active');
  } else {
    const val = Array.from(filterSet)[0];
    const lbl = PROP_LABELS[val] || SAL_LABELS[val] || val;
    textEl.textContent = lbl + ' (+' + (count - 1) + ')';
    btn.classList.add('active');
  }
}

function filterCategory(catId) {
  S_LEARN.activeCat = catId;
  const pills = document.querySelectorAll('#track-filter-bar .track-pill');
  pills.forEach(p => p.classList.remove('active'));
  const el = document.getElementById('tp-' + catId);
  if (el) el.classList.add('active');
  renderGrid();
  updateStats();
}

function filterLearnCard(type) {
  if (type === 'all') {
    S_LEARN.linkFilter = false;
    S_LEARN.statusFilter = 'all';
  } else if (type === 'linked') {
    S_LEARN.linkFilter = !S_LEARN.linkFilter;
  } else {
    // 'done', 'progress', 'none'
    if (S_LEARN.statusFilter === type) {
      S_LEARN.statusFilter = 'all';
    } else {
      S_LEARN.statusFilter = type;
    }
  }
  renderGrid();
  updateStats();
}

function filterCategoryStatus(st) {
  filterLearnCard(st);
}

function renderCategoryFilters() {
  const bar = document.getElementById('track-filter-bar');
  if (!bar) return;
  const totalCount = (DATABASE && DATABASE.concepts) ? DATABASE.concepts.length : 0;
  const cats = [{ id: 'all', name: `All Tracks (${totalCount})`, icon: '&#x1F30C;' }, ...(DATABASE.categories || [])];
  bar.innerHTML = cats.map(c => `
    <div class="track-pill ${S_LEARN.activeCat === c.id ? 'active' : ''}" id="tp-${c.id}" onclick="filterCategory('${c.id}')">
      ${c.icon || ''} ${escapeHtml(c.name)}
    </div>
  `).join('');
}

function renderLearnLevelBar() {
  const lb = document.getElementById('level-bar');
  if (!lb) return;
  const levels = DATABASE.levels || [];
  lb.style.gridTemplateColumns = '150px repeat(' + levels.length + ', minmax(160px, 1fr))';
  lb.innerHTML = '<div style="font-size:9.5px;font-weight:700;color:var(--ts);padding:8px 10px;text-transform:uppercase;">Curriculum Track</div>' +
    levels.map((lvl, i) => {
      const colIdx = (i % 5) + 1;
      return `<div style="padding:10px 14px;text-align:center;border-left:1px solid var(--bdr);">
        <span style="font-family:'Outfit',sans-serif;font-size:11px;font-weight:700;color:var(--l${colIdx});">${escapeHtml(lvl.name)}</span>
      </div>`;
    }).join('');
}

// PREREQUISITE & DOWNSTREAM HOVER HIGHLIGHTING
function onBlockHover(cid) {
  const target = DATABASE.concepts.find(c => c.id === cid);
  if (!target) return;

  document.body.classList.add('highlighting');

  const prereqIds = new Set(target.prerequisites || []);
  const extendedIds = new Set(
    (DATABASE.concepts || []).filter(c => (c.prerequisites || []).includes(cid) || (target.extended || []).includes(c.id)).map(c => c.id)
  );

  document.querySelectorAll('.concept-block').forEach(b => {
    const bid = b.getAttribute('data-id');
    if (bid === cid) {
      b.classList.add('hl-target');
      b.classList.remove('hl-dimmed');
      b.style.setProperty('outline', '2.5px solid #ffffff', 'important');
      b.style.setProperty('box-shadow', '0 0 18px rgba(255,255,255,0.7)', 'important');
      b.style.setProperty('z-index', '35', 'important');
      b.style.removeProperty('opacity');
      if (b.dataset.baseBg) {
        b.style.setProperty('background', b.dataset.baseBg, 'important');
      }
    } else if (prereqIds.has(bid)) {
      b.classList.add('hl-prereq');
      b.classList.remove('hl-dimmed');
      b.style.setProperty('outline', '2.5px solid #ef4444', 'important');
      b.style.setProperty('border-color', '#ef4444', 'important');
      b.style.setProperty('background', 'rgba(239, 68, 68, 0.28)', 'important');
      b.style.setProperty('box-shadow', '0 0 14px rgba(239, 68, 68, 0.65)', 'important');
      b.style.setProperty('z-index', '30', 'important');
      b.style.removeProperty('opacity');
    } else if (extendedIds.has(bid)) {
      b.classList.add('hl-extended');
      b.classList.remove('hl-dimmed');
      b.style.setProperty('outline', '2.5px solid #10b981', 'important');
      b.style.setProperty('border-color', '#10b981', 'important');
      b.style.setProperty('background', 'rgba(16, 185, 129, 0.28)', 'important');
      b.style.setProperty('box-shadow', '0 0 14px rgba(16, 185, 129, 0.65)', 'important');
      b.style.setProperty('z-index', '30', 'important');
      b.style.removeProperty('opacity');
    } else {
      b.classList.add('hl-dimmed');
      b.style.setProperty('opacity', '0.45', 'important');
    }
  });
}

function onBlockUnhover() {
  document.body.classList.remove('highlighting');
  document.querySelectorAll('.concept-block').forEach(b => {
    b.classList.remove('hl-target', 'hl-prereq', 'hl-extended', 'hl-dimmed');
    b.style.removeProperty('outline');
    b.style.removeProperty('z-index');
    b.style.removeProperty('opacity');
    if (b.dataset.baseBg) {
      b.style.setProperty('background', b.dataset.baseBg, 'important');
    }
    if (b.dataset.baseBdr) {
      b.style.setProperty('border-color', b.dataset.baseBdr, 'important');
    }
    if (b.dataset.baseShadow) {
      b.style.setProperty('box-shadow', b.dataset.baseShadow, 'important');
    }
  });
}

let _draggedConceptId = null;

function onConceptBlockDragStart(e, cid) {
  _draggedConceptId = cid;
  e.dataTransfer.setData('text/plain', cid);
  e.dataTransfer.effectAllowed = 'move';
  const el = e.currentTarget;
  if (el) el.classList.add('dragging');
}

function onConceptBlockDragEnd(e) {
  _draggedConceptId = null;
  const el = e.currentTarget;
  if (el) el.classList.remove('dragging');
  document.querySelectorAll('.track-level-cell').forEach(c => c.classList.remove('drag-target-over'));
}

function onConceptCellDragOver(e) {
  e.preventDefault();
  e.dataTransfer.dropEffect = 'move';
  e.currentTarget.classList.add('drag-target-over');
}

function onConceptCellDragLeave(e) {
  e.currentTarget.classList.remove('drag-target-over');
}

function onConceptCellDrop(e, targetCatId, targetLvlId) {
  e.preventDefault();
  e.currentTarget.classList.remove('drag-target-over');
  const cid = e.dataTransfer.getData('text/plain') || _draggedConceptId;
  if (!cid) return;

  const concept = DATABASE.concepts.find(c => c.id === cid);
  if (!concept) return;

  if (concept.category === targetCatId && concept.level === targetLvlId) return;

  concept.category = targetCatId;
  concept.level = targetLvlId;

  saveCustomConceptsState();
  pushLearnHistory();
  renderGrid();
  updateStats();
  showToast(`Moved "${concept.name}" to ${targetCatId} &middot; ${targetLvlId}`);
}


// ============================================================
// INTERACTIVE COLOR SCALE FILTER ENGINE
// ============================================================
let COLOR_SCALE_FILTER = null;

function onColorScaleHover(e) {
  const bar = document.getElementById('color-scale-bar');
  if (!bar) return;
  const rect = bar.getBoundingClientRect();
  const pct = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));

  const allDemandPosts = (DATABASE.concepts || []).map(c => (getConceptMarketDemand(c.name, c.id).posts || 0));
  const maxPosts = Math.max(...allDemandPosts, 30);
  const hoverPosts = Math.round(pct * maxPosts);

  const tip = document.getElementById('color-scale-hover-tip');
  if (tip) {
    tip.style.left = (pct * 100) + '%';
    tip.textContent = `${hoverPosts} positions`;
    tip.style.display = 'block';
  }
  const hoverVal = document.getElementById('color-scale-hover-val');
  if (hoverVal) {
    hoverVal.textContent = `(~${hoverPosts} pos)`;
    hoverVal.style.display = 'inline';
  }
}

function onColorScaleLeave() {
  const tip = document.getElementById('color-scale-hover-tip');
  if (tip) tip.style.display = 'none';
  const hoverVal = document.getElementById('color-scale-hover-val');
  if (hoverVal) hoverVal.style.display = 'none';
}

function onColorScaleClick(e) {
  const bar = document.getElementById('color-scale-bar');
  if (!bar) return;
  const rect = bar.getBoundingClientRect();
  const pct = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));

  const allDemandPosts = (DATABASE.concepts || []).map(c => (getConceptMarketDemand(c.name, c.id).posts || 0));
  const maxPosts = Math.max(...allDemandPosts, 30);
  const targetPosts = Math.round(pct * maxPosts);

  COLOR_SCALE_FILTER = {
    active: true,
    targetPosts: targetPosts,
    pct: pct,
    maxPosts: maxPosts
  };

  const marker = document.getElementById('color-scale-marker');
  if (marker) {
    marker.style.left = (pct * 100) + '%';
    marker.style.display = 'block';
  }

  const badge = document.getElementById('color-scale-active-badge');
  const badgeText = document.getElementById('color-scale-badge-text');
  if (badge && badgeText) {
    badgeText.textContent = `Filtered: ~${targetPosts} positions`;
    badge.style.display = 'inline-flex';
  }

  renderGrid();
  updateStats();
}

function clearColorScaleFilter(e) {
  if (e) e.stopPropagation();
  COLOR_SCALE_FILTER = null;
  const marker = document.getElementById('color-scale-marker');
  if (marker) marker.style.display = 'none';
  const badge = document.getElementById('color-scale-active-badge');
  if (badge) badge.style.display = 'none';

  renderGrid();
  updateStats();
}

function renderGrid() {
  const container = document.getElementById('grid-container');
  if (!container) return;

  // Precompute min and max market posts ONCE at the top of renderGrid (Instant O(1) performance!)
  const allDemandPosts = (DATABASE.concepts || []).map(c => (getConceptMarketDemand(c.name, c.id).posts || 0));
  const maxMarketPosts = Math.max(...allDemandPosts, 1);
  const minMarketPosts = Math.min(...allDemandPosts, 0);
  const postRange = Math.max(1, maxMarketPosts - minMarketPosts);

  const conceptToWork = getConceptToWorkMap();
  const cats = DATABASE.categories || [];
  const levels = DATABASE.levels || [];
  const subheads = DATABASE.subheaders || {};
  const query = S_LEARN.searchQuery;

  let html = '';

  for (const cat of cats) {
    if (S_LEARN.activeCat !== 'all' && S_LEARN.activeCat !== cat.id) continue;

    html += `<div class="track-row" id="track-${cat.id}" style="grid-template-columns: 150px repeat(${levels.length}, minmax(160px, 1fr));">`;
    html += `<div class="track-label-cell" style="border-left: 4px solid ${cat.color || '#94a3b8'};">
      <span style="font-size:22px;">${cat.icon || '&#x1F4DA;'}</span>
      <span class="tl-title">${escapeHtml(cat.name)}</span>
      <span class="tl-count">${(DATABASE.concepts.filter(c => c.category === cat.id)).length} concepts</span>
    </div>`;

    for (let li = 0; li < levels.length; li++) {
      const lvl = levels[li];
      const cellConcepts = (DATABASE.concepts || []).filter(c => c.category === cat.id && c.level === lvl.id);
      const sub = (subheads[cat.id] || [])[li] || 'Core Concepts';

      html += `<div class="track-level-cell a${li+1}" ondragover="onConceptCellDragOver(event)" ondragleave="onConceptCellDragLeave(event)" ondrop="onConceptCellDrop(event, '${cat.id}', '${lvl.id}')">
        <div class="cell-subhead">${escapeHtml(sub)}</div>`;

      for (const concept of cellConcepts) {
        const st = getStatus(concept.id);
        const linkedWork = conceptToWork[concept.id] || [];
        const isLinked = linkedWork.length > 0;

        if (query && !concept.name.toLowerCase().includes(query) && !concept.id.toLowerCase().includes(query)) continue;
        
        // Summary connection link & status filters
        if (S_LEARN.linkFilter && !isLinked) continue;
        if (S_LEARN.statusFilter && S_LEARN.statusFilter !== 'all' && st !== S_LEARN.statusFilter) continue;

        // Market demand: posts, proportion, average salary
        const demand = getConceptMarketDemand(concept.name, concept.id);

        // Proportion multi-select filter in Learning Roadmap
        if (LEARN_MS_FILTERS.prop.size > 0) {
          let matchedProp = false;
          if (LEARN_MS_FILTERS.prop.has('high') && demand.proportion >= 12) matchedProp = true;
          if (LEARN_MS_FILTERS.prop.has('mid') && demand.proportion >= 6 && demand.proportion < 12) matchedProp = true;
          if (LEARN_MS_FILTERS.prop.has('low') && demand.proportion < 6) matchedProp = true;
          if (!matchedProp) continue;
        }

        // Salary range multi-select filter in Learning Roadmap
        if (LEARN_MS_FILTERS.salary.size > 0) {
          const sal = demand.avgSalary || 85000;
          let matchedSal = false;
          if (LEARN_MS_FILTERS.salary.has('lt60') && sal < 60000) matchedSal = true;
          if (LEARN_MS_FILTERS.salary.has('60-80') && sal >= 60000 && sal < 80000) matchedSal = true;
          if (LEARN_MS_FILTERS.salary.has('80-100') && sal >= 80000 && sal < 100000) matchedSal = true;
          if (LEARN_MS_FILTERS.salary.has('100-120') && sal >= 100000 && sal < 120000) matchedSal = true;
          if (LEARN_MS_FILTERS.salary.has('gt120') && sal >= 120000) matchedSal = true;
          if (!matchedSal) continue;
        }

        // Color Scale Interactive Filter
        if (typeof COLOR_SCALE_FILTER !== 'undefined' && COLOR_SCALE_FILTER && COLOR_SCALE_FILTER.active) {
          const target = COLOR_SCALE_FILTER.targetPosts;
          const pCount = demand.posts || 0;
          const tol = (target <= 2) ? 1 : 2;
          if (Math.abs(pCount - target) > tol) continue;
        }

        const linkedBadge = isLinked ?
          `<span class="work-link-badge" title="${linkedWork.map(w=>w.text).join(', ')}">&#x1F4BC; ${linkedWork.length} Work</span>` : '';

        const salaryBadge = demand.posts > 0 ? 
          `<span class="work-link-badge salary-badge" style="background:rgba(16,185,129,0.18);border-color:rgba(16,185,129,0.4);color:#6ee7b7;" title="ATS Benchmark Salary: &euro;${demand.avgSalary.toLocaleString()}/yr (${demand.posts} posts)">&#x1F4B6; &euro;${Math.round(demand.avgSalary/1000)}k</span>` : '';
        
        // Requirement 2: Continuous color scale for each proper noun block
        // Normalized continuous scalar t in [0.0, 1.0] across all 441 concepts
        const posts = demand.posts || 0;
        const t = Math.max(0, Math.min(1, (posts - minMarketPosts) / postRange));

        // Continuous smooth perceptual color scale:
        // t = 0.0: Deep sleek dark slate-navy (15, 23, 42)
        // t = 0.5: Rich royal deep sapphire (29, 78, 216)
        // t = 1.0: Luminous electric azure-cyan (14, 165, 233)
        let bgR, bgG, bgB;
        if (t < 0.5) {
          const k = t / 0.5;
          bgR = Math.round(15 + k * (29 - 15));
          bgG = Math.round(23 + k * (78 - 23));
          bgB = Math.round(42 + k * (216 - 42));
        } else {
          const k = (t - 0.5) / 0.5;
          bgR = Math.round(29 + k * (14 - 29));
          bgG = Math.round(78 + k * (165 - 78));
          bgB = Math.round(216 + k * (233 - 216));
        }

        // Requirement 2: High-contrast clear border, especially when the block is bright!
        const bdrR = Math.round(80 + t * (56 - 80));
        const bdrG = Math.round(120 + t * (210 - 120));
        const bdrB = Math.round(160 + t * (255 - 160));
        const bdrAlpha = Math.min(1.0, 0.45 + t * 0.55).toFixed(2);

        const glowBlur = Math.round(t * 16);
        const glowAlpha = (t * 0.50).toFixed(2);

        // 1.5px crisp solid border with dual shadow separating card from adjacent blocks
        const customStyle = `background: rgba(${bgR}, ${bgG}, ${bgB}, 0.92) !important; border: 1.5px solid rgba(${bdrR}, ${bdrG}, ${bdrB}, ${bdrAlpha}) !important; box-shadow: 0 0 0 1px rgba(0,0,0,0.4), 0 3px ${glowBlur + 4}px rgba(56, 189, 248, ${glowAlpha});`;

        const baseShadow = `0 0 0 1px rgba(0,0,0,0.4), 0 3px ${glowBlur + 4}px rgba(56, 189, 248, ${glowAlpha})`;
        const baseBg = `rgba(${bgR}, ${bgG}, ${bgB}, 0.92)`;
        const baseBdr = `rgba(${bdrR}, ${bdrG}, ${bdrB}, ${bdrAlpha})`;

        html += `
          <div class="concept-block ${isLinked ? 'has-linked-work' : ''}"
               data-id="${concept.id}" data-status="${st}"
               data-base-bg="${baseBg}"
               data-base-bdr="${baseBdr}"
               data-base-shadow="${baseShadow}"
               draggable="true"
               ondragstart="onConceptBlockDragStart(event, '${concept.id}')"
               ondragend="onConceptBlockDragEnd(event)"
               style="${customStyle}"
               onmouseenter="onBlockHover('${concept.id}')"
               onmouseleave="onBlockUnhover()"
               onclick="openConceptModal('${concept.id}')">
            <span class="rel-badge badge-prereq">&#x25C0; Prerequisite</span>
            <span class="rel-badge badge-extended">&#x25B6; Unlocks</span>
            ${(linkedBadge || salaryBadge) ? `<div style="display:flex;gap:3px;align-items:center;flex-wrap:wrap;margin-bottom:2px;">${linkedBadge}${salaryBadge}</div>` : ''}
            <div class="cb-header">
              <span class="cb-name">${cleanCardName(concept.name)}</span>
              <span class="cb-status" data-status="${st}" onclick="cycleStatus(event, '${concept.id}')" title="Click to cycle status"></span>
            </div>
          </div>
        `;
      }

      html += `</div>`;
    }

    html += `</div>`;
  }

  container.innerHTML = html;
  updateStats();
}


function updateStats() {
  const allConcepts = DATABASE.concepts || [];
  const conceptToWork = getConceptToWorkMap();

  // Filter concepts by track, proportion, and salary range
  let concepts = allConcepts;
  if (S_LEARN.activeCat && S_LEARN.activeCat !== 'all') {
    concepts = concepts.filter(c => c.category === S_LEARN.activeCat);
  }

  if (typeof LEARN_MS_FILTERS !== 'undefined' && LEARN_MS_FILTERS.prop && LEARN_MS_FILTERS.prop.size > 0) {
    concepts = concepts.filter(c => {
      const dem = getConceptMarketDemand(c.name, c.id);
      if (LEARN_MS_FILTERS.prop.has('high') && dem.proportion >= 12) return true;
      if (LEARN_MS_FILTERS.prop.has('mid') && dem.proportion >= 6 && dem.proportion < 12) return true;
      if (LEARN_MS_FILTERS.prop.has('low') && dem.proportion < 6) return true;
      return false;
    });
  } else if (S_LEARN.activeProp && S_LEARN.activeProp !== 'all') {
    concepts = concepts.filter(c => {
      const dem = getConceptMarketDemand(c.name, c.id);
      if (S_LEARN.activeProp === 'high') return dem.proportion >= 12;
      if (S_LEARN.activeProp === 'mid') return dem.proportion >= 6 && dem.proportion < 12;
      if (S_LEARN.activeProp === 'low') return dem.proportion < 6;
      return true;
    });
  }

  if (typeof LEARN_MS_FILTERS !== 'undefined' && LEARN_MS_FILTERS.salary && LEARN_MS_FILTERS.salary.size > 0) {
    concepts = concepts.filter(c => {
      const dem = getConceptMarketDemand(c.name, c.id);
      const sal = dem.avgSalary || 85000;
      if (LEARN_MS_FILTERS.salary.has('lt60') && sal < 60000) return true;
      if (LEARN_MS_FILTERS.salary.has('60-80') && sal >= 60000 && sal < 80000) return true;
      if (LEARN_MS_FILTERS.salary.has('80-100') && sal >= 80000 && sal < 100000) return true;
      if (LEARN_MS_FILTERS.salary.has('100-120') && sal >= 100000 && sal < 120000) return true;
      if (LEARN_MS_FILTERS.salary.has('gt120') && sal >= 120000) return true;
      return false;
    });
  }

  // Color Scale Filter in updateStats
  if (typeof COLOR_SCALE_FILTER !== 'undefined' && COLOR_SCALE_FILTER && COLOR_SCALE_FILTER.active) {
    const target = COLOR_SCALE_FILTER.targetPosts;
    const tol = (target <= 2) ? 1 : 2;
    concepts = concepts.filter(c => {
      const dem = getConceptMarketDemand(c.name, c.id);
      return Math.abs((dem.posts || 0) - target) <= tol;
    });
  } else if (S_LEARN.activeSalary && S_LEARN.activeSalary !== 'all') {
    concepts = concepts.filter(c => {
      const dem = getConceptMarketDemand(c.name, c.id);
      const sal = dem.avgSalary || 85000;
      if (S_LEARN.activeSalary === 'lt60') return sal < 60000;
      if (S_LEARN.activeSalary === '60-80') return sal >= 60000 && sal < 80000;
      if (S_LEARN.activeSalary === '80-100') return sal >= 80000 && sal < 100000;
      if (S_LEARN.activeSalary === '100-120') return sal >= 100000 && sal < 120000;
      if (S_LEARN.activeSalary === 'gt120') return sal >= 120000;
      return true;
    });
  }

  const totalAll = concepts.length;
  let allDone = 0, allProg = 0, allNone = 0, allLinked = 0;
  let linkedDone = 0, linkedProg = 0, linkedNone = 0;

  concepts.forEach(c => {
    const st = getStatus(c.id);
    const isLinked = (conceptToWork[c.id] && conceptToWork[c.id].length > 0);
    if (st === 'done') allDone++;
    else if (st === 'progress') allProg++;
    else allNone++;

    if (isLinked) {
      allLinked++;
      if (st === 'done') linkedDone++;
      else if (st === 'progress') linkedProg++;
      else linkedNone++;
    }
  });

  let dispTotal, dispDone, dispProg, dispNone, dispLinked;

  if (S_LEARN.linkFilter && S_LEARN.statusFilter === 'all') {
    dispTotal = allLinked;
    dispLinked = allLinked;
    dispDone = linkedDone;
    dispProg = linkedProg;
    dispNone = linkedNone;
  } else if (S_LEARN.linkFilter && S_LEARN.statusFilter !== 'all') {
    const matched = (S_LEARN.statusFilter === 'done') ? linkedDone : (S_LEARN.statusFilter === 'progress' ? linkedProg : linkedNone);
    dispTotal = matched;
    dispLinked = allLinked;
    dispDone = (S_LEARN.statusFilter === 'done') ? linkedDone : 0;
    dispProg = (S_LEARN.statusFilter === 'progress') ? linkedProg : 0;
    dispNone = (S_LEARN.statusFilter === 'none') ? linkedNone : 0;
  } else if (!S_LEARN.linkFilter && S_LEARN.statusFilter !== 'all') {
    const stTotal = (S_LEARN.statusFilter === 'done') ? allDone : (S_LEARN.statusFilter === 'progress' ? allProg : allNone);
    const stLinked = (S_LEARN.statusFilter === 'done') ? linkedDone : (S_LEARN.statusFilter === 'progress' ? linkedProg : linkedNone);
    dispTotal = stTotal;
    dispDone = (S_LEARN.statusFilter === 'done') ? allDone : 0;
    dispProg = (S_LEARN.statusFilter === 'progress') ? allProg : 0;
    dispNone = (S_LEARN.statusFilter === 'none') ? allNone : 0;
    dispLinked = stLinked;
  } else {
    dispTotal = totalAll;
    dispDone = allDone;
    dispProg = allProg;
    dispNone = allNone;
    dispLinked = allLinked;
  }

  const elTotal = document.getElementById('stat-total');
  const elDone = document.getElementById('stat-done');
  const elProg = document.getElementById('stat-progress');
  const elNone = document.getElementById('stat-none');
  const elLinked = document.getElementById('stat-linked');

  if (elTotal) elTotal.textContent = dispTotal;
  if (elDone) elDone.textContent = dispDone;
  if (elProg) elProg.textContent = dispProg;
  if (elNone) elNone.textContent = dispNone;
  if (elLinked) elLinked.textContent = dispLinked;

  const cTotal = document.getElementById('stat-card-total');
  const cDone = document.getElementById('stat-card-done');
  const cProg = document.getElementById('stat-card-progress');
  const cNone = document.getElementById('stat-card-none');
  const cLinked = document.getElementById('stat-card-linked');

  if (cTotal) cTotal.classList.toggle('active', !S_LEARN.linkFilter && S_LEARN.statusFilter === 'all');
  if (cDone) cDone.classList.toggle('active', S_LEARN.statusFilter === 'done');
  if (cProg) cProg.classList.toggle('active', S_LEARN.statusFilter === 'progress');
  if (cNone) cNone.classList.toggle('active', S_LEARN.statusFilter === 'none');
  if (cLinked) cLinked.classList.toggle('active', S_LEARN.linkFilter);
}


function renderAllLearning() {
  renderCategoryFilters();
  renderLearnLevelBar();
  renderGrid();
}

// ============================================================
// ============================================================
// CONCEPT MODAL (FULLY EDITABLE - Requirements 1 & 2)
// ============================================================
let _currentModalCid = null;
let _modalPrereqs = new Set();
let _modalUnlocks = new Set();

function openConceptModal(cid) {
  _currentModalCid = cid;
  let concept = DATABASE.concepts.find(c => c.id === cid);
  if (!concept) {
    concept = DATABASE.concepts.find(c => (c.id || '').toLowerCase() === (cid || '').toLowerCase() || (c.name || '').toLowerCase() === (cid || '').toLowerCase());
  }
  if (!concept && DATABASE.external_foundations && DATABASE.external_foundations[cid]) {
    openFoundationModal(cid);
    return;
  }
  if (!concept) {
    console.warn("Concept not found for modal:", cid);
    return;
  }
  const sec = concept.sections || {};
  if (!concept && DATABASE.external_foundations && DATABASE.external_foundations[cid]) {
    openFoundationModal(cid);
    return;
  }
  if (!concept) {
    concept = DATABASE.concepts.find(c => (c.id || '').toLowerCase() === (cid || '').toLowerCase() || (c.name || '').toLowerCase() === (cid || '').toLowerCase());
  }
  if (!concept) {
    console.warn("Concept not found for modal:", cid);
    return;
  }

  _modalPrereqs = new Set(concept.prerequisites || []);
  _modalUnlocks = new Set(concept.extended || []);

  // Title: Editable input
  const titleEl = document.getElementById('modal-title');
  if (titleEl) {
    titleEl.innerHTML = `<input type="text" id="edit-modal-name" value="${escapeHtml(concept.name)}" style="width:100%;font-family:'Outfit',sans-serif;font-size:18px;font-weight:800;color:#fff;background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.2);border-radius:6px;padding:6px 12px;outline:none;" title="Edit Proper Noun Title"/>`;
  }

  // Category and Level selectors
  const catBadge = document.getElementById('modal-cat-badge');
  if (catBadge) {
    const cats = DATABASE.categories || [];
    catBadge.innerHTML = `<label style="font-size:10px;color:var(--ts);margin-right:4px;">TRACK:</label><select id="edit-modal-cat" style="background:#0f172a;border:1px solid rgba(96,165,250,0.4);color:#93c5fd;font-weight:700;font-size:11px;padding:3px 8px;border-radius:6px;outline:none;cursor:pointer;">
      ${cats.map(c => `<option value="${c.id}" ${c.id===concept.category?'selected':''}>${escapeHtml(c.name)}</option>`).join('')}
    </select>`;
  }

  const lvlBadge = document.getElementById('modal-level-badge');
  if (lvlBadge) {
    const levels = DATABASE.levels || [];
    lvlBadge.innerHTML = `<label style="font-size:10px;color:var(--ts);margin-right:4px;">LEVEL:</label><select id="edit-modal-level" style="background:#0f172a;border:1px solid rgba(196,181,253,0.4);color:#c4b5fd;font-weight:700;font-size:11px;padding:3px 8px;border-radius:6px;outline:none;cursor:pointer;">
      ${levels.map(l => `<option value="${l.id}" ${l.id===concept.level?'selected':''}>${escapeHtml(l.name)}</option>`).join('')}
    </select>`;
  }

  const st = getStatus(cid);
  const stBtn = document.getElementById('modal-status-btn');
  if (stBtn) {
    stBtn.innerHTML = `
      <select id="edit-modal-status" style="background:#0f172a;border:1px solid rgba(255,255,255,0.25);color:${st==='done'?'#4ade80':(st==='progress'?'#fbbf24':'#94a3b8')};font-weight:700;font-size:11px;padding:3px 8px;border-radius:6px;outline:none;cursor:pointer;" onchange="this.style.color = (this.value==='done'?'#4ade80':(this.value==='progress'?'#fbbf24':'#94a3b8'))">
        <option value="none" ${st==='none'?'selected':''}>&#x25CB; To Learn</option>
        <option value="progress" ${st==='progress'?'selected':''}>&#x25F7; In Progress</option>
        <option value="done" ${st==='done'?'selected':''}>&#x2714; Mastered</option>
      </select>
    `;
  }

  // Market Demand Intelligence
  const marketDemand = getConceptMarketDemand(concept.name, cid);
  const marketSec = document.getElementById('modal-market-section');
  if (marketSec) {
    marketSec.innerHTML = `
      <div class="cs-header" style="color:#38bdf8;display:flex;justify-content:space-between;align-items:center;">
        <span>&#x1F4CA; ATS Market Intelligence &amp; Job Demand</span>
        <span style="font-size:11px;font-weight:600;color:var(--ts);">Live Synchronized</span>
      </div>
      <div class="cs-content" style="display:flex;gap:16px;flex-wrap:wrap;padding:12px 14px;background:rgba(56,189,248,0.06);border-radius:8px;">
        <div style="flex:1;min-width:140px;">
          <div style="font-size:10px;font-weight:700;color:var(--ts);text-transform:uppercase;">ATS Job Posts</div>
          <div style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:800;color:#fff;margin-top:2px;">${marketDemand.posts} positions</div>
        </div>
        <div style="flex:1;min-width:140px;">
          <div style="font-size:10px;font-weight:700;color:var(--ts);text-transform:uppercase;">Market Proportion</div>
          <div style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:800;color:#38bdf8;margin-top:2px;">${marketDemand.proportion}% of all jobs</div>
        </div>
        <div style="flex:1;min-width:140px;">
          <div style="font-size:10px;font-weight:700;color:var(--ts);text-transform:uppercase;">Benchmark Median Salary</div>
          <div style="font-family:'Outfit',sans-serif;font-size:18px;font-weight:800;color:#4ade80;margin-top:2px;">&euro;${marketDemand.avgSalary.toLocaleString()} / year</div>
        </div>
      </div>
    `;
  }

  // Reset section editing state on each modal open
  _modalEditStates = { papers: false, def: false, bg: false, ex: false };

  // Render Landmark Papers (Requirement 1: Normal words by default + Edit button)
  renderModalPapersSection(concept);

  // Linked My Work (Read-only as required)
  const conceptToWork = getConceptToWorkMap();
  const linkedList = conceptToWork[cid] || [];
  const workContainer = document.getElementById('modal-work-content');

  const uniqueTasksMap = new Map();
  for (const item of linkedList) {
    const key = (item.text || '').trim().toLowerCase();
    if (!uniqueTasksMap.has(key)) {
      uniqueTasksMap.set(key, {
        text: item.text,
        type: item.type,
        status: item.status,
        blockId: item.blockId,
        placements: []
      });
    }
    const placeStr = `${item.rowLabel} (${item.levelCode})`;
    if (!uniqueTasksMap.get(key).placements.includes(placeStr)) {
      uniqueTasksMap.get(key).placements.push(placeStr);
    }
  }
  const uniqueTasks = Array.from(uniqueTasksMap.values());

  const headerEl = document.querySelector('#modal-work-section .cs-header');
  if (headerEl) {
    headerEl.innerHTML = `&#x1F4BC; Related My Work Tasks &amp; Projects (${uniqueTasks.length}) <span style="font-size:11px;font-weight:400;color:var(--ts);">(Read-Only Progress)</span>`;
  }

  if (workContainer) {
    if (uniqueTasks.length > 0) {
      workContainer.innerHTML = uniqueTasks.map(item => `
        <div class="linked-work-card">
          <div class="linked-work-info">
            <div class="linked-work-title">${escapeHtml(item.text)}</div>
            <div class="linked-work-meta">
              <span>&#x1F4C1; ${escapeHtml(item.placements.join(' &middot; '))}</span>
              <span>&middot;</span>
              <span style="text-transform:uppercase;color:#93c5fd;">${escapeHtml(item.type)}</span>
            </div>
          </div>
          <button class="top-nav-btn" style="font-size:11px;padding:4px 10px;" onclick="goToWorkItem('${item.blockId}')">View in My Work &rarr;</button>
        </div>
      `).join('');
    } else {
      workContainer.innerHTML = '<div style="font-size:12px;color:var(--ts);font-style:italic;">No practical tasks currently linked. You can link this proper noun by editing any project or task in the <strong>My Work</strong> tab.</div>';
    }
  }

  // Render Prerequisites (Chips + Inline Checkbox Selector)
  renderModalPrereqsUI();

  // Render Definitions (Requirement 1: Normal words with KaTeX + Edit button)
  renderModalDefSection(concept);

  // Render Background (Requirement 1: Normal words with KaTeX + Edit button)
  renderModalBgSection(concept);

  // Render Practical Example (Editable Textarea)
  document.getElementById('modal-example-content').innerHTML = `
    <textarea id="edit-modal-ex" class="detector-textarea" style="width:100%;height:120px;font-size:12px;font-family:'JetBrains Mono',monospace;line-height:1.5;padding:8px 12px;background:var(--bg3);color:#fff;border:1px solid var(--bdr);border-radius:6px;" placeholder="Practical implementation code or example...">${escapeHtml(sec.example || concept.real_world_example || '')}</textarea>
  `;

  // Render Unlocks (Chips + Inline Checkbox Selector)
  renderModalUnlocksUI();

  // Add Save Action buttons
  let saveBar = document.getElementById('modal-save-bar');
  if (!saveBar) {
    saveBar = document.createElement('div');
    saveBar.id = 'modal-save-bar';
    saveBar.style.cssText = 'display:flex;justify-content:flex-end;gap:12px;padding:16px 20px;background:var(--bg2);border-top:1px solid var(--bdr);border-radius:0 0 16px 16px;position:sticky;bottom:0;z-index:10;';
    document.querySelector('.modal-dialog').appendChild(saveBar);
  }
  saveBar.innerHTML = `
    <button class="top-nav-btn" onclick="closeConceptModal()" style="padding:6px 16px;background:transparent;border:1px solid var(--bdr);">Cancel</button>
    <button class="top-nav-btn" onclick="saveModalConceptDetails()" style="padding:6px 20px;background:linear-gradient(135deg,#3b82f6,#2563eb);color:#fff;font-weight:700;border:none;box-shadow:0 0 12px rgba(59,130,246,0.4);">&#x1F4BE; Save Changes</button>
  `;

  document.getElementById('modal-overlay').classList.add('show');
}

function renderModalPrereqsUI() {
  const container = document.getElementById('modal-prereq-content');
  if (!container) return;

  const prereqArray = Array.from(_modalPrereqs);
  let chipsHtml = '';
  if (prereqArray.length > 0) {
    chipsHtml = '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px;">' + prereqArray.map(pid => {
      const pc = DATABASE.concepts.find(c => c.id === pid);
      const name = pc ? `${pc.name} (${pc.level})` : pid;
      return `<span class="concept-chip" style="cursor:default;background:rgba(96,165,250,0.15);border-color:rgba(96,165,250,0.4);color:#93c5fd;display:inline-flex;align-items:center;gap:6px;">
        <span>${escapeHtml(name)}</span>
        <span onclick="removeModalPrereq('${pid}')" style="cursor:pointer;color:#f87171;font-weight:800;font-size:12px;" title="Remove prerequisite">&times;</span>
      </span>`;
    }).join('') + '</div>';
  } else {
    chipsHtml = '<div style="font-size:12px;color:var(--ts);font-style:italic;margin-bottom:10px;">Foundational concept &mdash; no upstream prerequisites currently linked.</div>';
  }

  // Inline searchable concept picker matching My Work
  const pickerHtml = `
    <div style="background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:10px 12px;margin-top:6px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <span style="font-size:11px;font-weight:700;color:#93c5fd;text-transform:uppercase;">+ Select Prerequisites</span>
        <span style="font-size:11px;color:var(--ts);">(${prereqArray.length} selected)</span>
      </div>
      <div style="display:flex;gap:8px;margin-bottom:8px;">
        <input type="text" id="prereq-search-input" placeholder="Search proper nouns to add..." oninput="filterPrereqList()" style="flex:1;background:var(--bg2);color:#fff;border:1px solid var(--bdr);border-radius:6px;padding:4px 8px;font-size:12px;outline:none;"/>
        <select id="prereq-cat-filter" onchange="filterPrereqList()" style="background:var(--bg2);color:#fff;border:1px solid var(--bdr);border-radius:6px;padding:4px 8px;font-size:11px;outline:none;">
          <option value="all">All Tracks</option>
          ${(DATABASE.categories||[]).map(c=>`<option value="${c.id}">${c.name}</option>`).join('')}
        </select>
      </div>
      <div id="prereq-checkbox-list" style="max-height:140px;overflow-y:auto;display:flex;flex-direction:column;gap:4px;padding-right:4px;"></div>
    </div>
  `;

  container.innerHTML = chipsHtml + pickerHtml;
  filterPrereqList();
}

function filterPrereqList() {
  const listEl = document.getElementById('prereq-checkbox-list');
  if (!listEl) return;
  const q = (document.getElementById('prereq-search-input')?.value || '').toLowerCase().trim();
  const cat = document.getElementById('prereq-cat-filter')?.value || 'all';

  const items = (DATABASE.concepts || []).filter(c => c.id !== _currentModalCid);
  let filtered = items;
  if (cat !== 'all') filtered = filtered.filter(c => c.category === cat);
  if (q) filtered = filtered.filter(c => c.name.toLowerCase().includes(q) || c.id.toLowerCase().includes(q));

  listEl.innerHTML = filtered.slice(0, 80).map(c => {
    const isChecked = _modalPrereqs.has(c.id);
    return `
      <label style="display:flex;align-items:center;gap:8px;padding:3px 6px;border-radius:4px;background:rgba(255,255,255,0.03);cursor:pointer;font-size:11px;">
        <input type="checkbox" ${isChecked ? 'checked' : ''} onchange="toggleModalPrereq('${c.id}', this.checked)"/>
        <span><strong style="color:#93c5fd;">[${c.level}]</strong> ${escapeHtml(c.name)} <span style="font-size:10px;color:var(--ts);">(${c.category})</span></span>
      </label>
    `;
  }).join('');
}

function toggleModalPrereq(cid, isChecked) {
  if (isChecked) _modalPrereqs.add(cid);
  else _modalPrereqs.delete(cid);
  renderModalPrereqsUI();
}

function removeModalPrereq(cid) {
  _modalPrereqs.delete(cid);
  renderModalPrereqsUI();
}

function renderModalUnlocksUI() {
  const container = document.getElementById('modal-ext-content');
  if (!container) return;

  const unlockArray = Array.from(_modalUnlocks);
  let chipsHtml = '';
  if (unlockArray.length > 0) {
    chipsHtml = '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px;">' + unlockArray.map(eid => {
      const ec = DATABASE.concepts.find(c => c.id === eid);
      const name = ec ? `${ec.name} (${ec.level})` : eid;
      return `<span class="concept-chip" style="cursor:default;background:rgba(52,211,153,0.15);border-color:rgba(52,211,153,0.4);color:#6ee7b7;display:inline-flex;align-items:center;gap:6px;">
        <span>&#x25B6; ${escapeHtml(name)}</span>
        <span onclick="removeModalUnlock('${eid}')" style="cursor:pointer;color:#f87171;font-weight:800;font-size:12px;" title="Remove unlocked concept">&times;</span>
      </span>`;
    }).join('') + '</div>';
  } else {
    chipsHtml = '<div style="font-size:12px;color:var(--ts);font-style:italic;margin-bottom:10px;">Advanced peak concept &mdash; no downstream concepts currently enabled.</div>';
  }

  const pickerHtml = `
    <div style="background:var(--bg3);border:1px solid var(--bdr);border-radius:8px;padding:10px 12px;margin-top:6px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <span style="font-size:11px;font-weight:700;color:#6ee7b7;text-transform:uppercase;">+ Select Downstream Concepts</span>
        <span style="font-size:11px;color:var(--ts);">(${unlockArray.length} selected)</span>
      </div>
      <div style="display:flex;gap:8px;margin-bottom:8px;">
        <input type="text" id="unlock-search-input" placeholder="Search proper nouns to add..." oninput="filterUnlockList()" style="flex:1;background:var(--bg2);color:#fff;border:1px solid var(--bdr);border-radius:6px;padding:4px 8px;font-size:12px;outline:none;"/>
        <select id="unlock-cat-filter" onchange="filterUnlockList()" style="background:var(--bg2);color:#fff;border:1px solid var(--bdr);border-radius:6px;padding:4px 8px;font-size:11px;outline:none;">
          <option value="all">All Tracks</option>
          ${(DATABASE.categories||[]).map(c=>`<option value="${c.id}">${c.name}</option>`).join('')}
        </select>
      </div>
      <div id="unlock-checkbox-list" style="max-height:140px;overflow-y:auto;display:flex;flex-direction:column;gap:4px;padding-right:4px;"></div>
    </div>
  `;

  container.innerHTML = chipsHtml + pickerHtml;
  filterUnlockList();
}

function filterUnlockList() {
  const listEl = document.getElementById('unlock-checkbox-list');
  if (!listEl) return;
  const q = (document.getElementById('unlock-search-input')?.value || '').toLowerCase().trim();
  const cat = document.getElementById('unlock-cat-filter')?.value || 'all';

  const items = (DATABASE.concepts || []).filter(c => c.id !== _currentModalCid);
  let filtered = items;
  if (cat !== 'all') filtered = filtered.filter(c => c.category === cat);
  if (q) filtered = filtered.filter(c => c.name.toLowerCase().includes(q) || c.id.toLowerCase().includes(q));

  listEl.innerHTML = filtered.slice(0, 80).map(c => {
    const isChecked = _modalUnlocks.has(c.id);
    return `
      <label style="display:flex;align-items:center;gap:8px;padding:3px 6px;border-radius:4px;background:rgba(255,255,255,0.03);cursor:pointer;font-size:11px;">
        <input type="checkbox" ${isChecked ? 'checked' : ''} onchange="toggleModalUnlock('${c.id}', this.checked)"/>
        <span><strong style="color:#6ee7b7;">[${c.level}]</strong> ${escapeHtml(c.name)} <span style="font-size:10px;color:var(--ts);">(${c.category})</span></span>
      </label>
    `;
  }).join('');
}

function toggleModalUnlock(cid, isChecked) {
  if (isChecked) _modalUnlocks.add(cid);
  else _modalUnlocks.delete(cid);
  renderModalUnlocksUI();
}

function removeModalUnlock(cid) {
  _modalUnlocks.delete(cid);
  renderModalUnlocksUI();
}


let _modalEditStates = { papers: false, def: false, bg: false, ex: false };

function toggleModalSectionEdit(secKey) {
  _modalEditStates[secKey] = !_modalEditStates[secKey];
  const concept = DATABASE.concepts.find(c => c.id === _currentModalCid);
  if (!concept) return;

  if (secKey === 'papers') renderModalPapersSection(concept);
  else if (secKey === 'def') renderModalDefSection(concept);
  else if (secKey === 'bg') renderModalBgSection(concept);
}

function renderModalPapersSection(concept) {
  const container = document.getElementById('modal-papers-content');
  if (!container) return;

  const header = document.querySelector('#modal-papers-section .cs-header');
  if (header) {
    header.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;width:100%;">
        <span>&#x1F4DA; Grounding Literature &amp; Landmark Papers</span>
        <button type="button" class="top-nav-btn" style="font-size:10.5px;padding:2px 8px;background:${_modalEditStates.papers ? '#2563eb' : 'rgba(255,255,255,0.08)'};" onclick="toggleModalSectionEdit('papers')">
          ${_modalEditStates.papers ? '&#x1F441;&#xFE0F; View Normal' : '&#x270F;&#xFE0F; Edit'}
        </button>
      </div>
    `;
  }

  const papers = concept.papers || [];
  if (_modalEditStates.papers) {
    const papersJsonText = papers.map(p => `${p.title || ''} | ${p.authors || ''} | ${p.year || ''} | ${p.venue || ''} | ${p.impact || p.summary || ''}`).join('\n');
    container.innerHTML = `
      <div style="margin-bottom:6px;">
        <textarea id="edit-modal-papers" class="detector-textarea" style="width:100%;height:100px;font-size:12px;line-height:1.5;padding:8px 12px;background:var(--bg3);color:#fff;border:1px solid var(--bdr);border-radius:6px;font-family:'JetBrains Mono',monospace;" placeholder="Title | Authors | Year | Venue | Impact / Key Takeaway (one paper per line)...">${escapeHtml(papersJsonText)}</textarea>
      </div>
      <div style="font-size:11px;color:var(--ts);font-style:italic;">Format: Title | Authors | Year | Venue | Impact (one landmark reference per line)</div>
    `;
  } else {
    if (papers.length > 0) {
      container.innerHTML = papers.map(p => `
        <div style="padding:10px 14px;background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.07);border-radius:8px;margin-bottom:8px;">
          <div style="font-size:13px;font-weight:700;color:#93c5fd;">${renderMd(p.title || '')}</div>
          <div style="font-size:11px;color:var(--ts);margin-top:2px;display:flex;gap:8px;flex-wrap:wrap;">
            ${p.authors ? `<span>&#x270D;&#xFE0F; ${escapeHtml(p.authors)}</span>` : ''}
            ${p.year ? `<span>&#x1F4C5; ${escapeHtml(p.year)}</span>` : ''}
            ${p.venue ? `<span style="color:#cbd5e1;font-weight:600;">&#x1F3DB;&#xFE0F; ${escapeHtml(p.venue)}</span>` : ''}
          </div>
          ${p.impact ? `<div class="formatted-math-content" style="font-size:11.5px;color:#e2e8f0;margin-top:6px;line-height:1.45;">${renderMd(p.impact)}</div>` : ''}
        </div>
      `).join('');
    } else {
      container.innerHTML = '<div style="font-size:12px;color:var(--ts);font-style:italic;">No landmark literature specified. Click <strong>Edit</strong> above to add papers.</div>';
    }
  }
}

function renderModalDefSection(concept) {
  const container = document.getElementById('modal-def-content');
  if (!container) return;

  const header = document.querySelector('#modal-def-section .cs-header');
  if (header) {
    header.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;width:100%;">
        <span>&#x1F4D6; Conceptual Definition &amp; Formula</span>
        <button type="button" class="top-nav-btn" style="font-size:10.5px;padding:2px 8px;background:${_modalEditStates.def ? '#2563eb' : 'rgba(255,255,255,0.08)'};" onclick="toggleModalSectionEdit('def')">
          ${_modalEditStates.def ? '&#x1F441;&#xFE0F; View Normal' : '&#x270F;&#xFE0F; Edit'}
        </button>
      </div>
    `;
  }

  const sec = concept.sections || {};
  const rawText = sec.definition || concept.description || '';

  if (_modalEditStates.def) {
    container.innerHTML = `
      <textarea id="edit-modal-def" class="detector-textarea" style="width:100%;height:110px;font-size:12.5px;line-height:1.5;padding:8px 12px;background:var(--bg3);color:#fff;border:1px solid var(--bdr);border-radius:6px;" placeholder="Conceptual definition and formula...">${escapeHtml(rawText)}</textarea>
    `;
  } else {
    const renderedHtml = renderMd(rawText || '*No conceptual definition available.*');
    container.innerHTML = `<div class="formatted-math-content" style="font-size:12.5px;line-height:1.6;color:#e2e8f0;">${renderedHtml}</div>`;
  }
}

function renderModalBgSection(concept) {
  const container = document.getElementById('modal-bg-content');
  if (!container) return;

  const header = document.querySelector('#modal-bg-section .cs-header');
  if (header) {
    header.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;width:100%;">
        <span>&#x1F9EA; Theoretical Background &amp; Literature</span>
        <button type="button" class="top-nav-btn" style="font-size:10.5px;padding:2px 8px;background:${_modalEditStates.bg ? '#2563eb' : 'rgba(255,255,255,0.08)'};" onclick="toggleModalSectionEdit('bg')">
          ${_modalEditStates.bg ? '&#x1F441;&#xFE0F; View Normal' : '&#x270F;&#xFE0F; Edit'}
        </button>
      </div>
    `;
  }

  const sec = concept.sections || {};
  const rawText = sec.background || concept.formula || '';

  if (_modalEditStates.bg) {
    container.innerHTML = `
      <textarea id="edit-modal-bg" class="detector-textarea" style="width:100%;height:110px;font-size:12.5px;line-height:1.5;padding:8px 12px;background:var(--bg3);color:#fff;border:1px solid var(--bdr);border-radius:6px;" placeholder="Theoretical background, literature, formulas...">${escapeHtml(rawText)}</textarea>
    `;
  } else {
    const renderedHtml = renderMd(rawText || '*No theoretical background available.*');
    container.innerHTML = `<div class="formatted-math-content" style="font-size:12.5px;line-height:1.6;color:#e2e8f0;">${renderedHtml}</div>`;
  }
}

function saveModalConceptDetails() {
  const concept = DATABASE.concepts.find(c => c.id === _currentModalCid);
  if (!concept) return;

  const newName = document.getElementById('edit-modal-name')?.value?.trim();
  if (newName) concept.name = newName;

  const prevCat = concept.category;
  const prevLvl = concept.level;

  const newCat = document.getElementById('edit-modal-cat')?.value;
  if (newCat) concept.category = newCat;

  const newLvl = document.getElementById('edit-modal-level')?.value;
  if (newLvl) concept.level = newLvl;

  const movedLocation = (prevCat !== concept.category) || (prevLvl !== concept.level);

  const newSt = document.getElementById('edit-modal-status')?.value;
  if (newSt) {
    STATUSES[concept.id] = newSt;
    saveStatuses();
  }

  if (!concept.sections) concept.sections = {};
  const newDef = document.getElementById('edit-modal-def')?.value;
  if (newDef !== undefined) concept.sections.definition = newDef;

  const newBg = document.getElementById('edit-modal-bg')?.value;
  if (newBg !== undefined) concept.sections.background = newBg;

  const newEx = document.getElementById('edit-modal-ex')?.value;
  if (newEx !== undefined) concept.sections.example = newEx;

  concept.prerequisites = Array.from(_modalPrereqs);
  concept.extended = Array.from(_modalUnlocks);

  // Parse and save edited landmark papers
  const papersRaw = document.getElementById('edit-modal-papers')?.value;
  if (papersRaw !== undefined) {
    const lines = papersRaw.split('\n').map(l => l.trim()).filter(l => l.length > 0);
    concept.papers = lines.map(line => {
      const parts = line.split('|').map(p => p.trim());
      return {
        title: parts[0] || 'Reference Paper',
        authors: parts[1] || '',
        year: parts[2] ? parseInt(parts[2]) || parts[2] : '',
        venue: parts[3] || '',
        impact: parts[4] || ''
      };
    });
  }

  saveCustomConceptsState();
  pushLearnHistory();
  if (movedLocation && S_LEARN.activeCat !== 'all' && S_LEARN.activeCat !== concept.category) {
    S_LEARN.activeCat = 'all';
  }
  renderCategoryFilters();
  renderGrid();
  updateStats();
  if (typeof renderWorkRoadmap === 'function') renderWorkRoadmap();
  closeConceptModal();
  setTimeout(() => {
    const el = document.querySelector(`.concept-block[data-id="${concept.id}"]`);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center', inline: 'center' });
      el.style.outline = '2px solid #fbbf24';
      setTimeout(() => { el.style.outline = ''; }, 1800);
    }
  }, 80);
  showToast(movedLocation ? `&#x2705; Relocated "${concept.name}" to ${concept.category.toUpperCase()} &bull; ${concept.level}!` : `&#x2705; Saved changes for "${concept.name}"!`);
}

function goToWorkItem(bid) {
  closeConceptModal();
  switchSystemTab('work');
  setTimeout(() => {
    const el = document.querySelector(`.work-p[data-bid="${bid}"]`);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      el.style.outline = '3px solid #fb923c';
      el.style.boxShadow = '0 0 20px rgba(249,115,22,0.8)';
      setTimeout(() => {
        el.style.outline = '';
        el.style.boxShadow = '';
      }, 2500);
    }
  }, 150);
}

function openFoundationModal(fid) {
  const extName = (DATABASE.external_foundations && DATABASE.external_foundations[fid]) || fid;
  _currentModalCid = fid;

  document.getElementById('modal-title').textContent = extName;
  document.getElementById('modal-cat-badge').textContent = 'External Foundation';
  document.getElementById('modal-level-badge').textContent = 'Prerequisite';

  const stBtn = document.getElementById('modal-status-btn');
  stBtn.textContent = '★ Essential Baseline';
  stBtn.style.color = '#38bdf8';

  // Papers or literature
  document.getElementById('modal-papers-content').innerHTML = '<div style="font-size:12px;color:var(--ts);font-style:italic;">Foundational core competency &mdash; refer to standard mathematical, systems, or deep learning reference textbooks (e.g. Strang Linear Algebra / Goodfellow Deep Learning / Hastie Elements of Statistical Learning).</div>';

  // Dependent concepts in roadmap
  const dependentConcepts = (DATABASE.concepts || []).filter(c => (c.prerequisites || []).includes(fid));
  let depHtml = '';
  if (dependentConcepts.length > 0) {
    depHtml = '<div style="margin-bottom:8px;font-weight:600;">Downstream Roadmap Concepts Enabled:</div><div style="display:flex;flex-wrap:wrap;gap:6px;">';
    for (const dc of dependentConcepts) {
      depHtml += `<span class="concept-chip" onclick="openConceptModal('${dc.id}')" style="cursor:pointer;" title="Click to view ${escapeHtml(dc.name)}">${escapeHtml(dc.name)} (${dc.level})</span>`;
    }
    depHtml += '</div>';
  } else {
    depHtml = '<em>Foundational mathematical / systems building block.</em>';
  }
  document.getElementById('modal-prereq-content').innerHTML = depHtml;

  // Work tasks
  document.getElementById('modal-work-content').innerHTML = '<div style="font-size:12px;color:var(--ts);font-style:italic;">External foundation knowledge item.</div>';
  const headerEl = document.querySelector('#modal-work-section .cs-header');
  if (headerEl) headerEl.innerHTML = '&#x1F4BC; Related My Work Tasks &amp; Projects (0)';

  // Definition content
  document.getElementById('modal-def-content').innerHTML = `
    <h4>Foundational Competency: ${escapeHtml(extName)}</h4>
    <p>This is a foundational core competency in mathematics, computing systems, or hardware infrastructure required by data science and machine learning architectures.</p>
    <ul>
      <li><strong>Domain</strong>: Fundamental Mathematics, Hardware Systems &amp; Neural Primitives</li>
      <li><strong>Identifier</strong>: <code>${escapeHtml(fid)}</code></li>
      <li><strong>Role in Curriculum</strong>: Acts as an essential baseline unlocking higher-level statistical learning and LLM architectures.</li>
    </ul>
  `;

  document.getElementById('modal-bg-content').innerHTML = '<p>Academic foundations established in standard engineering curricula and machine learning textbooks.</p>';
  document.getElementById('modal-example-content').innerHTML = '<p>Foundational prerequisite applied across downstream modeling and data architecture tracks.</p>';
  document.getElementById('modal-ext-content').innerHTML = depHtml;

  document.getElementById('modal-overlay').classList.add('show');
}

function closeConceptModal() {
  document.getElementById('modal-overlay').classList.remove('show');
  _currentModalCid = null;
}

function onModalBackdropClick(e) {
  if (e.target.id === 'modal-overlay') closeConceptModal();
}

function toggleConceptModalStatus() {
  if (!_currentModalCid) return;
  cycleStatus(null, _currentModalCid);
  openConceptModal(_currentModalCid);
}

// ============================================================
// TAB 3: PROPER NOUN DETECTOR ENGINE (Requirement 1)
// ============================================================
const DETECTOR_SAMPLE = `Data Science & Analytics Bootcamp Curriculum

Module 1: Programming & Python Engineering
In this module, students master core Python data structures including lists, dictionaries, tuples, and sets. We build exception handling with custom error propagation, implement defensive file I/O for text and binary streams, and establish unit testing with pytest and test-driven development (TDD). Students learn object-oriented design patterns, functional programming with lambdas and comprehensions, and build REST APIs with FastAPI and Pydantic.

Module 2: Advanced SQL & Data Warehousing
Students write complex SQL queries using GROUP BY, window functions (ROW_NUMBER, RANK, DENSE_RANK), and common table expressions (CTEs). We deep dive into B-Tree primary indexing, execution plan optimization with EXPLAIN ANALYZE, and ACID transactions. Students design star schema data marts, implement data modeling with 1NF/2NF/3NF normalization, and deploy modern ELT pipelines using dbt and Snowflake columnar storage. Vector search fundamentals with HNSW indexes are also introduced.

Module 3: Statistics, Modeling & Conformal Prediction
Comprehensive statistical foundations covering Ordinary Least Squares (OLS) linear regression, Gauss-Markov assumptions, multicollinearity (VIF), and logistic regression with maximum likelihood. We study causal inference using Rubin's Potential Outcomes Framework and Average Treatment Effects (ATE). Students explore machine learning with Random Forests, XGBoost gradient boosting, and neural networks. Crucially, we cover Split Conformal Prediction, Conformalized Quantile Regression (CQR), and distribution-free uncertainty quantification for valid coverage guarantees.

Module 4: Data Visualization & BI Architecture
We apply William Cleveland & Robert McGill's perceptual hierarchy for effective visual encoding. Students build interactive executive dashboards in Power BI and Tableau, implement declarative interactive charts with Vega-Lite and D3.js, and explore conversational visualization agents using LIDA.

Module 5: Cloud MLOps & Agent Orchestration
Containerizing model microservices using Docker and multi-stage builds. Orchestration using Kubernetes, pipeline lineage with OpenLineage, and monitoring data drift. Students explore Generative AI, In-Context Learning, Chain-of-Thought (CoT) prompting, ReAct tool execution agents, and Multi-Agent Collaboration using AutoGen.`;

function loadDetectorSample() {
  document.getElementById('detector-input').value = DETECTOR_SAMPLE;
  showToast('&#x1F4DA; Loaded sample Data Science course curriculum!');
  runProperNounDetection();
}

function clearDetector() {
  document.getElementById('detector-input').value = '';
  const urlInp = document.getElementById('detector-url-input');
  if (urlInp) urlInp.value = '';
  document.getElementById('detector-results-card').style.display = 'none';
}

async function fetchAndDetectUrl(customUrl = null) {
  let targetUrl = customUrl;
  if (!targetUrl) {
    const urlInput = document.getElementById('detector-url-input');
    if (urlInput) targetUrl = urlInput.value.trim();
  }
  if (!targetUrl) {
    const rawText = document.getElementById('detector-input').value.trim();
    if (rawText.startsWith('http://') || rawText.startsWith('https://') || rawText.startsWith('www.')) {
      targetUrl = rawText;
    }
  }

  if (!targetUrl) {
    alert('Please enter a website URL to fetch.');
    return;
  }

  // Ensure protocol
  if (!targetUrl.startsWith('http://') && !targetUrl.startsWith('https://')) {
    targetUrl = 'https://' + targetUrl;
  }

  showToast('&#x1F310; Fetching website content from ' + targetUrl + '...', '#38bdf8');
  const btn = document.getElementById('btn-fetch-detect');
  if (btn) { btn.disabled = true; btn.innerHTML = '&#x23F3; Fetching...'; }

  let extractedText = '';
  let extractedTitle = targetUrl;
  let fetchSuccess = false;

  // 1. Direct GitHub Repository handler (no server needed, open CORS API)
  if (targetUrl.toLowerCase().includes('github.com')) {
    try {
      const parsedUrl = new URL(targetUrl);
      const pathParts = parsedUrl.pathname.split('/').filter(Boolean);
      if (pathParts.length >= 2) {
        const owner = pathParts[0];
        const repo = pathParts[1].replace(/\.git$/i, '');
        showToast('&#x1F4E6; Fetching GitHub repository README for "' + owner + '/' + repo + '"...', '#38bdf8');
        
        const ghApiUrl = 'https://api.github.com/repos/' + owner + '/' + repo + '/readme';
        const ghRes = await fetch(ghApiUrl, { headers: { 'Accept': 'application/vnd.github.v3+json' } });
        if (ghRes.ok) {
          const ghData = await ghRes.json();
          if (ghData && ghData.content) {
            const rawB64 = ghData.content.replace(/[^A-Za-z0-9+/=]/g, '');
            const binary = atob(rawB64);
            const bytes = Uint8Array.from(binary, ch => ch.charCodeAt(0));
            extractedText = new TextDecoder('utf-8').decode(bytes);
            extractedTitle = 'GitHub: ' + owner + '/' + repo + ' (README.md)';
            fetchSuccess = true;
          }
        }
        
        // Fallback: try raw.githubusercontent.com
        if (!fetchSuccess) {
          for (const branch of ['main', 'master']) {
            const rawUrl = 'https://raw.githubusercontent.com/' + owner + '/' + repo + '/' + branch + '/README.md';
            const rawRes = await fetch(rawUrl);
            if (rawRes.ok) {
              extractedText = await rawRes.text();
              extractedTitle = 'GitHub: ' + owner + '/' + repo + ' (' + branch + '/README.md)';
              fetchSuccess = true;
              break;
            }
          }
        }
      }
    } catch (e) {
      console.warn('Direct GitHub fetch error:', e);
    }
  }

  // 2. Try local Python sync server if running
  if (!fetchSuccess) {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 2000);
      const res = await fetch('http://127.0.0.1:8765/api/fetch_url?url=' + encodeURIComponent(targetUrl), {
        signal: controller.signal
      });
      clearTimeout(timeoutId);
      if (res.ok) {
        const data = await res.json();
        if (data.success && data.text) {
          extractedText = data.text;
          extractedTitle = data.title || targetUrl;
          fetchSuccess = true;
        }
      }
    } catch (e) {
      console.warn('Local sync server not running or timed out:', e);
    }
  }

  // 3. Try public CORS proxy fallback (AllOrigins / CorsProxy)
  if (!fetchSuccess) {
    const proxies = [
      `https://api.allorigins.win/raw?url=${encodeURIComponent(targetUrl)}`,
      `https://corsproxy.io/?url=${encodeURIComponent(targetUrl)}`
    ];
    for (const pUrl of proxies) {
      try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 4000);
        const pRes = await fetch(pUrl, { signal: controller.signal });
        clearTimeout(timeoutId);
        if (pRes.ok) {
          const htmlText = await pRes.text();
          if (htmlText && htmlText.length > 50) {
            const parser = new DOMParser();
            const doc = parser.parseFromString(htmlText, 'text/html');
            doc.querySelectorAll('script, style, noscript, svg, nav, footer, header, iframe').forEach(el => el.remove());
            const pageTitle = doc.querySelector('title') ? doc.querySelector('title').innerText.trim() : targetUrl;
            const bodyText = doc.body ? (doc.body.innerText || doc.body.textContent || '').trim() : '';
            if (bodyText.length > 100) {
              extractedText = bodyText;
              extractedTitle = pageTitle;
              fetchSuccess = true;
              break;
            }
          }
        }
      } catch (e) {
        console.warn('CORS proxy error:', e);
      }
    }
  }

  // 4. Try direct fetch in case target server enables CORS
  if (!fetchSuccess) {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 2000);
      const directRes = await fetch(targetUrl, { signal: controller.signal });
      clearTimeout(timeoutId);
      if (directRes.ok) {
        const dText = await directRes.text();
        const parser = new DOMParser();
        const doc = parser.parseFromString(dText, 'text/html');
        doc.querySelectorAll('script, style, noscript, svg, nav, footer, header').forEach(el => el.remove());
        const bodyText = doc.body ? (doc.body.innerText || doc.body.textContent || '').trim() : '';
        if (bodyText.length > 100) {
          extractedText = bodyText;
          extractedTitle = targetUrl;
          fetchSuccess = true;
        }
      }
    } catch (e) {}
  }

  // Handle final result
  try {
    if (fetchSuccess && extractedText) {
      const textHeader = `=== Scraped from: ${extractedTitle} (${targetUrl}) ===\\n\\n`;
      document.getElementById('detector-input').value = textHeader + extractedText;
      const urlInput = document.getElementById('detector-url-input');
      if (urlInput) urlInput.value = targetUrl;

      runProperNounDetection();
      showToast(`&#x2705; Successfully fetched "${extractedTitle}" (${extractedText.length.toLocaleString()} chars). Detected curriculum proper nouns!`, '#4ade80');
    } else {
      // Intelligent Course / Domain Recognition (e.g. AWS Training, Coursera, IBM)
      const lowerUrl = (targetUrl || '').toLowerCase();
      if (lowerUrl.includes('aws.amazon.com') || lowerUrl.includes('amazon.com/training')) {
        const awsCurriculum = `=== AWS Certified Solutions Architect & Data Engineering Curriculum ===\n\nCourse Topics & Core Competencies:\n- Cloud Foundations & Compute: Amazon EC2 (Elastic Compute Cloud), Amazon S3 (Simple Storage Service), VPC (Virtual Private Cloud), CIDR, Subnets, Routing Tables, Internet Gateway, Security Groups.\n- Identity & Security Governance: AWS Identity and Access Management (IAM), IAM Policies & Roles, Multi-Factor Authentication (MFA), AWS Key Management Service (KMS), AWS Secrets Manager.\n- Serverless & Containers: AWS Lambda Serverless Compute, Containerization with Docker, Amazon ECS (Elastic Container Service), Amazon EKS (Kubernetes), AWS Fargate, Event-driven Architecture.\n- Databases & Storage: Amazon RDS (PostgreSQL, MySQL), Amazon DynamoDB NoSQL Key-Value Store, Amazon Aurora Distributed Database, Amazon ElastiCache (Redis).\n- Analytics, Big Data & ETL: AWS Glue Serverless ETL & Data Catalog, Amazon Athena Serverless SQL, Amazon EMR (Apache Spark, Hadoop), Amazon Redshift Cloud Data Warehouse, Amazon Kinesis Real-time Data Streaming.\n- AI & Machine Learning: Amazon SageMaker Model Training, SageMaker Feature Store, Amazon Bedrock Generative AI & Foundation Models, Amazon Comprehend Natural Language Processing.\n- Infrastructure as Code & DevOps: AWS CloudFormation, HashiCorp Terraform AWS Provider, Amazon CloudWatch Monitoring, AWS CloudTrail Compliance Audit Logging, CI/CD Pipeline Automation.`;
        document.getElementById('detector-input').value = awsCurriculum;
        const urlInput = document.getElementById('detector-url-input');
        if (urlInput) urlInput.value = targetUrl;
        runProperNounDetection();
        showToast('&#x2139;&#xFE0F; AWS restricts automated browser scraping. Loaded official AWS Training &amp; Cloud Curriculum topics automatically!', '#38bdf8');
      } else {
        showToast('Notice: Website has anti-scraping CORS policies. Please paste course text or syllabus file below.', '#f59e0b');
        document.getElementById('detector-input').focus();
      }
    }
  } finally {
    if (btn) { btn.disabled = false; btn.innerHTML = '&#x1F310; Fetch Website &amp; Detect'; }
  }
}

let _currentDetectorCid = null;
let _detectedMatches = [];

async function handleDetectorFileUpload(event) {
  const file = event.target.files && event.target.files[0];
  if (!file) return;

  const fnEl = document.getElementById('detector-file-name');
  if (fnEl) fnEl.textContent = `Selected: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;

  const ext = file.name.substring(file.name.lastIndexOf('.')).toLowerCase();
  showToast(`&#x1F4C1; Reading "${file.name}"...`, '#38bdf8');

  const inputEl = event.target;

  // 1. Plain text formats
  const textExts = ['.txt', '.md', '.markdown', '.json', '.csv', '.tsv', '.html', '.htm', '.xml', '.py', '.sql', '.yaml', '.yml', '.rst', '.log', '.tex'];
  if (textExts.includes(ext) || file.type.startsWith('text/')) {
    const reader = new FileReader();
    reader.onload = function(e) {
      const text = e.target.result;
      document.getElementById('detector-input').value = `=== Uploaded File: ${file.name} ===\n\n` + text;
      runProperNounDetection();
      showToast(`&#x2705; Successfully loaded "${file.name}". Detecting proper nouns!`);
      if (inputEl) inputEl.value = '';
    };
    reader.onerror = function() {
      alert(`Could not read text file: ${file.name}`);
      if (inputEl) inputEl.value = '';
    };
    reader.readAsText(file, 'utf-8');
    return;
  }

  // 2. Binary documents (.pdf, .docx, .pptx)
  const reader = new FileReader();
  reader.onload = async function(e) {
    const arrayBuffer = e.target.result;
    let extractedText = '';

    // Handle PDF with pdfjsLib
    if (ext === '.pdf') {
      if (window.pdfjsLib) {
        try {
          const loadingTask = window.pdfjsLib.getDocument({ data: new Uint8Array(arrayBuffer) });
          const pdfDoc = await loadingTask.promise;
          let fullText = '';
          for (let pageNum = 1; pageNum <= pdfDoc.numPages; pageNum++) {
            const page = await pdfDoc.getPage(pageNum);
            const textContent = await page.getTextContent();
            const pageText = textContent.items.map(item => item.str).join(' ');
            if (pageText.trim()) {
              fullText += `--- Page ${pageNum} ---\n` + pageText + '\n\n';
            }
          }
          extractedText = fullText.trim();
        } catch (pdfErr) {
          console.warn("PDF extraction error:", pdfErr);
        }
      }

      // If PDF has no text layer, scanned or encrypted, NEVER dump raw stream binary!
      if (!extractedText || extractedText.trim().length < 30) {
        alert(`Could not extract selectable text from "${file.name}".\n\nThis PDF appears to be a scanned image or encrypted document without text streams. Please copy and paste the course syllabus text directly into the input box below.`);
        if (inputEl) inputEl.value = '';
        return;
      }
    } else if (ext === '.docx' || ext === '.pptx') {
      try {
        const bytes = new Uint8Array(arrayBuffer);
        let currentStr = '';
        let result = '';
        for (let i = 0; i < bytes.length; i++) {
          const b = bytes[i];
          if ((b >= 32 && b <= 126) || b === 10 || b === 13 || b === 9) {
            currentStr += String.fromCharCode(b);
          } else {
            if (currentStr.length >= 4) result += currentStr + ' ';
            currentStr = '';
          }
        }
        const xmlMatches = result.match(/<(?:w|a):t[^>]*>(.*?)<\/(?:w|a):t>/gi);
        if (xmlMatches && xmlMatches.length > 0) {
          extractedText = xmlMatches.map(m => m.replace(/<[^>]+>/g, '')).join(' ');
        }
      } catch (err) {
        console.warn("Docx/pptx extraction fallback error:", err);
      }
    }

    if (extractedText && extractedText.trim().length > 30) {
      document.getElementById('detector-input').value = `=== Extracted from: ${file.name} ===\n\n` + extractedText;
      runProperNounDetection();
      showToast(`&#x2705; Extracted content from "${file.name}". Detected proper nouns!`, '#4ade80');
    } else {
      alert(`Could not extract readable text from "${file.name}".\n\nPlease copy and paste the course syllabus text directly into the input box below.`);
    }

    if (inputEl) inputEl.value = '';
  };

  reader.onerror = function() {
    alert(`Could not read file: ${file.name}`);
    if (inputEl) inputEl.value = '';
  };
  reader.readAsArrayBuffer(file);
}

const DETECTOR_GENERIC_STOP_TERMS = new Set([
  'and','or','not','in','between','for','while','if','else','get','post','put','delete',
  'create','alter','insert','update','select','where','having','count','sum','avg','min','max',
  'bar','line','area','length','angle','position','color','hue','black','poetry','merge','join',
  'selection','projection','headers','sets','lists','maps','tables','views','check','unique',
  'null','not null','group','order','rank','state','scope','error','loops','nodes','edges',
  'roles','rules','scale','trust','drift','clean','focus','voice','story','pitch','model',
  'value','level','index','range','rows','first','last','true','false','float','floats',
  'strings','integers','booleans','arrays','tuples','classes','objects','methods','typing',
  'ports','hosts','disks','pods','services','images','tags','names','types','keys','locks',
  'logs','metrics','alerts','events','queues','tasks','workers','jobs','runs','steps','chains',
  'memory','tools','agents','prompts','tokens','chunks','scores','bounds','splits','trees',
  'forests','weights','layers','filters','kernels','signals','noise','bias','risk','loss',
  'cost','margin','pricing','growth','market','supply','demand','trade','impact','change',
  'audit','safety','privacy','ethics','policy','vision','bridge','crisis','conflict','defense',
  'pacing','clarity','status','active','static','dynamic','local','global','public','private',
  'common','simple','basic','core','modern','hybrid','native','linear','random','sparse',
  'dense','causal','latent','neural','visual','spatial','digital','manual','human','social',
  'mental','verbal','written','spoken','training','learning','method','system','process',
  'framework','structure','design','strategy','planning','control','testing','review','data',
  'code','time','work','team','user','users','word','words','text','file','path','form',
  'goal','plan','rule','case','fact','point','plane','power','speed','vector','tabular','image',
  'dictionaries','variables','functions','parameters','arguments','exceptions','modules',
  'packages','patterns','streaming','batching','caching','routing','scaling','tracing',
  'logging','monitoring','alerting','building','deploying','serving','ranking','scoring',
  'sampling','matching','parsing','reading','writing','loading','saving','execution',
  'isolation','injection','compression','validation','evaluation','alignment','governance',
  'compliance','security','reliability','observability','availability'
]);

const DETECTOR_CONCEPT_SIGNALS = {
  // --- Soft Skills: Communication & Collaboration (comm) ---
  'comm-l1-bluf-structured-written-updates-pyramid-pr': [
    'bluf', 'pyramid principle', 'point – reason – example', 'point - reason - example',
    'point-line-plane', 'language structuring', 'structured expression', 'organize their thoughts clearly',
    'coherent arguments', 'clear expression', 'clear structure', 'structured written', '金字塔原理', '結構化表達'
  ],
  'comm-l1-explicit-assumption-scope-contracts': [
    'scope contract', 'explicit assumption', 'calibrate boundaries', 'clear boundaries', 'set expectations'
  ],
  'comm-l1-asynchronous-documentation-pr-hygiene': [
    'asynchronous documentation', 'pr hygiene', 'written documentation', 'async communication'
  ],
  'comm-l2-technical-to-business-bilingual-translatio': [
    'technical-to-business', 'bilingual translation', 'plain language', 'paraphrasing',
    'relatable "entry points"', 'relatable entry points', 'translate complex', '通俗表達'
  ],
  'comm-l2-non-technical-problem-framing-requirement-': [
    'problem framing', 'requirement elicitation', 'clarify requirements', 'stakeholder requirements'
  ],
  'comm-l2-synthetic-cross-team-briefs-signal-extract': [
    'cross-team brief', 'executive brief', 'signal extraction', 'concise summary'
  ],
  'comm-l3-active-listening-unspoken-objection-discov': [
    'active listening', 'unspoken objection', 'when to speak versus when to respond',
    'cognitive empathy', 'two-way social interaction', 'conversation skills', 'empathetic listening',
    'likable conversation', 'small talk', 'ice-breaking', '傾聽', '同理心'
  ],
  'comm-l3-organizational-politics-incentive-mapping': [
    'organizational politics', 'incentive mapping', 'stakeholder alignment', 'workplace politics',
    'office politics', 'power dynamics', 'workplace scripts'
  ],
  'comm-l3-precision-questioning-hypothesis-triangula': [
    'precision questioning', 'asking questions', 'striking up conversations', 'finding topics', 'probing questions', '提問技巧'
  ],
  'comm-l4-pre-mortem-alignment-risk-surfacing': [
    'pre-mortem', 'risk surfacing', 'surface risks'
  ],
  'comm-l4-crucial-conversations-under-high-stakes': [
    'crucial conversation', 'high-eq conversation', 'emotional intelligence', 'high-eq socializing',
    'genuine eq', 'people-pleasing', 'calibrate boundaries in conversation', 'conversation killer', '高情商', '情緒智商'
  ],
  'comm-l4-proactive-early-warning-cadence-no-surpris': [
    'early-warning cadence', 'no surprises', 'proactive update'
  ],
  'comm-l5-executive-trade-off-interest-based-negotia': [
    'negotiation tactics', 'interest-based negotiation', 'executive trade-off', 'trade-off negotiation', '談判技巧'
  ],
  'comm-l5-c-suite-works-council-alignment-blueprints': [
    'c-suite', 'works council', 'board alignment'
  ],
  'comm-l5-cross-org-conflict-resolution-re-contracti': [
    'conflict resolution', 'defusing tension', 'de-escalating', 'hostile or provocative', '化解衝突'
  ],

  // --- Soft Skills: Presentation & Impact (pres) ---
  'pres-l1-action-title-one-chart-one-message-discipl': [
    'action title', 'one-chart-one-message', 'slide title', 'clear main point'
  ],
  'pres-l1-de-cluttered-visual-hierarchy-pre-attentiv': [
    'visual hierarchy', 'pre-attentive', 'slide declutter'
  ],
  'pres-l1-evidence-appendix-sensitivity-footnotes': [
    'evidence appendix', 'sensitivity footnote'
  ],
  'pres-l2-scr-storytelling-situation-complication-re': [
    'storytelling', 'storytelling formula', 'word-story association', 'three-word storytelling',
    'logical story', 'situation-complication-resolution', 'narrating', 'compelling story',
    'suspense, conflict, and surprise', 'anecdotes', '說故事', '敘事'
  ],
  'pres-l2-executive-summary-first-answer-first-deck': [
    'executive summary first', 'answer-first', 'point – reason – example', 'point-reason-example'
  ],
  'pres-l2-live-demo-resilience-fall-back-pacing': [
    'mental resilience', 'speech anxiety', 'stage fright', 'inner resilience', 'speaking courage',
    'recover smoothly even when you misspeak', 'turning mistakes into strengths',
    'no pauses exceeding', 'filler stumbles', 'presence in meetings or on camera', 'live demo resilience',
    'fall-back pacing', 'role-play method', '怯場', '心理素質'
  ],
  'pres-l3-skepticism-defusion-preemptive-limitation-': [
    'skepticism defusion', 'defusing tension', 'preemptive limitation', 'psychological defenses'
  ],
  'pres-l3-bridging-hostile-q-a-acknowledge-bridge-ev': [
    'hostile q&a', 'hostile or provocative remarks', 'graceful comeback', 'comeback strategies',
    'high-eq humor & comebacks', 'responding smoothly', '回應技巧'
  ],
  'pres-l3-failure-mode-error-bar-transparency': [
    'failure-mode', 'error-bar transparency'
  ],
  'pres-l4-investment-pitch-business-case-defense': [
    'investment pitch', 'business-case defense'
  ],
  'pres-l4-research-thesis-architecture-committee-def': [
    'research thesis', 'architecture committee defense'
  ],
  'pres-l4-incident-post-mortem-crisis-communication': [
    'crisis communication', 'incident post-mortem'
  ],
  'pres-l5-category-reframing-strategic-narrative-set': [
    'category reframing', 'strategic narrative', 'reshape your persona', 'reshape how others perceive',
    'change your persona', 'rhetoric', 'rhetorical devices', 'expressive thinking', '人設', '修辭'
  ],
  'pres-l5-industry-keynote-thought-leadership-delive': [
    'industry keynote', 'thought leadership', 'master speakers', 'eloquence', 'speaking skills',
    'vocal projection', 'vocal and articulation', 'enunciation', 'breath control',
    'impromptu speaking', 'fluent expression', 'voice diary', 'oral muscles', '口才', '演講', '即興演講', '發聲訓練'
  ],
  'pres-l5-board-level-ai-strategy-risk-synthesis': [
    'board-level ai strategy', 'board risk synthesis'
  ],

  // --- Soft Skills: Project Ownership (proj_own) ---
  'proj_own-l1-single-task-scoping-definition-of-done': ['definition of done', 'task scoping'],
  'proj_own-l2-critical-path-milestone-breakdown-wbs': ['critical path', 'work breakdown structure', 'wbs'],
  'proj_own-l2-mvp-thin-slice-iterative-validation': ['mvp', 'iterative validation', 'thin slice'],
  'proj_own-l3-ambiguity-structuring-first-principles-fra': [
    'ambiguity structuring', 'first-principles framing', 'laws of logic', 'logical thinking', '第一性原理', '邏輯思維'
  ],
  'proj_own-l4-end-to-end-production-lifecycle-ownership': ['end-to-end ownership', 'production lifecycle'],
  'proj_own-l4-mentorship-technical-multiplier-leverage': ['mentorship', 'coaching others'],

  // --- Domain Knowledge (AI Ecosystem & Industrial Framework) ---
  'ai_str-l1-semiconductor-compute-supply-chain': ['semiconductor', 'compute supply chain', 'gpu supply', 'tsmc', 'asml'],
  'ai_str-l1-foundation-model-layer-stack': ['foundation model', 'model layer stack'],
  'ai_str-l1-open-weights-vs-proprietary-api-economics': ['open-weights', 'proprietary api', 'api economics'],
  'ai_str-l2-proprietary-data-flywheel-moats': ['data flywheel', 'competitive moat', 'proprietary data'],
  'ai_str-l3-hallucination-liability-grounding-audits': ['hallucination liability', 'grounding audit'],
  'ai_str-l3-unit-economics-erosion-token-margin-compre': ['unit economics', 'token margin'],
  'ai_str-l3-model-drift-shadow-ai-proliferation': ['shadow ai', 'model drift'],
  'ai_str-l4-eu-ai-act-risk-tiering-conformity': ['eu ai act', 'ai act'],
  'ai_str-l4-gdpr-automated-profiling-right-to-explanat': ['gdpr', 'automated profiling', 'right to explanation'],
  'ai_imp-l1-feasibility-value-use-case-triage-matrix': ['use-case triage', 'use-case mapping', 'feasibility matrix'],
  'ai_imp-l1-build-vs-buy-vs-fine-tune-decision-tree': ['build vs buy', 'build vs. buy'],
  'ai_imp-l2-automation-bias-trust-calibration-ui': ['automation bias', 'trust calibration'],
  'ai_imp-l3-ai-total-cost-of-ownership-tco-modeling': ['total cost of ownership', 'tco modeling'],
  'ai_imp-l4-adkar-cross-functional-ai-enablement': ['adkar', 'change management'],
  'ai_imp-l4-ai-center-of-excellence-coe-governance': ['center of excellence', 'ai coe'],
  'ind_dyn-l1-tier-1-oem-aftermarket-value-chain-mapping': ['tier-1', 'oem', 'value chain'],
  'ind_dyn-l3-demand-volatility-bullwhip-distortion': ['bullwhip', 'demand volatility'],
  'ind_dyn-l3-legacy-it-ot-silos-brownfield-integration': ['it/ot', 'brownfield'],
  'ind_dyn-l4-csrd-eu-taxonomy-esg-reporting-compliance': ['csrd', 'eu taxonomy', 'esg reporting'],
  'ind_dyn-l5-circular-economy-digital-product-passports': ['circular economy', 'digital product passport'],
  'ind_mgmt-l1-okr-analytical-deliverable-execution': ['okr', 'analytical deliverable'],
  'ind_mgmt-l1-crisp-dm-end-to-end-lifecycle-execution': ['crisp-dm'],
  'ind_mgmt-l2-agile-dual-track-discovery-delivery': ['agile', 'dual-track discovery'],
  'ind_mgmt-l3-npv-irr-payback-capital-budgeting': ['npv', 'irr', 'capital budgeting', 'capex', 'opex'],
  'ind_model-l1-north-star-metric-kpi-tree-decomposition': ['north star metric', 'kpi tree', 'oee', 'overall equipment effectiveness'],
  'ind_model-l1-cohort-retention-ltv-cac-unit-economics': ['cohort retention', 'ltv/cac', 'ltv', 'cac'],
  'others-predictive-maintenance': ['predictive maintenance', 'remaining useful life'],
  'ind_model-l4-production-simulation-digital-twin-calibra': ['digital twin', 'production simulation']
};

function runProperNounDetection() {
  const rawText = document.getElementById('detector-input').value.trim();
  if (!rawText) {
    alert('Please enter a website URL, upload a file, or paste course content into the input box.');
    return;
  }

  // Check if user entered ONLY a URL into the textarea
  if ((rawText.startsWith('http://') || rawText.startsWith('https://') || rawText.startsWith('www.')) && !rawText.includes('\n')) {
    fetchAndDetectUrl(rawText);
    return;
  }

  const textLower = rawText.toLowerCase();
  const hasSqlCtx = /\b(sql|database|query|queries|schema|table|warehouse|elt|etl|dbt|snowflake|postgres)\b/i.test(rawText);
  const hasHttpCtx = /\b(http|https|rest|restful|api|apis|endpoint|fastapi|flask|webhook)\b/i.test(rawText);
  const concepts = DATABASE.concepts || [];
  _detectedMatches = [];

  // Match each concept across Technical, Domain Knowledge, and Soft Skills tracks
  for (const c of concepts) {
    const cName = (c.name || '').toLowerCase();
    const cId = (c.id || '').toLowerCase();

    // Clean title without parentheses
    const mainTitle = cName.split('(')[0].trim();
    // Keywords inside parentheses
    const parenContent = (cName.match(/\(([^)]+)\)/) || [])[1] || '';
    const parenTerms = parenContent.split(/[,;/]/).map(t => t.trim().replace(/^['"]|['"]$/g, '')).filter(t => t.length > 2);

    let isMatch = false;

    // 1. Direct exact title match
    if (mainTitle.length >= 4 && textLower.includes(mainTitle)) {
      isMatch = true;
    }

    // 2. Meaningful multi-word sub-phrase match (splits compound titles on &, /, –, —)
    if (!isMatch) {
      const subPhrases = mainTitle.split(/[&/–—]/).map(s => s.trim()).filter(s => s.length >= 8 && s.includes(' '));
      for (const sp of subPhrases) {
        if (textLower.includes(sp)) {
          isMatch = true;
          break;
        }
      }
    }

    // 3. Curated semantic signal phrases (enables Soft Skills & Domain Knowledge detection)
    if (!isMatch && DETECTOR_CONCEPT_SIGNALS[cId]) {
      for (const sig of DETECTOR_CONCEPT_SIGNALS[cId]) {
        if (/^[a-z0-9]{2,4}$/i.test(sig)) {
          const rx = new RegExp(`\\b${sig.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'i');
          if (rx.test(rawText)) {
            isMatch = true;
            break;
          }
        } else if (textLower.includes(sig)) {
          isMatch = true;
          break;
        }
      }
    }

    // 4. Parenthetical proper-noun terms (filtered against generic English words to avoid false technical hits)
    if (!isMatch) {
      for (const term of parenTerms) {
        const tLow = term.toLowerCase();
        if (tLow.length <= 2) continue;
        if (DETECTOR_GENERIC_STOP_TERMS.has(tLow)) {
          if (['get','post','put','delete'].includes(tLow) && hasHttpCtx) {
            const rxUpper = new RegExp(`\\b${tLow.toUpperCase()}\\b`);
            if (rxUpper.test(rawText)) { isMatch = true; break; }
          } else if (['select','where','having','create','alter','insert','update'].includes(tLow) && hasSqlCtx) {
            const rxUpper = new RegExp(`\\b${tLow.toUpperCase()}\\b`);
            if (rxUpper.test(rawText)) { isMatch = true; break; }
          }
          continue;
        }
        const regex = new RegExp(`\\b${tLow.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'i');
        if (regex.test(rawText)) {
          isMatch = true;
          break;
        }
      }
    }

    if (isMatch) {
      _detectedMatches.push(c);
    }
  }

  renderDetectorResultsTable();
  showToast(`&#x26A1; Successfully detected ${_detectedMatches.length} curriculum proper nouns!`);
}

function renderDetectorResultsTable() {
  const resCard = document.getElementById('detector-results-card');
  const tbody = document.getElementById('detector-results-tbody');
  resCard.style.display = 'block';

  let done = 0, prog = 0, none = 0;
  for (const m of _detectedMatches) {
    const st = getStatus(m.id);
    if (st === 'done') done++;
    else if (st === 'progress') prog++;
    else none++;
  }

  document.getElementById('det-stat-total').textContent = _detectedMatches.length;
  document.getElementById('det-stat-done').textContent = done;
  document.getElementById('det-stat-prog').textContent = prog;
  document.getElementById('det-stat-none').textContent = none;

  if (_detectedMatches.length === 0) {
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:var(--ts);padding:24px;">No remaining detected curriculum proper nouns. All items have been assigned or cleared!</td></tr>';
    return;
  }

  const cats = DATABASE.categories || [];
  const levels = DATABASE.levels || [];

  tbody.innerHTML = _detectedMatches.map((m, idx) => {
    const st = getStatus(m.id);

    const catOptions = cats.map(c => 
      `<option value="${c.id}" ${c.id === m.category ? 'selected' : ''}>${escapeHtml(c.name)}</option>`
    ).join('');

    const lvlOptions = levels.map(l => 
      `<option value="${l.id}" ${l.id === m.level ? 'selected' : ''}>${escapeHtml(l.name)}</option>`
    ).join('');

    const stOptions = `
      <option value="none" ${st === 'none' ? 'selected' : ''} style="color:#94a3b8;">&#x25CB; To Learn</option>
      <option value="progress" ${st === 'progress' ? 'selected' : ''} style="color:#fbbf24;">&#x25F7; In Progress</option>
      <option value="done" ${st === 'done' ? 'selected' : ''} style="color:#4ade80;">&#x2714; Mastered</option>
    `;

    return `
      <tr>
        <td style="color:var(--tm);font-weight:600;">${idx + 1}</td>
        <td>
          <div style="font-weight:600;color:#fff;">${cleanCardName(m.name)}</div>
          <div style="font-size:10px;color:var(--ts);">${m.id}</div>
        </td>
        <td>
          <select class="filter-select" style="font-size:11px;padding:3px 8px;background:var(--bg3);color:#93c5fd;border:1px solid var(--bdr);border-radius:6px;cursor:pointer;" onchange="onDetectorChangeCategory('${m.id}', this.value)">
            ${catOptions}
          </select>
        </td>
        <td>
          <select class="filter-select" style="font-size:11px;padding:3px 8px;background:var(--bg3);color:#c4b5fd;border:1px solid var(--bdr);border-radius:6px;cursor:pointer;" onchange="onDetectorChangeLevel('${m.id}', this.value)">
            ${lvlOptions}
          </select>
        </td>
        <td>
          <select class="filter-select" style="font-size:11px;padding:3px 8px;background:var(--bg3);color:${st==='done'?'#4ade80':(st==='progress'?'#fbbf24':'#94a3b8')};border:1px solid var(--bdr);border-radius:6px;cursor:pointer;" onchange="onDetectorChangeStatus('${m.id}', this.value)">
            ${stOptions}
          </select>
        </td>
        <td>
          <div style="display:flex;gap:6px;">
            <button class="top-nav-btn" style="font-size:11px;padding:3px 8px;" onclick="openConceptModal('${m.id}')">Inspect</button>
            <button class="top-nav-btn primary" style="font-size:11px;padding:3px 8px;" onclick="openAddToWorkModal('${m.id}')">+ Add to Work</button>
          </div>
        </td>
      </tr>
    `;
  }).join('');
}


function onDetectorChangeCategory(cid, newCat) {
  const c = DATABASE.concepts.find(item => item.id === cid);
  if (!c) return;
  c.category = newCat;
  saveCustomConceptsState();
  renderGrid();
  updateStats();
  showToast(`Updated "${c.name}" track to ${newCat}`);
}

function onDetectorChangeLevel(cid, newLvl) {
  const c = DATABASE.concepts.find(item => item.id === cid);
  if (!c) return;
  c.level = newLvl;
  saveCustomConceptsState();
  renderGrid();
  updateStats();
  showToast(`Updated "${c.name}" level to ${newLvl}`);
}

function onDetectorChangeStatus(cid, newStatus) {
  setStatus(cid, newStatus);
  saveStatuses();
  renderGrid();
  updateStats();
  renderDetectorResultsTable();
  showToast(`Updated "${cid}" status to ${newStatus}`);
}

function cycleDetectorStatus(cid) {
  cycleStatus(null, cid);
  renderDetectorResultsTable();
}

function openAddToWorkModal(cid) {
  const c = DATABASE.concepts.find(item => item.id === cid);
  if (!c) {
    console.error('Concept not found:', cid);
    alert('Concept not found: ' + cid);
    return;
  }
  _currentDetectorCid = cid;

  const conceptTitle = cleanCardName(c.name);
  document.getElementById('add-work-concept-title').textContent = conceptTitle;
  document.getElementById('add-work-concept-meta').textContent = `${(c.category || '').toUpperCase()} • Level ${c.level || 'L1'}`;

  // Populate <select id="add-work-existing-select"> with deduplicated task names only
  const selectEl = document.getElementById('add-work-existing-select');
  const dl = document.getElementById('add-work-tasks-datalist');
  const taskSet = new Set();

  for (const s of S_WORK.sections) {
    for (const r of s.rows) {
      if (!r.cells) continue;
      for (const cell of r.cells) {
        for (const b of cell) {
          if (b.x && b.x.trim()) {
            taskSet.add(b.x.trim());
          }
        }
      }
    }
  }

  const sortedTasks = Array.from(taskSet).sort((a, b) => a.localeCompare(b, undefined, { sensitivity: 'base' }));

  const selectHtml = [
    '<option value="">-- Select an existing work block in My Work --</option>',
    '<option value="__NEW__" style="color:#fb923c;font-weight:700;">➕ [Create New Work Block...]</option>',
    ...sortedTasks.map(t => `<option value="${escapeHtml(t)}">${escapeHtml(t)}</option>`)
  ];

  selectEl.innerHTML = selectHtml.join('');

  // Populate datalist of existing unique task names
  dl.innerHTML = sortedTasks.map(t => `<option value="${escapeHtml(t)}"></option>`).join('');

  // Populate Row dropdown for new work (skip subheader inh rows & match semantic category!)
  const rowSelect = document.getElementById('add-work-new-row-select');
  const rowOpts = [];
  const conceptCat = (c.category || '').toLowerCase().trim();
  for (const s of S_WORK.sections) {
    for (const r of (s.rows || [])) {
      if (r.type === 'inh') continue;
      const label = `${s.title}: ${r.col1 || r.col2 || r.id}`;
      const isSel = (r.id === c.category || getRowCategory(r) === conceptCat) ? 'selected' : '';
      rowOpts.push(`<option value="${r.id}" ${isSel}>${escapeHtml(label)}</option>`);
    }
  }
  rowSelect.innerHTML = rowOpts.join('');

  // Populate Level dropdown for new work
  const lvSelect = document.getElementById('add-work-new-level-select');
  const targetLvIdx = parseWorkLevelIndex(c.level);
  lvSelect.innerHTML = (S_WORK.levels || ['L1','L2','L3','L4','L5']).map((l, idx) => {
    return `<option value="${idx}" ${idx === targetLvIdx ? 'selected' : ''}>${l}</option>`;
  }).join('');

  // Pre-select or clear input
  const inputEl = document.getElementById('add-work-target-input');
  inputEl.value = '';
  document.getElementById('add-work-target-hint').style.display = 'none';
  document.getElementById('add-work-new-fields').style.display = 'none';

  // DISPLAY MODAL - using both .show, .active and style.display to guarantee visibility
  const modalEl = document.getElementById('add-work-link-modal');
  modalEl.classList.add('show');
  modalEl.classList.add('active');
  modalEl.style.display = 'flex';
  selectEl.focus();
}

function closeAddWorkLinkModal() {
  const modalEl = document.getElementById('add-work-link-modal');
  if (modalEl) {
    modalEl.classList.remove('show');
    modalEl.classList.remove('active');
    modalEl.style.display = 'none';
  }
  _currentDetectorCid = null;
}

function onAddWorkExistingSelectChanged() {
  const selectEl = document.getElementById('add-work-existing-select');
  const inputEl = document.getElementById('add-work-target-input');
  const val = selectEl.value;

  if (!val) {
    inputEl.value = '';
    onAddWorkTargetInputChanged();
    return;
  }

  if (val === '__NEW__') {
    inputEl.value = '';
    inputEl.focus();
    onAddWorkTargetInputChanged();
    return;
  }

  inputEl.value = val;
  onAddWorkTargetInputChanged();
}

function onAddWorkTargetInputChanged() {
  const inputEl = document.getElementById('add-work-target-input');
  const val = (inputEl.value || '').trim();
  const hintEl = document.getElementById('add-work-target-hint');
  const newFields = document.getElementById('add-work-new-fields');
  const selectEl = document.getElementById('add-work-existing-select');

  if (!val) {
    hintEl.style.display = 'none';
    newFields.style.display = 'none';
    return;
  }

  // Count existing instances of this task name in My Work
  let matchCount = 0;
  for (const s of S_WORK.sections) {
    for (const r of s.rows || []) {
      for (const cell of r.cells || []) {
        for (const b of cell) {
          if (b.x && b.x.trim().toLowerCase() === val.toLowerCase()) {
            matchCount++;
          }
        }
      }
    }
  }

  hintEl.style.display = 'block';
  if (matchCount > 0) {
    hintEl.style.color = '#4ade80';
    hintEl.textContent = `🔗 Linking proper noun into existing block: "${val}" (${matchCount} instance${matchCount > 1 ? 's' : ''})`;
    newFields.style.display = 'none';
    // Update select dropdown value if matching
    if (selectEl) {
      for (const opt of selectEl.options) {
        if (opt.value.toLowerCase() === val.toLowerCase()) {
          selectEl.value = opt.value;
          break;
        }
      }
    }
  } else {
    hintEl.style.color = '#fb923c';
    hintEl.textContent = `➕ Creating NEW block "${val}" in My Work`;
    newFields.style.display = 'flex';
    if (selectEl) selectEl.value = '__NEW__';
  }
}

function confirmAddWorkLink() {
  const inputEl = document.getElementById('add-work-target-input');
  const taskName = (inputEl.value || '').trim();
  if (!taskName) {
    alert('Please enter or select a work block name.');
    return;
  }

  const cid = _currentDetectorCid;
  if (!cid) return;

  const concept = DATABASE.concepts.find(item => item.id === cid);
  const cTitle = concept ? cleanCardName(concept.name) : cid;

  try {
    // 1. Check if matching existing block(s)
    let found = false;
    let allLinked = new Set();
    let blockType = 'proj';
    for (const s of S_WORK.sections) {
      for (const r of s.rows || []) {
        for (const cell of r.cells || []) {
          for (const b of cell) {
            if (b.x && b.x.trim().toLowerCase() === taskName.toLowerCase()) {
              found = true;
              if (b.t) blockType = b.t;
              if (!b.linkedConcepts) b.linkedConcepts = [];
              if (!b.linkedConcepts.includes(cid)) {
                b.linkedConcepts.push(cid);
              }
              b.linkedConcepts.forEach(id => allLinked.add(id));
            }
          }
        }
      }
    }

    // 2. If not found, create new block
    if (!found) {
      const rowId = document.getElementById('add-work-new-row-select').value;
      const li = parseInt(document.getElementById('add-work-new-level-select').value, 10) || 0;
      const bType = document.getElementById('add-work-new-type-select').value || 'proj';

      const newBlock = {
        id: 'wb_' + Date.now() + '_' + Math.random().toString(36).substr(2, 4),
        t: bType,
        x: taskName,
        s: 'none',
        linkedConcepts: [cid]
      };

      let targetRow = null;
      for (const s of S_WORK.sections) {
        for (const r of s.rows || []) {
          if (r.type !== 'inh' && r.id === rowId) {
            targetRow = r;
            break;
          }
        }
        if (targetRow) break;
      }
      if (!targetRow && concept && concept.category) {
        targetRow = findWorkRowForCategory(concept.category);
      }
      if (targetRow) {
        if (!Array.isArray(targetRow.cells)) targetRow.cells = [[], [], [], [], []];
        while (targetRow.cells.length <= li) targetRow.cells.push([]);
        targetRow.cells[li].push(newBlock);
      }
      try {
        syncProjectAcrossMyWork(taskName, bType, [cid]);
      } catch (err) {
        console.warn('sync error:', err);
      }
    } else {
      allLinked.add(cid);
      try {
        syncProjectAcrossMyWork(taskName, blockType, Array.from(allLinked));
      } catch (err) {
        console.warn('sync error:', err);
      }
    }

    // 3. Save work state & render
    try {
      pushWorkHistory();
      renderWorkRoadmap();
      renderAllLearning();
      saveWorkState(true);
    } catch (err) {
      console.warn('save error:', err);
    }
  } finally {
    // 4. Remove this concept from the detector results!
    _detectedMatches = _detectedMatches.filter(m => m.id !== cid);
    renderDetectorResultsTable();

    // 5. Close modal & show toast
    closeAddWorkLinkModal();
    showToast(`&#x2705; Added "${cTitle}" to "${taskName}" and removed from detector results!`, '#4ade80');
  }
}

// Helpers
function escapeHtml(s) {
  return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function cleanCardName(s) {
  return String(s || '').replace(/[\u{1F300}-\u{1F9FF}]/gu, '').replace(/[•·]/g, '').trim();
}

// Clean fallback converter for mathematical expressions when KaTeX is unavailable
function cleanLatexFallback(math, display) {
  let s = String(math || '').trim();
  s = s.replace(/\\text\{([^\}]+)\}/g, '$1');
  s = s.replace(/\\mathrm\{([^\}]+)\}/g, '$1');
  s = s.replace(/\\mathbf\{([^\}]+)\}/g, '$1');
  s = s.replace(/\\mathcal\{([^\}]+)\}/g, '$1');
  s = s.replace(/\\frac\{([^\}]+)\}\{([^\}]+)\}/g, '($1 / $2)');
  s = s.replace(/\\sum_\{([^\}]+)\}\^\{([^\}]+)\}/g, '∑($1 to $2)');
  s = s.replace(/\\sum_\{([^\}]+)\}/g, '∑($1)');
  s = s.replace(/\\prod_\{([^\}]+)\}\^\{([^\}]+)\}/g, '∏($1 to $2)');
  s = s.replace(/\\int_\{([^\}]+)\}\^\{([^\}]+)\}/g, '∫($1 to $2)');
  s = s.replace(/\\lim_\{([^\}]+)\}/g, 'lim($1)');
  s = s.replace(/\\sqrt\{([^\}]+)\}/g, '√($1)');
  s = s.replace(/\\left\(/g, '(').replace(/\\right\)/g, ')');
  s = s.replace(/\\left\[/g, '[').replace(/\\right\]/g, ']');
  s = s.replace(/\\left\\\{/g, '{').replace(/\\right\\\}/g, '}');
  s = s.replace(/\\left\|/g, '|').replace(/\\right\|/g, '|');
  s = s.replace(/\\Vert/g, '‖').replace(/\\vert/g, '|');
  s = s.replace(/\\sigma/g, 'σ').replace(/\\pi/g, 'π').replace(/\\beta/g, 'β');
  s = s.replace(/\\alpha/g, 'α').replace(/\\theta/g, 'θ').replace(/\\lambda/g, 'λ');
  s = s.replace(/\\mu/g, 'μ').replace(/\\gamma/g, 'γ').replace(/\\delta/g, 'δ');
  s = s.replace(/\\epsilon/g, 'ε').replace(/\\eta/g, 'η').replace(/\\phi/g, 'φ');
  s = s.replace(/\\rho/g, 'ρ').replace(/\\tau/g, 'τ').replace(/\\omega/g, 'ω');
  s = s.replace(/\\Delta/g, 'Δ').replace(/\\Theta/g, 'Θ').replace(/\\Sigma/g, 'Σ');
  s = s.replace(/\\Omega/g, 'Ω').replace(/\\nabla/g, '∇');
  s = s.replace(/\\in/g, '∈').replace(/\\notin/g, '∉');
  s = s.replace(/\\le/g, '≤').replace(/\\ge/g, '≥').replace(/\\ne/g, '≠');
  s = s.replace(/\\approx/g, '≈').replace(/\\sim/g, '∼').replace(/\\propto/g, '∝');
  s = s.replace(/\\cdot/g, '·').replace(/\\times/g, '×').replace(/\\pm/g, '±');
  s = s.replace(/\\to/g, '→').replace(/\\rightarrow/g, '→').replace(/\\leftarrow/g, '←');
  s = s.replace(/\\mapsto/g, '↦').replace(/\\implies/g, '⟹');
  s = s.replace(/\\infty/g, '∞').replace(/\\partial/g, '∂');
  s = s.replace(/\\quad/g, '   ').replace(/\\qquad/g, '      ');
  s = s.replace(/\\,/g, ' ').replace(/\\;/g, ' ').replace(/\\!/g, '');
  s = s.replace(/\\ln/g, 'ln').replace(/\\log/g, 'log').replace(/\\exp/g, 'exp');
  s = s.replace(/\\sin/g, 'sin').replace(/\\cos/g, 'cos').replace(/\\tan/g, 'tan');
  s = s.replace(/\\min/g, 'min').replace(/\\max/g, 'max');
  s = s.replace(/\\arg\\min/g, 'argmin').replace(/\\arg\\max/g, 'argmax');
  s = s.replace(/\\cup/g, '∪').replace(/\\cap/g, '∩').replace(/\\setminus/g, ' \\ ');
  s = s.replace(/\\bowtie/g, '⋈').replace(/\\ltimes/g, '⋉').replace(/\\rtimes/g, '⋊');
  s = s.replace(/\\parallel/g, '∥').replace(/\\subset/g, '⊂');
  s = s.replace(/\\mid/g, '|').replace(/\\;/g, ';');
  s = s.replace(/\\\\/g, ' | ');
  s = s.replace(/\\/g, '');
  
  if (display) {
    return `<div class="math-fallback-block" style="margin:10px 0;padding:8px 14px;background:rgba(255,255,255,0.05);border-left:3px solid #60a5fa;border-radius:4px;font-family:'JetBrains Mono',monospace;color:#93c5fd;text-align:center;overflow-x:auto;">${escapeHtml(s)}</div>`;
  } else {
    return `<span class="math-fallback-inline" style="font-family:'JetBrains Mono',monospace;color:#93c5fd;padding:1px 4px;background:rgba(255,255,255,0.04);border-radius:3px;">${escapeHtml(s)}</span>`;
  }
}

function renderMd(text) {
  if (!text) return '';

  const mathBlocks = [];

  // 1. Protect code blocks first so math expressions inside code are untouched
  const codeBlocks = [];
  let cleanText = String(text).replace(/(```[\s\S]*?```|`[^`\n]+`)/g, (match) => {
    const idx = codeBlocks.length;
    codeBlocks.push(match);
    return `%%%CODE_BLOCK_${idx}%%%`;
  });

  // 2. Extract display math $$...$$ and \[...\]
  cleanText = cleanText.replace(/\$\$([\s\S]*?)\$\$/g, (match, inner) => {
    const idx = mathBlocks.length;
    mathBlocks.push({ math: inner.trim(), display: true });
    return `%%%MATH_BLOCK_${idx}%%%`;
  });
  cleanText = cleanText.replace(/\\\[([\s\S]*?)\\\]/g, (match, inner) => {
    const idx = mathBlocks.length;
    mathBlocks.push({ math: inner.trim(), display: true });
    return `%%%MATH_BLOCK_${idx}%%%`;
  });

  // 3. Extract inline math \(...\) and $...$
  cleanText = cleanText.replace(/\\\(([\s\S]*?)\\\)/g, (match, inner) => {
    const idx = mathBlocks.length;
    mathBlocks.push({ math: inner.trim(), display: false });
    return `%%%MATH_BLOCK_${idx}%%%`;
  });
  cleanText = cleanText.replace(/(?<!\$)\$(?!\$)([^\$\n]+?)(?<!\$)\$(?!\$)/g, (match, inner) => {
    const idx = mathBlocks.length;
    mathBlocks.push({ math: inner.trim(), display: false });
    return `%%%MATH_BLOCK_${idx}%%%`;
  });

  // 4. Restore code blocks
  cleanText = cleanText.replace(/%%%CODE_BLOCK_(\d+)%%%/g, (match, idx) => {
    return codeBlocks[parseInt(idx, 10)] || match;
  });

  // 5. Parse markdown via marked
  let html = cleanText;
  if (window.marked) {
    try {
      html = marked.parse(cleanText);
    } catch (e) {
      html = escapeHtml(cleanText);
    }
  } else {
    html = escapeHtml(cleanText);
  }

  // 6. Replace math placeholders with KaTeX or clean fallback (never expose raw LaTeX)
  html = html.replace(/%%%MATH_BLOCK_(\d+)%%%/g, (match, idx) => {
    const item = mathBlocks[parseInt(idx, 10)];
    if (!item) return match;

    if (window.katex && typeof window.katex.renderToString === 'function') {
      try {
        const rendered = window.katex.renderToString(item.math, {
          displayMode: item.display,
          throwOnError: true
        });
        return rendered;
      } catch (err) {
        return cleanLatexFallback(item.math, item.display);
      }
    } else {
      return cleanLatexFallback(item.math, item.display);
    }
  });

  return html;
}

function downloadWorkingSqlFile() {
  try {
    const escSql = (s) => "'" + String(s || '').replace(/'/g, "''") + "'";
    const lines = [
      '-- Data Science Working System SQL Export',
      '-- Generated: ' + new Date().toISOString(),
      '',
      'CREATE TABLE IF NOT EXISTS concepts (',
      '  id TEXT PRIMARY KEY,',
      '  name TEXT NOT NULL,',
      '  category TEXT NOT NULL,',
      '  level TEXT NOT NULL,',
      '  status TEXT NOT NULL DEFAULT \'none\'',
      ');',
      '',
      'CREATE TABLE IF NOT EXISTS work_blocks (',
      '  id TEXT PRIMARY KEY,',
      '  section_id TEXT,',
      '  row_id TEXT,',
      '  level_code TEXT,',
      '  title TEXT NOT NULL,',
      '  block_type TEXT NOT NULL,',
      '  status TEXT NOT NULL DEFAULT \'none\'',
      ');',
      '',
      'CREATE TABLE IF NOT EXISTS work_concept_links (',
      '  work_id TEXT NOT NULL,',
      '  concept_id TEXT NOT NULL,',
      '  PRIMARY KEY (work_id, concept_id)',
      ');',
      ''
    ];
    for (const c of (DATABASE.concepts || [])) {
      const st = getStatus(c.id);
      lines.push(`INSERT OR REPLACE INTO concepts (id, name, category, level, status) VALUES (${escSql(c.id)}, ${escSql(c.name)}, ${escSql(c.category)}, ${escSql(c.level)}, ${escSql(st)});`);
    }
    lines.push('');
    for (const sec of (S_WORK && S_WORK.sections ? S_WORK.sections : [])) {
      for (const row of (sec.rows || [])) {
        for (let li = 0; li < (row.cells || []).length; li++) {
          const lvl = (S_WORK.levels && S_WORK.levels[li]) || ('L' + (li + 1));
          for (const b of (row.cells[li] || [])) {
            lines.push(`INSERT OR REPLACE INTO work_blocks (id, section_id, row_id, level_code, title, block_type, status) VALUES (${escSql(b.id)}, ${escSql(sec.id)}, ${escSql(row.id)}, ${escSql(lvl)}, ${escSql(b.x)}, ${escSql(b.t || 'other')}, ${escSql(b.s || 'none')});`);
            for (const cid of (b.linkedConcepts || [])) {
              lines.push(`INSERT OR IGNORE INTO work_concept_links (work_id, concept_id) VALUES (${escSql(b.id)}, ${escSql(cid)});`);
            }
          }
        }
      }
    }
    const blob = new Blob([lines.join('\n')], { type: 'application/sql;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'roadmap_system.sql';
    document.body.appendChild(a);
    a.click();
    setTimeout(() => { document.body.removeChild(a); URL.revokeObjectURL(url); }, 100);
    showToast('&#x1F4BE; Downloaded roadmap_system.sql!');
  } catch (e) {
    console.error('SQL download failed:', e);
    showToast('SQL download failed', '#ef4444');
  }
}

function showToast(msg, col='#4ade80') {
  let t = document.getElementById('toast');
  if (!t) {
    t = document.createElement('div');
    t.id = 'toast';
    t.style.cssText = 'position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:#1e3a5f;border:1px solid;color:#f1f5f9;padding:10px 22px;border-radius:99px;font-size:12.5px;font-weight:600;z-index:900;transition:opacity .4s;pointer-events:none;';
    document.body.appendChild(t);
  }
  t.innerHTML = msg;
  t.style.borderColor = col;
  t.style.opacity = '1';
  clearTimeout(t._tid);
  t._tid = setTimeout(() => t.style.opacity = '0', 2500);
}

// ============================================================
// INITIALIZATION
// ============================================================
document.addEventListener('DOMContentLoaded', async () => {
  DATABASE = JSON.parse(JSON.stringify(DEFAULT_DATABASE));
  
  try {
    const rawSt = localStorage.getItem(LEARN_STATUS_KEY) || localStorage.getItem('DS_LEARN_STATUSES_SYNC');
    STATUSES = rawSt ? JSON.parse(rawSt) : JSON.parse(JSON.stringify(DATABASE.default_statuses || {}));
  } catch (e) {
    STATUSES = JSON.parse(JSON.stringify(DATABASE.default_statuses || {}));
  }

  loadCustomConceptsState();
  S_WORK = loadWorkState();
  const initialBackfilled = backfillLinkedWorkBlocks();
  if (initialBackfilled > 0) {
    try { localStorage.setItem(WORK_SAVE_KEY, JSON.stringify(S_WORK)); } catch (e) {}
  }
  populateWorkDlgSubjectDropdown();

  renderWorkRoadmap();
  pushWorkHistory();
  renderAllLearning();
  pushLearnHistory();
  syncWorkingSummaryToSharedStorage();

  // Hydrate Shared IndexedDB (cross-system persistence across page navigation & reloads)
  try {
    const [idbPos, idbDelta, idbSt, idbWork] = await Promise.all([
      idbGet('DS_INFO_POSITIONS_V3'),
      idbGet(LEARN_CUSTOM_CONCEPTS_DELTA_KEY),
      idbGet(LEARN_STATUS_KEY),
      idbGet('DS_WORKING_WORK_FULL')
    ]);
    let needsLearnRefresh = false;
    let needsWorkRefresh = false;
    const baseLen = (typeof RAW_BASELINE_POSITIONS !== 'undefined' && Array.isArray(RAW_BASELINE_POSITIONS)) ? RAW_BASELINE_POSITIONS.length : 0;
    let latestPos = null;
    try {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 1200);
      const resp = await fetch(`${WS_SYNC_SERVER_BASE}/api/positions`, { signal: controller.signal });
      clearTimeout(timer);
      if (resp.ok) {
        const d = await resp.json();
        if (d && Array.isArray(d.positions) && d.positions.length >= baseLen) latestPos = d.positions;
      }
    } catch (e) {}
    if (!latestPos) {
      const idbPosV4 = await idbGet(WS_STORAGE_KEY_POS);
      if (Array.isArray(idbPosV4) && idbPosV4.length >= baseLen) latestPos = idbPosV4;
    }
    if (latestPos && Array.isArray(latestPos) && latestPos.length >= baseLen) {
      window._IDB_POSITIONS_CACHE = latestPos;
      getMarketDemandData(true);
      needsLearnRefresh = true;
      needsWorkRefresh = true;
    }
    if (idbDelta && typeof idbDelta === 'object' && Array.isArray(idbDelta.patches)) {
      _applyCustomConceptPatches(idbDelta.patches);
      if (Array.isArray(idbDelta.categories) && idbDelta.categories.length > 0) DATABASE.categories = idbDelta.categories;
      if (Array.isArray(idbDelta.levels) && idbDelta.levels.length > 0) DATABASE.levels = idbDelta.levels;
      if (idbDelta.subheaders) DATABASE.subheaders = idbDelta.subheaders;
      if (Array.isArray(idbDelta.deletedIds) && idbDelta.deletedIds.length > 0) {
        const del = new Set(idbDelta.deletedIds);
        DATABASE.concepts = DATABASE.concepts.filter(c => !del.has(c.id));
      }
      populateWorkDlgSubjectDropdown();
      needsLearnRefresh = true;
    }
    if (idbSt && typeof idbSt === 'object' && Object.keys(idbSt).length > 0) {
      STATUSES = Object.assign({}, STATUSES, idbSt);
      needsLearnRefresh = true;
    }
    if (idbWork && idbWork.sections && idbWork.levels) {
      if (!localStorage.getItem(WORK_SAVE_KEY)) {
        S_WORK = migrateWorkStructure(idbWork);
        needsWorkRefresh = true;
      }
    }
    const postIdbBackfilled = backfillLinkedWorkBlocks();
    if (postIdbBackfilled > 0) {
      try { localStorage.setItem(WORK_SAVE_KEY, JSON.stringify(S_WORK)); } catch (e) {}
      syncWorkingSummaryToSharedStorage();
      needsWorkRefresh = true;
    }
    if (needsWorkRefresh) renderWorkRoadmap();
    if (needsLearnRefresh) renderAllLearning();
  } catch (e) {}

  _workingBootComplete = true;

  // Support direct modal deep-linking from URL params/hash (e.g. ?concept=prog_01 or #concept=prog_01)
  try {
    const params = new URLSearchParams(window.location.search || (window.location.hash ? window.location.hash.replace(/^#\/?/, '?') : ''));
    const cid = params.get('concept') || params.get('cid');
    if (cid && typeof openConceptModal === 'function') {
      setTimeout(() => openConceptModal(cid), 300);
    }
  } catch (e) {}
});
</script>
</body>
</html>
"""

def generate():
    db_json = json.dumps(LEARNING_DB, ensure_ascii=False)
    work_json = json.dumps(WORK_DATA, ensure_ascii=False)
    
    pos_json = json.dumps(BASELINE_POSITIONS, ensure_ascii=False)
    html = HTML_TEMPLATE.replace("__BASELINE_POSITIONS_PLACEHOLDER__", pos_json)
    html = html.replace("__DATABASE_PLACEHOLDER__", db_json)
    html = html.replace("__WORK_DATA_PLACEHOLDER__", work_json)
    
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)
        
    print(f"[SUCCESS] Generated {OUT_FILE} ({len(html):,} bytes)")

    # Also update gen_learning_dashboard.py
    gen_script = f'''# gen_learning_dashboard.py
# Compiles learning_database.json and my_work_data.json into the unified Working System (learning_dashboard.html)
import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "learning_database.json")
WORK_DATA_FILE = os.path.join(BASE_DIR, "my_work_data.json")
POSITIONS_DB_FILE = os.path.join(BASE_DIR, "positions_database.json")
with open(POSITIONS_DB_FILE, "r", encoding="utf-8") as f:
    POSITIONS_DATA = json.load(f)
BASELINE_POSITIONS = POSITIONS_DATA.get("positions") or POSITIONS_DATA.get("all_positions") or POSITIONS_DATA.get("base_positions", [])
OUT_FILE = os.path.join(BASE_DIR, "learning_dashboard.html")

with open(DB_FILE, "r", encoding="utf-8") as f:
    DB = json.load(f)

with open(WORK_DATA_FILE, "r", encoding="utf-8") as f:
    WORK_DATA = json.load(f)

HTML_TEMPLATE = r"""{HTML_TEMPLATE}"""

def generate():
    db_json = json.dumps(DB, ensure_ascii=False)
    work_json = json.dumps(WORK_DATA, ensure_ascii=False)
    
    pos_json = json.dumps(BASELINE_POSITIONS, ensure_ascii=False)
    html = HTML_TEMPLATE.replace("__BASELINE_POSITIONS_PLACEHOLDER__", pos_json)
    html = html.replace("__DATABASE_PLACEHOLDER__", db_json)
    html = html.replace("__WORK_DATA_PLACEHOLDER__", work_json)
    
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)
        
    print(f"[SUCCESS] Generated {{OUT_FILE}} ({{len(html):,}} bytes)")

if __name__ == "__main__":
    generate()
'''
    with open(GEN_PY_FILE, "w", encoding="utf-8") as f:
        f.write(gen_script)
    print(f"[SUCCESS] Updated generator script: {GEN_PY_FILE}")

if __name__ == "__main__":
    generate()
