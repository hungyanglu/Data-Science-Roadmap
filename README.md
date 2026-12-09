# Data Science Career Intelligence System

An **AI-assisted** four-system interactive career intelligence and job-market analytics product for Data Science professionals. Designed and built with AI assistance, it connects a structured **5-tier (L1–L5) competency ontology** with **live European & global ATS job-market data**, **personal learning & work tracking**, and **job-specific application and interview preparation** — all synchronized in real time.

**Live Demo (GitHub Pages):** https://hungyanglu.github.io/Data-Science-Roadmap/dashboard.html

> **Public GitHub Privacy Notice:** All personal information (name, photo, contact details, resumes/cover letters, work experience, and personal project records) has already been removed from the files and pages published on GitHub. As a result, personal sections across the dashboards—including **My Work** (`my_work_data.json`), **Reference Documents** (`reference_docs_data.json`), and the **Candidate Profile / Resume & Cover Letter Generator** (`tab1_resume_engine.js` & `assessment_dashboard.html`)—intentionally start **blank** so you can enter your own information locally.

---

## Overview of the Four Systems

| # | System | File | Core Purpose |
|---|---|---|---|
| 1 | **Central System** *(Central Function System)* | `dashboard.html` | Master competency definition matrix across **15 tracks** (7 Technical, 5 Domain Knowledge, 3 Soft Skills) and **5 mastery levels (L1–L5)** with editable level definitions and notes. |
| 2 | **Working System** | `learning_dashboard.html` | Personal execution & mastery tracker featuring **My Work** (task/project evidence), **Learning Roadmap** (**561 canonical concepts** with prerequisite/downstream dependency graphs, KaTeX math formulas, landmark papers, and live market demand), and **Course Proper Noun Detector** (PDF/DOCX/PPTX/URL/text concept mapping). |
| 3 | **Information System** | `information_dashboard.html` | Live ATS job-market intelligence backed by a unified **480-position** database (**8,200+ skill requirements**, **120 employers**, **26 industries**, **7 European countries**) with direct concrete ATS posting links (Greenhouse, Ashby, Lever, SmartRecruiters, Personio, Zalando, Booking.com), **12 interconnected filters**, and **4 analytical views**. |
| 4 | **Assessment Preparation System** | `assessment_dashboard.html` | Role-targeted preparation featuring a **JD-Adapted Resume & Cover Letter Generator**, a **6-Module Interview Questions Generator** (Excel `.xlsx` & SQL export), and a **15-Subject Concept Recommender** ranked by market demand, salary benchmarks, and personal skill gaps. |

---

## Key Features

### 1. Central System (`dashboard.html`)
* Defines the canonical **15-track × L1–L5** competency framework across Technical, Domain Knowledge, and Soft Skills.
* Interactive matrix editing (add/remove rows and columns, edit level definitions and notes, undo/redo history) and top-level navigation across all four systems.

### 2. Data Science Working System (`learning_dashboard.html`)
* **My Work (Task Execution):** Organizes projects, certifications, research papers, and practical deliverables across Technical, Domain Knowledge, and Soft Skills, linked directly to curriculum concepts. *(Starts blank in the public GitHub version—backed by the sanitized `my_work_data.json` template—so you can add your own work items.)*
* **Learning Roadmap (Concept Mastery):** Tracks **561 canonical concepts** with traffic-light progress (`To Learn` / `In Progress` / `Done`), prerequisite & downstream hover highlighting, KaTeX mathematical typesetting, landmark papers, and live ATS market demand synced from the Information System.
* **Course Proper Noun Detector:** Scans pasted text, web URLs, or uploaded PDF/DOCX/PPTX study materials to detect covered curriculum concepts and highlight remaining gaps.

### 3. Data Science Information System (`information_dashboard.html`)
* **Unified Positions Database (`positions_database.json`):** Stores all positions in a single unified `positions` array (no base/reserve split) plus a **900+ live ATS posting pool** for expanding the dataset via **Add 20 Positions**.
* **Verified Direct ATS Links:** Every `open` position links directly to its concrete ATS job page (never generic career homepages) with matched ATS platform badges; roles without public ATS endpoints are marked `restricted` or `close`.
* **12 Interconnected Filters:** Status, Country, Salary, Role Category, Industry, City, Work Type, Seniority Level, Experience, Visa Sponsorship, Working Language, and Publish Date range.
* **4 Interactive Views:**
  1. *Demand Matrix (Central View)* — Subject × Level heatmap with 3-tab drill-down modals (Proper Noun Demand, Industry Distribution, Position Distribution).
  2. *Proper Nouns Market Demand Table* — Concept-level posting counts, company reach, benchmark salary, live learning status, and linked My Work count.
  3. *All ATS Positions Directory* — Searchable job cards with live skill readiness breakdowns, direct ATS apply links, and 2-tab Job Specification Modals (*Skills & Readiness Analysis* + *Full Job Description*).
  4. *Visualization* — Average Salary by Subject, Position Demand & Proportion by Subject, interactive Proper Nouns ROI Quadrant (demand proportion vs. salary), and Top Industries Average Salary.

### 4. Data Science Assessment Preparation System (`assessment_dashboard.html`)
* Shares the same 12-filter target position engine and live ATS pool as the Information System.
* **Tab 1 — Resume & Cover Letter Generator:** Structured candidate profile inputs paired with live JD-adapted **Customized Resume & Cover Letter (Output)** highlighting ATS skill matches and tailored phrasing per target role.
* **Tab 2 — Interview Questions Generator (6 Modules):** *1. Resume & Cover Letter* (unlocks when Customized Output in Tab 1 has content), *2. Behavioral Questions*, *3. Technical Questions*, *4. Coding / SQL & Practical Case*, *5. Domain Knowledge*, and *6. Company & Position* (unlocks when a target position is selected), with iterative `+5 Q&As` generation and `.xlsx` / `.sql` export.
* **Tab 3 — Concept Recommender (15 Subjects):** Prioritizes next learning targets by combining target-role demand, salary signals, Working System progress, and linked My Work evidence.

---

## Quick Start

### Option A: View Directly (Static / GitHub Pages)
Visit the live GitHub Pages site at https://hungyanglu.github.io/Data-Science-Roadmap/dashboard.html (or open `index.html` / any of the four `.html` dashboards directly in a modern browser such as Chrome, Edge, or Firefox).
* Changes to learning statuses, profile inputs, and added positions automatically persist in browser storage (`localStorage` + `IndexedDB`) and sync across open tabs via `BroadcastChannel`.
* Use the **Save DB JSON** button in `information_dashboard.html` to export an updated `positions_database.json` at any time.

### Option B: Run Locally with Live Disk Sync & ATS Refresh

**Prerequisites:** Python 3.10+ (standard library only for all core build scripts, live ATS refresh, and JSON sync).

1. **Refresh live ATS links & unified positions database** *(optional, requires internet)*:
   ```bash
   python update_positions_db_ats.py
   ```
2. **Rebuild the dashboards**:
   ```bash
   python build_information_dashboard.py
   python build_working_system.py
   python build_assessment_dashboard.py
   ```
   *(Keep `dashboard.html` as-is; do not overwrite it with older template scripts.)*
3. **Start the local sync server (Port `8765`)** for instant automatic persistence back to `positions_database.json`:
   ```bash
   python sync_server.py
   ```
   *(On Windows, you can also double-click `start_sync_server.bat`.)*
4. **Optional — Action Logger Server (Port `8766`):**
   To record all dashboard interactions into `dashboard_actions.log` without modifying any HTML files:
   ```bash
   python dashboard_logger_server.py
   ```
   Then open `http://127.0.0.1:8766/dashboard.html`.

**Optional Python packages** *(only needed for extra `sync_server.py` endpoints)*:
* `openpyxl` — SQLite & Excel workbook synchronization (`/api/save` via `sync_system.py`).
* `pymupdf` (or `pypdf`), `python-docx`, `python-pptx` — server-side document parsing (`/api/parse_file`) in the Working System.

---

## Core Project Structure

```text
.
├── index.html                        # GitHub Pages entry redirect -> dashboard.html
├── dashboard.html                    # 1. Central System (Central Function System)
├── learning_dashboard.html           # 2. Data Science Working System
├── information_dashboard.html        # 3. Data Science Information System
├── assessment_dashboard.html         # 4. Data Science Assessment Preparation System
├── build_working_system.py           # Builds learning_dashboard.html
├── build_information_dashboard.py    # Builds information_dashboard.html
├── build_assessment_dashboard.py     # Builds assessment_dashboard.html
├── tab1_resume_engine.js             # Tab 1 customization engine for Assessment System
├── update_positions_db_ats.py        # Queries public ATS APIs & updates positions_database.json
├── sync_server.py                    # Local HTTP sync server (Port 8765)
├── sync_system.py                    # SQLite / SQL / Excel sync helper
├── dashboard_logger_server.py        # Optional non-invasive action logger (Port 8766)
├── positions_database.json           # Unified ATS positions & live posting pool
├── learning_database.json            # 561 canonical concepts across 15 subjects (L1–L5)
├── my_work_data.json                 # Blank sanitized My Work matrix (no personal projects/records)
├── reference_docs_data.json          # Blank resume/cover letter template container
├── central_system_data.json          # Central competency matrix data
└── katex.min.css / katex.min.js / auto-render.min.js / marked.min.js / jszip.min.js
```

---

## Architecture, Synchronization & Privacy

* **AI-Assisted Product:** This project was developed with AI assistance across architecture design, competency ontology curation, job-market data structuring, and interactive dashboard engineering.
* **Frontend:** Vanilla HTML5, CSS3, and modular JavaScript with local offline-ready assets (`KaTeX`, `marked.js`, `JSZip`).
* **Cross-System State Sync:** `IndexedDB` (`DS_UNIFIED_DB`), `localStorage` deltas, `BroadcastChannel('DS_SYSTEM_SYNC')`, and optional local REST endpoints (`GET /api/positions`, `POST /api/positions/save`) via `sync_server.py`.
* **Privacy & Blank Personal State:** All files and live web pages published on GitHub have had personal information removed (name, headshot photo, contact details, resumes/cover letters, work experience, and personal project history). Consequently, personal information fields in the dashboards (such as **My Work** in `learning_dashboard.html` and the **Candidate Profile / Resume & Cover Letter Generator** in `assessment_dashboard.html`) start **blank** by design—anything you type or add stays local in your browser or local files.
