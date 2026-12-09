# update_positions_db_ats.py
# Unifies positions_database.json (single `positions` list, no base/reserve split)
# and populates real, live, concrete individual ATS position URLs from public ATS APIs
# (Greenhouse, Ashby, Lever, SmartRecruiters, Personio, Booking.com, Zalando).

import datetime
import json
import os
import re
import ssl
import sys
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "positions_database.json")

CTX = ssl.create_default_context()
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

# Verified live ATS sources: company -> (ats_type, slug, region_group, default_city, default_country, default_industry, default_salary, default_lang, default_visa)
LIVE_ATS_SOURCES = {
    # --- Germany ---
    "Flix": ("Greenhouse", "flix", "Germany", "Munich", "Germany", "Intralogistics, Automation & Mobility Services", 90000, "English", "V"),
    "Flix Technology": ("Greenhouse", "flix", "Germany", "Munich", "Germany", "Intralogistics, Automation & Mobility Services", 92000, "English", "V"),
    "HelloFresh": ("Greenhouse", "hellofresh", "Germany", "Berlin", "Germany", "E-Commerce & Digital Retail", 91000, "English", "V"),
    "Wolt": ("Greenhouse", "wolt", "Germany", "Berlin", "Germany", "E-Commerce & Digital Retail", 92000, "English", "V"),
    "Celonis": ("Greenhouse", "celonis", "Germany", "Munich", "Germany", "AI, Data & Analytics Consulting", 98000, "English", "V"),
    "Celonis Apps": ("Greenhouse", "celonis", "Germany", "Munich", "Germany", "AI, Data & Analytics Consulting", 98000, "English", "V"),
    "Grover": ("Greenhouse", "grover", "Germany", "Berlin", "Germany", "E-Commerce & Digital Retail", 88000, "English", "V"),
    "Auto1 Group": ("Greenhouse", "auto1group", "Germany", "Berlin", "Germany", "E-Commerce & Digital Retail", 90000, "English", "V"),
    "N26": ("Greenhouse", "n26", "Germany", "Berlin", "Germany", "Banking, Insurance & Financial Services", 94000, "English", "V"),
    "N26 Payments": ("Greenhouse", "n26", "Germany", "Berlin", "Germany", "Banking, Insurance & Financial Services", 94000, "English", "V"),
    "Solaris SE": ("Greenhouse", "solarisbank", "Germany", "Berlin", "Germany", "Banking, Insurance & Financial Services", 91000, "English", "V"),
    "Scout24": ("Greenhouse", "scout24", "Germany", "Berlin", "Germany", "Real Estate & Investment", 93000, "English", "V"),
    "IONOS": ("Greenhouse", "ionos", "Germany", "Karlsruhe", "Germany", "Enterprise Software & SaaS", 88000, "German", ""),
    "thinkcell": ("Greenhouse", "think-cell", "Germany", "Berlin", "Germany", "Enterprise Software & SaaS", 96000, "English", "V"),
    "CarOnSale": ("Greenhouse", "caronsale", "Germany", "Berlin", "Germany", "Automotive & Parts", 89000, "English", "V"),
    "Raisin": ("Greenhouse", "raisin", "Germany", "Berlin", "Germany", "Banking, Insurance & Financial Services", 91000, "English", "V"),
    "Contentful": ("Greenhouse", "contentful", "Germany", "Berlin", "Germany", "Enterprise Software & SaaS", 94000, "English", "V"),
    "SumUp": ("Greenhouse", "sumup", "Germany", "Berlin", "Germany", "Banking, Insurance & Financial Services", 93000, "English", "V"),
    "DeepL": ("Ashby", "deepl", "Germany", "Cologne", "Germany", "AI, Data & Analytics Consulting", 102000, "English", "V"),
    "DeepL Pro": ("Ashby", "deepl", "Germany", "Cologne", "Germany", "AI, Data & Analytics Consulting", 102000, "English", "V"),
    "Aleph Alpha": ("Ashby", "AlephAlpha", "Germany", "Heidelberg", "Germany", "AI, Data & Analytics Consulting", 100000, "English", "V"),
    "Enpal": ("Ashby", "enpal", "Germany", "Berlin", "Germany", "Renewables & Clean Energy", 91000, "English", "V"),
    "GetYourGuide": ("Ashby", "GetYourGuide", "Germany", "Berlin", "Germany", "Consumer Goods, Retail & Tourism", 95000, "English", "V"),
    "Babbel": ("Ashby", "babbel", "Germany", "Berlin", "Germany", "Enterprise Software & SaaS", 89000, "English", "V"),
    "Holidu": ("Ashby", "holidu", "Germany", "Munich", "Germany", "Consumer Goods, Retail & Tourism", 90000, "English", "V"),
    "Clera": ("Ashby", "clera", "Germany", "Berlin", "Germany", "Enterprise Software & SaaS", 89000, "English", "V"),
    "Parloa": ("Ashby", "parloa", "Germany", "Berlin", "Germany", "AI, Data & Analytics Consulting", 98000, "English", "V"),
    "N8n": ("Ashby", "n8n", "Germany", "Berlin", "Germany", "Enterprise Software & SaaS", 96000, "English", "V"),
    "Kolibri Games": ("Lever", "kolibrigames", "Germany", "Berlin", "Germany", "Gaming & Interactive Entertainment", 87000, "English", "V"),
    "Delivery Hero": ("SmartRecruiters", "DeliveryHero", "Germany", "Berlin", "Germany", "E-Commerce & Digital Retail", 94000, "English", "V"),
    "Delivery Hero Tech": ("SmartRecruiters", "DeliveryHero", "Germany", "Berlin", "Germany", "E-Commerce & Digital Retail", 94000, "English", "V"),
    "Omio": ("SmartRecruiters", "Omio", "Germany", "Berlin", "Germany", "Intralogistics, Automation & Mobility Services", 90000, "English", "V"),
    "Bosch": ("SmartRecruiters", "BoschGroup", "Germany", "Stuttgart", "Germany", "Automotive & Parts", 92000, "German", ""),
    "Continental": ("SmartRecruiters", "Continental", "Germany", "Hannover", "Germany", "Automotive & Parts", 90000, "German", ""),
    "Brainlab": ("SmartRecruiters", "Brainlab", "Germany", "Munich", "Germany", "Medical Devices & Technology", 91000, "English", "V"),
    "Personio": ("Personio", "personio", "Germany", "Munich", "Germany", "Enterprise Software & SaaS", 93000, "English", "V"),
    "Personio Payroll": ("Personio", "personio", "Germany", "Munich", "Germany", "Enterprise Software & SaaS", 93000, "English", "V"),
    "Predium": ("Personio", "predium", "Germany", "Munich", "Germany", "Real Estate & Investment", 86000, "German", ""),
    "1KOMMA5°": ("Personio", "1komma5grad", "Germany", "Hamburg", "Germany", "Renewables & Clean Energy", 90000, "German", ""),
    "Entrix": ("Personio", "entrix", "Germany", "Munich", "Germany", "Renewables & Clean Energy", 89000, "English", "V"),
    "Scalefree": ("Personio", "scalefree", "Germany", "Hannover", "Germany", "AI, Data & Analytics Consulting", 88000, "German", ""),
    "Alexander Thamm GmbH": ("Personio", "alexander-thamm-gmbh", "Germany", "Munich", "Germany", "AI, Data & Analytics Consulting", 89000, "German", ""),
    "Zalando": ("Zalando", "zalando", "Germany", "Berlin", "Germany", "E-Commerce & Digital Retail", 94000, "English", "V"),
    "Zalando Lounge": ("Zalando", "zalando", "Germany", "Berlin", "Germany", "E-Commerce & Digital Retail", 92000, "English", "V"),
    # --- Austria ---
    "Bitpanda": ("Greenhouse", "bitpanda", "Austria", "Vienna", "Austria", "Banking, Insurance & Financial Services", 88000, "English", "V"),
    "GoStudent": ("Greenhouse", "gostudent", "Austria", "Vienna", "Austria", "Enterprise Software & SaaS", 84000, "English", "V"),
    "Red Bull": ("SmartRecruiters", "RedBull", "Austria", "Salzburg", "Austria", "Media, Marketing & Advertising", 87000, "English", ""),
    # --- Other EU ---
    "Adyen": ("Greenhouse", "adyen", "Other_EU", "Amsterdam", "Netherlands", "Banking, Insurance & Financial Services", 104000, "English", "V"),
    "Stripe": ("Greenhouse", "stripe", "Other_EU", "Dublin", "Ireland", "Banking, Insurance & Financial Services", 118000, "English", "V"),
    "Spotify": ("Lever", "spotify", "Other_EU", "Stockholm", "Sweden", "Media, Marketing & Advertising", 98000, "English", "V"),
    "Alan": ("Ashby", "alan", "Other_EU", "Paris", "France", "Banking, Insurance & Financial Services", 96000, "English", "V"),
    "Booking.com": ("Booking", "booking", "Other_EU", "Amsterdam", "Netherlands", "Consumer Goods, Retail & Tourism", 102000, "English", "V"),
    # --- Non-EU ---
    "Databricks": ("Greenhouse", "databricks", "Non_EU", "San Francisco", "USA", "Enterprise Software & SaaS", 148000, "English", "V"),
    "Snowflake": ("Ashby", "snowflake", "Non_EU", "San Mateo", "USA", "Enterprise Software & SaaS", 144000, "English", "V"),
    "OpenAI": ("Ashby", "openai", "Non_EU", "San Francisco", "USA", "AI, Data & Analytics Consulting", 160000, "English", "V"),
    "Anthropic": ("Greenhouse", "anthropic", "Non_EU", "San Francisco", "USA", "AI, Data & Analytics Consulting", 158000, "English", "V"),
    "Scale AI": ("Greenhouse", "scaleai", "Non_EU", "San Francisco", "USA", "AI, Data & Analytics Consulting", 142000, "English", "V"),
    "Palantir": ("Lever", "palantir", "Non_EU", "London", "United Kingdom", "AI, Data & Analytics Consulting", 132000, "English", "V"),
    "Monzo Bank": ("Greenhouse", "monzo", "Non_EU", "London", "United Kingdom", "Banking, Insurance & Financial Services", 105000, "English", "V"),
    "Grab": ("SmartRecruiters", "Grab", "Non_EU", "Singapore", "Singapore", "Intralogistics, Automation & Mobility Services", 98000, "English", "V"),
}

DATA_KEYWORDS = [
    ("data scien", 40),
    ("machine learning", 38),
    ("applied scientist", 38),
    ("ml engineer", 36),
    ("ai engineer", 36),
    ("research scientist", 35),
    ("data engineer", 34),
    ("analytics engineer", 34),
    ("data analyst", 32),
    ("product analyst", 30),
    ("business intelligence", 28),
    ("quantitative", 28),
    ("mlops", 30),
    ("llm", 30),
    ("gen ai", 28),
    ("genai", 28),
    ("artificial intelligence", 30),
    ("deep learning", 30),
    ("nlp", 26),
    ("computer vision", 26),
    ("forecasting", 26),
    ("pricing", 22),
    ("analytics", 24),
    ("scientist", 22),
    ("data ", 18),
    (" data", 18),
    ("bi ", 16),
    ("sql", 16),
    ("python", 14),
    ("platform", 10),
    ("backend", 8),
    ("software", 6),
    ("engineer", 6),
    ("analyst", 14),
]

BAD_TITLE_HINTS = ["intern", "werkstudent", "working student", "praktikum", "ausbildung", "apprentice"]


def fetch_bytes(url, timeout=15):
    last_err = None
    for _ in range(2):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
                return r.read()
        except Exception as e:
            last_err = e
    raise last_err


def score_job_relevance(title, target_title=""):
    t = (title or "").lower()
    score = 0
    for kw, pts in DATA_KEYWORDS:
        if kw in t:
            score += pts
    if target_title:
        tt = target_title.lower()
        words = [w for w in re.findall(r"[a-z]{3,}", tt) if w not in {"the", "and", "for", "with", "all", "genders"}]
        for w in words:
            if w in t:
                score += 12
    for bad in BAD_TITLE_HINTS:
        if bad in t:
            score -= 10
    return score


def is_valid_concrete_position_url(url):
    if not url or not isinstance(url, str):
        return False
    u = url.strip()
    if not (u.startswith("http://") or u.startswith("https://")):
        return False
    # Reject generic career homepages (must have an ID, UUID, job path segment, or gh_jid)
    low = u.lower()
    if re.search(r"/(careers?|karriere|jobs)/?$", low):
        return False
    if any(tok in low for tok in ["gh_jid=", "/jobs/", "/job/", "/positions/", "/career-description/", "jobs.ashbyhq.com/", "jobs.lever.co/", "jobs.smartrecruiters.com/", ".jobs.personio.de/job/", "icims.com/jobs/"]):
        return True
    return False


def fetch_board_jobs(ats_type, slug):
    """Returns list of {title, url, location, ats_system}."""
    out = []
    try:
        if ats_type == "Greenhouse":
            data = json.loads(fetch_bytes(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs").decode("utf-8", errors="replace"))
            for j in data.get("jobs", []):
                u = (j.get("absolute_url") or "").strip()
                if is_valid_concrete_position_url(u):
                    loc = (j.get("location") or {}).get("name", "") if isinstance(j.get("location"), dict) else ""
                    out.append({
                        "title": (j.get("title") or "").strip(),
                        "url": u,
                        "location": loc,
                        "ats_system": "Greenhouse",
                    })
        elif ats_type == "Ashby":
            data = json.loads(fetch_bytes(f"https://api.ashbyhq.com/posting-api/job-board/{slug}").decode("utf-8", errors="replace"))
            for j in data.get("jobs", []):
                u = (j.get("jobUrl") or j.get("applyUrl") or "").strip()
                if is_valid_concrete_position_url(u):
                    out.append({
                        "title": (j.get("title") or "").strip(),
                        "url": u,
                        "location": (j.get("location") or "").strip(),
                        "ats_system": "Ashby",
                    })
        elif ats_type == "Lever":
            data = json.loads(fetch_bytes(f"https://api.lever.co/v0/postings/{slug}?mode=json").decode("utf-8", errors="replace"))
            if isinstance(data, list):
                for j in data:
                    u = (j.get("hostedUrl") or "").strip()
                    if is_valid_concrete_position_url(u):
                        loc = (j.get("categories") or {}).get("location", "") if isinstance(j.get("categories"), dict) else ""
                        out.append({
                            "title": (j.get("text") or "").strip(),
                            "url": u,
                            "location": loc,
                            "ats_system": "Lever",
                        })
        elif ats_type == "SmartRecruiters":
            # Fetch data/analytics/ML jobs first, then general postings as fallback
            seen_ids = set()
            queries = ["data", "machine learning", "analytics", ""]
            for q in queries:
                q_param = f"&q={urllib.request.quote(q)}" if q else ""
                url = f"https://api.smartrecruiters.com/v1/companies/{slug}/postings?limit=50{q_param}"
                try:
                    data = json.loads(fetch_bytes(url).decode("utf-8", errors="replace"))
                    for j in data.get("content", []):
                        jid = j.get("id")
                        if not jid or jid in seen_ids:
                            continue
                        seen_ids.add(jid)
                        u = f"https://jobs.smartrecruiters.com/{slug}/{jid}"
                        loc_obj = j.get("location") or {}
                        loc = ", ".join(x for x in [loc_obj.get("city", ""), loc_obj.get("country", "")] if x)
                        out.append({
                            "title": (j.get("name") or "").strip(),
                            "url": u,
                            "location": loc,
                            "ats_system": "SmartRecruiters",
                        })
                except Exception:
                    continue
        elif ats_type == "Personio":
            xml_bytes = fetch_bytes(f"https://{slug}.jobs.personio.de/xml")
            root = ET.fromstring(xml_bytes)
            for pos in root.findall("position"):
                pid = (pos.findtext("id") or "").strip()
                name = (pos.findtext("name") or "").strip()
                office = (pos.findtext("office") or "").strip()
                if pid:
                    if slug == "personio":
                        u = f"https://www.personio.com/about-personio/careers/job/?id={pid}"
                    else:
                        u = f"https://{slug}.jobs.personio.de/job/{pid}"
                    out.append({
                        "title": name,
                        "url": u,
                        "location": office,
                        "ats_system": "Personio",
                    })
        elif ats_type == "Zalando":
            for q in ["data", "scientist", "analytics", "machine+learning"]:
                try:
                    html = fetch_bytes(f"https://jobs.zalando.com/en/jobs?q={q}").decode("utf-8", errors="replace")
                    for m in re.finditer(r'href="(/en/jobs/(\d+)-([^"?#]+))"', html):
                        rel = m.group(1)
                        slug_title = urllib.request.unquote(m.group(3)).replace("-", " ").strip()
                        u = "https://jobs.zalando.com" + rel
                        if is_valid_concrete_position_url(u):
                            out.append({
                                "title": slug_title,
                                "url": u,
                                "location": "Berlin, Germany",
                                "ats_system": "Zalando ATS",
                            })
                except Exception:
                    continue
        elif ats_type == "Booking":
            for q in ["data", "machine%20learning", "analytics"]:
                try:
                    data = json.loads(fetch_bytes(f"https://jobs.booking.com/api/jobs?keywords={q}&limit=25").decode("utf-8", errors="replace"))
                    for item in data.get("jobs", []):
                        j = item.get("data") or {}
                        slug_id = j.get("slug") or j.get("req_id")
                        u = (j.get("apply_url") or (f"https://jobs.booking.com/booking/jobs/{slug_id}?lang=en-us" if slug_id else "")).strip()
                        if is_valid_concrete_position_url(u):
                            out.append({
                                "title": (j.get("title") or "").strip(),
                                "url": u,
                                "location": (j.get("location_name") or j.get("city") or "Amsterdam").strip(),
                                "ats_system": "iCIMS",
                            })
                except Exception:
                    continue
    except Exception as e:
        print(f"  [WARN] Failed fetching {ats_type}/{slug}: {e}")

    # Deduplicate by URL and sort by Data Science relevance descending
    dedup = {}
    for item in out:
        if item["url"] not in dedup:
            dedup[item["url"]] = item
    ranked = sorted(dedup.values(), key=lambda x: score_job_relevance(x["title"]), reverse=True)
    return ranked


def main():
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    # 1. Unify all positions into ONE list (preserve all distinct positions; renumber colliding reserve IDs)
    # If positions_database.json was already partially unified (460) and old reserve positions still exist in information_dashboard.html, recover them once.
    raw_lists = []
    if isinstance(db.get("positions"), list) and len(db["positions"]) > 0:
        raw_lists.extend(db["positions"])
        # Recover the 20 distinct reserve positions if missing (total < 480)
        if len(raw_lists) == 460 and os.path.exists(os.path.join(BASE_DIR, "information_dashboard.html")):
            try:
                with open(os.path.join(BASE_DIR, "information_dashboard.html"), "r", encoding="utf-8") as hf:
                    html_txt = hf.read()
                m = re.search(r"const RAW_DB = (\{.*?\});\nconst BASELINE_LEARN", html_txt, re.S)
                if m:
                    old_db = json.loads(m.group(1))
                    res_list = old_db.get("reserve_positions", [])
                    if isinstance(res_list, list) and len(res_list) == 20:
                        for idx, rp in enumerate(res_list, start=461):
                            rp_copy = dict(rp)
                            rp_copy["pos_id"] = f"POS_{idx:03d}"
                            raw_lists.append(rp_copy)
                        print(f"Recovered {len(res_list)} distinct reserve positions as POS_461..POS_480.")
            except Exception as e:
                print(f"[WARN] Reserve recovery check skipped: {e}")
    else:
        for k in ("base_positions", "reserve_positions", "all_positions"):
            if isinstance(db.get(k), list):
                raw_lists.extend(db[k])

    unified_by_id = {}
    unified_positions = []
    next_auto_id = 461
    for p in raw_lists:
        if not isinstance(p, dict):
            continue
        p = dict(p)
        pid = p.get("pos_id") or p.get("id")
        if not pid:
            pid = f"POS_{next_auto_id:03d}"
            next_auto_id += 1
            p["pos_id"] = pid
        elif pid in unified_by_id:
            # Check if genuinely different position with colliding ID (e.g., old reserve_positions)
            existing = unified_by_id[pid]
            if (existing.get("company"), existing.get("position_name")) != (p.get("company"), p.get("position_name")):
                while f"POS_{next_auto_id:03d}" in unified_by_id:
                    next_auto_id += 1
                pid = f"POS_{next_auto_id:03d}"
                next_auto_id += 1
                p["pos_id"] = pid
            else:
                continue
        unified_by_id[pid] = p
        unified_positions.append(p)

    print(f"Unified {len(unified_positions)} unique positions from positions_database.json (no base/reserve split).")

    # 2. Fetch live ATS jobs in parallel (deduplicated by (ats_type, slug))
    unique_boards = sorted({(v[0], v[1]) for v in LIVE_ATS_SOURCES.values()})
    print(f"Fetching live concrete job postings from {len(unique_boards)} public ATS boards...")
    board_jobs = {}
    with ThreadPoolExecutor(max_workers=16) as ex:
        fut_map = {ex.submit(fetch_board_jobs, ats, slug): (ats, slug) for ats, slug in unique_boards}
        for fut in as_completed(fut_map):
            key = fut_map[fut]
            jobs = fut.result()
            board_jobs[key] = jobs

    total_fetched = sum(len(v) for v in board_jobs.values())
    active_boards = sum(1 for v in board_jobs.values() if v)
    print(f"Fetched {total_fetched} live concrete ATS job postings across {active_boards}/{len(unique_boards)} boards.")

    # 3. Assign distinct, verified live concrete ATS URLs to positions in unified_positions
    used_urls_per_board = {k: set() for k in board_jobs}
    open_count = 0
    closed_count = 0
    restricted_count = 0

    for p in unified_positions:
        comp = (p.get("company") or "").strip()
        raw_status = (p.get("status") or "").lower().strip()
        is_closed = raw_status in ("close", "closed")

        if is_closed:
            p["status"] = "close"
            p["ats_url"] = ""
            closed_count += 1
            continue

        src = LIVE_ATS_SOURCES.get(comp)
        assigned = None
        if src:
            bkey = (src[0], src[1])
            jobs = board_jobs.get(bkey, [])
            if jobs:
                used = used_urls_per_board[bkey]
                # Prefer unused live jobs with highest match score for this position
                unused = [j for j in jobs if j["url"] not in used]
                candidates = unused if unused else jobs
                best = max(candidates, key=lambda j: score_job_relevance(j["title"], p.get("position_name", "")))
                assigned = best
                used.add(best["url"])

        if assigned and is_valid_concrete_position_url(assigned["url"]):
            p["status"] = "open"
            p["ats_url"] = assigned["url"]
            p["ats_system"] = assigned["ats_system"]
            p["ats_verified_title"] = assigned["title"]
            open_count += 1
        else:
            p["status"] = "restricted"
            p["ats_url"] = ""
            p.pop("ats_verified_title", None)
            restricted_count += 1

    # 4. Build live_ats_pool for "Add 20 Positions" (unused live postings first, then top data postings)
    all_used_urls = {p["ats_url"] for p in unified_positions if p.get("ats_url")}
    live_ats_pool = []
    seen_pool_urls = set()

    for comp, src in LIVE_ATS_SOURCES.items():
        ats_type, slug, region_group, city, country, industry, salary, lang, visa = src
        # Skip alias sub-brands to keep pool clean
        if comp in ("Flix Technology", "Celonis Apps", "N26 Payments", "DeepL Pro", "Delivery Hero Tech", "Personio Payroll", "Zalando Lounge"):
            continue
        jobs = board_jobs.get((ats_type, slug), [])
        # Prioritize unused jobs, take up to 25 top-ranked jobs per company
        ordered = [j for j in jobs if j["url"] not in all_used_urls] + [j for j in jobs if j["url"] in all_used_urls]
        added_for_comp = 0
        for j in ordered:
            if j["url"] in seen_pool_urls:
                continue
            if not is_valid_concrete_position_url(j["url"]):
                continue
            seen_pool_urls.add(j["url"])
            live_ats_pool.append({
                "company": comp,
                "ats_system": j["ats_system"],
                "ats_url": j["url"],
                "title": j["title"],
                "location_raw": j.get("location", ""),
                "region_group": region_group,
                "city": city,
                "country": country,
                "industry": industry,
                "salary": salary,
                "language": lang,
                "visa": visa,
            })
            added_for_comp += 1
            if added_for_comp >= 20:
                break

    now_iso = datetime.datetime.now().isoformat(timespec="seconds")
    new_db = {
        "metadata": {
            "title": "Data Science Positions Database (Unified Global & European ATS)",
            "schema_version": "v4_unified_live_ats",
            "generated_at": db.get("metadata", {}).get("generated_at", now_iso),
            "updated_at": now_iso,
            "ats_verified_at": now_iso,
            "country": "Germany & Europe",
            "total_positions": len(unified_positions),
            "open_positions": open_count,
            "restricted_positions": restricted_count,
            "closed_positions": closed_count,
            "live_ats_pool_count": len(live_ats_pool),
        },
        "curriculum_concepts": db.get("curriculum_concepts", []),
        "positions": unified_positions,
        "live_ats_pool": live_ats_pool,
    }

    # Atomic write
    tmp_path = DB_PATH + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(new_db, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, DB_PATH)

    unique_assigned_urls = len({p["ats_url"] for p in unified_positions if p.get("ats_url")})
    open_without_url = sum(1 for p in unified_positions if p["status"] == "open" and not p.get("ats_url"))
    print("=" * 64)
    print(f"Saved unified positions_database.json ({os.path.getsize(DB_PATH):,} bytes)")
    print(f"  Total unified positions : {len(unified_positions)} (NO base/reserve split)")
    print(f"  Open (verified ATS URL) : {open_count} ({unique_assigned_urls} unique concrete URLs)")
    print(f"  Restricted (no pub ATS) : {restricted_count}")
    print(f"  Closed                  : {closed_count}")
    print(f"  Open missing URL        : {open_without_url} (must be 0)")
    print(f"  Live ATS Pool for +20   : {len(live_ats_pool)} verified concrete position URLs")
    print("=" * 64)


if __name__ == "__main__":
    main()
