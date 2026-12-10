# sync_server.py
# Real-time synchronization server for Data Science Roadmap & Learning System
# Allows instant background saving to SQLite database, SQL dump, and Excel when clicking "Save"

import os
import sys
import json
import datetime
import threading
import subprocess
import base64
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler
try:
    import sync_system
except Exception as _sync_imp_err:
    sync_system = None
    print(f"[INFO] sync_system optional import deferred ({_sync_imp_err}); JSON/HTML/GitHub sync active.")

sys.stdout.reconfigure(encoding='utf-8')

PORT = 8765
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
POSITIONS_DB_FILE = os.path.join(BASE_DIR, "positions_database.json")
WORK_DATA_FILE = os.path.join(BASE_DIR, "my_work_data.json")
LEARNING_DB_FILE = os.path.join(BASE_DIR, "learning_database.json")
CENTRAL_DATA_FILE = os.path.join(BASE_DIR, "central_system_data.json")
FUNC_NOTES_FILE = os.path.join(BASE_DIR, "func_notes.json")
GITHUB_CONFIG_FILE = os.path.join(BASE_DIR, "github_sync_config.json")

_POSITIONS_LOCK = threading.Lock()
_WORKING_LOCK = threading.Lock()
_REBUILD_LOCK = threading.Lock()
_REBUILD_PENDING = False
_WORKING_SYNC_LOCK = threading.Lock()
_WORKING_SYNC_RUNNING = False
_WORKING_SYNC_DIRTY = False
_WORKING_SYNC_STATUS = {
    "disk_status": "idle",
    "rebuild_status": "idle",
    "github_status": "idle",
    "github_configured": False,
    "last_saved_at": None,
    "last_rebuilt_at": None,
    "last_github_push_at": None,
    "last_commit_sha": None,
    "last_error": None,
}


def _atomic_write_json(path, obj):
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, path)


def _load_github_config():
    cfg = {
        "enabled": True,
        "owner": "hungyanglu",
        "repo": "Data-Science-Roadmap",
        "branch": "main",
        "token": os.environ.get("GITHUB_TOKEN", "").strip(),
        "files_to_push": ["learning_dashboard.html", "my_work_data.json", "learning_database.json"],
        "commit_message_prefix": "Auto-sync Working System (My Work & Learning Roadmap)",
    }
    if os.path.exists(GITHUB_CONFIG_FILE):
        try:
            with open(GITHUB_CONFIG_FILE, "r", encoding="utf-8") as f:
                disk_cfg = json.load(f)
            if isinstance(disk_cfg, dict):
                for k, v in disk_cfg.items():
                    if k == "token":
                        tok = str(v or "").strip()
                        if tok:
                            cfg["token"] = tok
                    elif v is not None:
                        cfg[k] = v
        except Exception as exc:
            print(f"[GITHUB CONFIG WARN] Failed to parse github_sync_config.json: {exc}")
    return cfg


def _gh_api_request(url, token, method="GET", body=None, timeout=45):
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "DataScience-Roadmap-SyncServer",
    }
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else {}


def _push_files_to_github(cfg, source_label="Working System"):
    token = (cfg.get("token") or "").strip()
    if not cfg.get("enabled", True):
        return {"pushed": False, "status": "disabled", "message": "GitHub sync disabled in config"}
    if not token:
        return {"pushed": False, "status": "token_missing", "message": "Add your GitHub token in github_sync_config.json"}

    owner = cfg["owner"]
    repo = cfg["repo"]
    branch = cfg.get("branch") or "main"
    api_base = f"https://api.github.com/repos/{owner}/{repo}"

    # 1. Resolve branch head commit SHA (auto-detect default_branch if configured branch not found)
    try:
        ref_data = _gh_api_request(f"{api_base}/git/ref/heads/{branch}", token)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            repo_meta = _gh_api_request(api_base, token)
            branch = repo_meta.get("default_branch", "main")
            ref_data = _gh_api_request(f"{api_base}/git/ref/heads/{branch}", token)
        else:
            raise

    head_sha = ref_data["object"]["sha"]
    commit_data = _gh_api_request(f"{api_base}/git/commits/{head_sha}", token)
    base_tree_sha = commit_data["tree"]["sha"]

    # 2. Upload each changed file as a base64 Git blob
    tree_entries = []
    pushed_names = []
    for rel_path in cfg.get("files_to_push", []):
        norm_rel = str(rel_path).replace("\\", "/").lstrip("/")
        if norm_rel in ("github_sync_config.json", "reference_docs_data.json", "dashboard_actions.log"):
            continue
        abs_path = os.path.join(BASE_DIR, norm_rel)
        if not os.path.exists(abs_path):
            continue
        with open(abs_path, "rb") as f:
            b64_content = base64.b64encode(f.read()).decode("ascii")
        blob = _gh_api_request(
            f"{api_base}/git/blobs",
            token,
            method="POST",
            body={"content": b64_content, "encoding": "base64"},
            timeout=90,
        )
        tree_entries.append({
            "path": norm_rel,
            "mode": "100644",
            "type": "blob",
            "sha": blob["sha"],
        })
        pushed_names.append(norm_rel)

    if not tree_entries:
        return {"pushed": False, "status": "no_files", "message": "No target files found to push"}

    # 3. Create new tree, commit, and fast-forward branch ref in ONE atomic GitHub commit
    new_tree = _gh_api_request(
        f"{api_base}/git/trees",
        token,
        method="POST",
        body={"base_tree": base_tree_sha, "tree": tree_entries},
    )
    ts_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    commit_msg = f"{cfg.get('commit_message_prefix', 'Auto-sync Working System')} ({ts_str})"
    new_commit = _gh_api_request(
        f"{api_base}/git/commits",
        token,
        method="POST",
        body={"message": commit_msg, "tree": new_tree["sha"], "parents": [head_sha]},
    )
    _gh_api_request(
        f"{api_base}/git/refs/heads/{branch}",
        token,
        method="PATCH",
        body={"sha": new_commit["sha"], "force": False},
    )
    return {
        "pushed": True,
        "status": "synced",
        "branch": branch,
        "commit_sha": new_commit["sha"][:8],
        "files": pushed_names,
    }


def _trigger_working_rebuild_and_github_sync(source_label="Working System"):
    global _WORKING_SYNC_RUNNING, _WORKING_SYNC_DIRTY
    with _WORKING_SYNC_LOCK:
        _WORKING_SYNC_DIRTY = True
        if _WORKING_SYNC_RUNNING:
            return
        _WORKING_SYNC_RUNNING = True

    def _worker():
        global _WORKING_SYNC_RUNNING, _WORKING_SYNC_DIRTY
        while True:
            with _WORKING_SYNC_LOCK:
                if not _WORKING_SYNC_DIRTY:
                    _WORKING_SYNC_RUNNING = False
                    return
                _WORKING_SYNC_DIRTY = False
                _WORKING_SYNC_STATUS["rebuild_status"] = "rebuilding"
                _WORKING_SYNC_STATUS["last_error"] = None

            # 1. Rebuild learning_dashboard.html & gen_learning_dashboard.py from latest JSON files
            try:
                build_script = os.path.join(BASE_DIR, "build_working_system.py")
                if os.path.exists(build_script):
                    proc = subprocess.run(
                        [sys.executable, build_script],
                        cwd=BASE_DIR,
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    if proc.returncode != 0:
                        raise RuntimeError(f"build_working_system.py exited {proc.returncode}: {proc.stderr.strip()[:300]}")
                now_iso = datetime.datetime.now().isoformat(timespec="seconds")
                with _WORKING_SYNC_LOCK:
                    _WORKING_SYNC_STATUS["rebuild_status"] = "done"
                    _WORKING_SYNC_STATUS["last_rebuilt_at"] = now_iso
                print(f"[WORKING REBUILD] Rebuilt learning_dashboard.html at {now_iso}")
            except Exception as exc:
                with _WORKING_SYNC_LOCK:
                    _WORKING_SYNC_STATUS["rebuild_status"] = "error"
                    _WORKING_SYNC_STATUS["last_error"] = str(exc)
                print(f"[WORKING REBUILD ERROR] {exc}")
                continue

            # 2. Push updated files to GitHub automatically if configured
            cfg = _load_github_config()
            has_token = bool((cfg.get("token") or "").strip()) and bool(cfg.get("enabled", True))
            with _WORKING_SYNC_LOCK:
                _WORKING_SYNC_STATUS["github_configured"] = has_token
                _WORKING_SYNC_STATUS["github_status"] = "pushing" if has_token else "token_missing"

            if has_token:
                try:
                    gh_res = _push_files_to_github(cfg, source_label)
                    now_gh = datetime.datetime.now().isoformat(timespec="seconds")
                    with _WORKING_SYNC_LOCK:
                        _WORKING_SYNC_STATUS["github_status"] = gh_res.get("status", "synced")
                        if gh_res.get("pushed"):
                            _WORKING_SYNC_STATUS["last_github_push_at"] = now_gh
                            _WORKING_SYNC_STATUS["last_commit_sha"] = gh_res.get("commit_sha")
                    print(f"[GITHUB SYNC] Pushed {gh_res.get('files')} to {cfg['owner']}/{cfg['repo']}@{gh_res.get('branch')} (commit {gh_res.get('commit_sha')})")
                except Exception as exc:
                    with _WORKING_SYNC_LOCK:
                        _WORKING_SYNC_STATUS["github_status"] = "error"
                        _WORKING_SYNC_STATUS["last_error"] = f"GitHub push failed: {exc}"
                    print(f"[GITHUB SYNC ERROR] {exc}")

    threading.Thread(target=_worker, daemon=True).start()


def _save_working_data_to_disk(payload):
    if not isinstance(payload, dict):
        raise ValueError("Invalid JSON payload")

    saved_files = []
    counts = {}

    with _WORKING_LOCK:
        # 1. Save Central System data if present
        if payload.get("centralData"):
            _atomic_write_json(CENTRAL_DATA_FILE, payload["centralData"])
            saved_files.append("central_system_data.json")

        if payload.get("funcNotes"):
            _atomic_write_json(FUNC_NOTES_FILE, payload["funcNotes"])
            saved_files.append("func_notes.json")

        # 2. Save My Work data (my_work_data.json)
        work_data = payload.get("workData")
        if isinstance(work_data, dict) and isinstance(work_data.get("sections"), list) and isinstance(work_data.get("levels"), list):
            clean_work = {
                "levels": work_data["levels"],
                "sections": work_data["sections"],
                "counter": work_data.get("counter", 600),
            }
            _atomic_write_json(WORK_DATA_FILE, clean_work)
            saved_files.append("my_work_data.json")
            counts["work_blocks"] = sum(
                len(cell)
                for sec in clean_work["sections"]
                for row in sec.get("rows", [])
                for cell in row.get("cells", [])
            )

        # 3. Save Learning Roadmap data (learning_database.json: concepts, categories, levels, subheaders, default_statuses)
        learn_db_in = payload.get("learningDatabase")
        statuses_in = payload.get("statuses")
        if (isinstance(learn_db_in, dict) or isinstance(statuses_in, dict)) and os.path.exists(LEARNING_DB_FILE):
            with open(LEARNING_DB_FILE, "r", encoding="utf-8") as f:
                ldb = json.load(f)
            if isinstance(learn_db_in, dict):
                if isinstance(learn_db_in.get("categories"), list) and len(learn_db_in["categories"]) > 0:
                    ldb["categories"] = learn_db_in["categories"]
                if isinstance(learn_db_in.get("levels"), list) and len(learn_db_in["levels"]) > 0:
                    ldb["levels"] = learn_db_in["levels"]
                if isinstance(learn_db_in.get("subheaders"), dict):
                    ldb["subheaders"] = learn_db_in["subheaders"]
                if isinstance(learn_db_in.get("concepts"), list) and len(learn_db_in["concepts"]) > 0:
                    ldb["concepts"] = learn_db_in["concepts"]
                if isinstance(learn_db_in.get("default_statuses"), dict):
                    ldb["default_statuses"] = learn_db_in["default_statuses"]
            if isinstance(statuses_in, dict):
                ldb["default_statuses"] = statuses_in
            _atomic_write_json(LEARNING_DB_FILE, ldb)
            saved_files.append("learning_database.json")
            counts["concepts"] = len(ldb.get("concepts", []))
            counts["statuses"] = len(ldb.get("default_statuses", {}))

    # 4. Optional SQLite & Excel sync (never blocks JSON / HTML / GitHub sync)
    sqlite_excel_synced = False
    if sync_system is not None:
        try:
            sync_system.update_from_payload(payload)
            sqlite_excel_synced = True
        except Exception as exc:
            print(f"[OPTIONAL SQLITE/EXCEL WARN] {exc}")

    now_iso = datetime.datetime.now().isoformat(timespec="seconds")
    cfg = _load_github_config()
    gh_configured = bool((cfg.get("token") or "").strip()) and bool(cfg.get("enabled", True))
    with _WORKING_SYNC_LOCK:
        _WORKING_SYNC_STATUS["disk_status"] = "saved"
        _WORKING_SYNC_STATUS["last_saved_at"] = now_iso
        _WORKING_SYNC_STATUS["github_configured"] = gh_configured
        if not gh_configured:
            _WORKING_SYNC_STATUS["github_status"] = "token_missing"

    # 5. Trigger background HTML rebuild + GitHub push if My Work or Learning Roadmap changed
    if "my_work_data.json" in saved_files or "learning_database.json" in saved_files:
        _trigger_working_rebuild_and_github_sync(payload.get("source", "Working System"))

    return {
        "success": True,
        "saved_files": saved_files,
        "counts": counts,
        "sqlite_excel_synced": sqlite_excel_synced,
        "rebuild_queued": ("my_work_data.json" in saved_files or "learning_database.json" in saved_files),
        "github_configured": gh_configured,
        "github_repo": f"{cfg.get('owner')}/{cfg.get('repo')}",
        "saved_at": now_iso,
    }


def _load_positions_db():
    if not os.path.exists(POSITIONS_DB_FILE):
        return {"metadata": {"schema_version": "v4_unified_live_ats", "total_positions": 0}, "curriculum_concepts": [], "positions": [], "live_ats_pool": []}
    with open(POSITIONS_DB_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "positions" not in data or not isinstance(data["positions"], list):
        merged = []
        seen = set()
        for k in ("all_positions", "base_positions", "reserve_positions"):
            for p in data.get(k, []) or []:
                pid = p.get("pos_id")
                if pid and pid not in seen:
                    seen.add(pid)
                    merged.append(p)
        data["positions"] = merged
    return data


def _trigger_async_dashboard_rebuild():
    global _REBUILD_PENDING
    with _REBUILD_LOCK:
        if _REBUILD_PENDING:
            return
        _REBUILD_PENDING = True

    def _worker():
        global _REBUILD_PENDING
        try:
            for script in ("build_information_dashboard.py", "build_working_system.py", "build_assessment_dashboard.py"):
                script_path = os.path.join(BASE_DIR, script)
                if os.path.exists(script_path):
                    subprocess.run([sys.executable, script_path], cwd=BASE_DIR, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("[POSITIONS SYNC] Rebuilt all 3 HTML dashboards from updated positions_database.json")
        except Exception as exc:
            print(f"[POSITIONS SYNC WARN] Background rebuild error: {exc}")
        finally:
            with _REBUILD_LOCK:
                _REBUILD_PENDING = False

    threading.Thread(target=_worker, daemon=True).start()


def _save_positions_to_disk(payload):
    with _POSITIONS_LOCK:
        db = _load_positions_db()
        incoming = payload.get("positions")
        if not isinstance(incoming, list) or len(incoming) == 0:
            raise ValueError("Payload must include a non-empty 'positions' list")

        dedup = []
        seen = set()
        for raw_p in incoming:
            if not isinstance(raw_p, dict):
                continue
            pid = str(raw_p.get("pos_id") or "").strip()
            if not pid or pid in seen:
                continue
            seen.add(pid)
            p = dict(raw_p)
            st = str(p.get("status") or "").lower().strip()
            url = str(p.get("ats_url") or "").strip()
            if st in ("close", "closed"):
                p["status"] = "close"
                p["ats_url"] = ""
            elif st == "open" and url.startswith(("http://", "https://")):
                p["status"] = "open"
                p["ats_url"] = url
            else:
                p["status"] = "restricted"
                p["ats_url"] = ""
            dedup.append(p)

        now_iso = datetime.datetime.now().isoformat(timespec="seconds")
        open_cnt = sum(1 for p in dedup if p.get("status") == "open")
        restricted_cnt = sum(1 for p in dedup if p.get("status") == "restricted")
        closed_cnt = sum(1 for p in dedup if p.get("status") == "close")

        meta = dict(db.get("metadata") or {})
        meta.update({
            "title": "Data Science Positions Database (Unified Global & European ATS)",
            "schema_version": "v4_unified_live_ats",
            "updated_at": now_iso,
            "total_positions": len(dedup),
            "open_positions": open_cnt,
            "restricted_positions": restricted_cnt,
            "closed_positions": closed_cnt,
            "live_ats_pool_count": len(db.get("live_ats_pool") or []),
        })
        for obsolete in ("base_positions_count", "reserve_positions_count", "total_base_positions", "total_all_positions"):
            meta.pop(obsolete, None)

        new_db = {
            "metadata": meta,
            "curriculum_concepts": db.get("curriculum_concepts", []),
            "positions": dedup,
            "live_ats_pool": db.get("live_ats_pool", []),
        }

        tmp_path = POSITIONS_DB_FILE + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(new_db, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, POSITIONS_DB_FILE)

    if payload.get("rebuild_html", True):
        _trigger_async_dashboard_rebuild()

    return {
        "success": True,
        "total_positions": len(dedup),
        "open_positions": open_cnt,
        "restricted_positions": restricted_cnt,
        "closed_positions": closed_cnt,
        "updated_at": now_iso,
        "file": "positions_database.json",
    }

class SyncHandler(BaseHTTPRequestHandler):
    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self):
        from urllib.parse import urlparse, parse_qs, unquote
        parsed = urlparse(self.path)
        
        if parsed.path == "/api/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self._send_cors_headers()
            self.end_headers()
            try:
                pos_cnt = len(_load_positions_db().get("positions", []))
            except Exception:
                pos_cnt = 0
            cfg = _load_github_config()
            with _WORKING_SYNC_LOCK:
                sync_state = dict(_WORKING_SYNC_STATUS)
                sync_state["github_configured"] = bool((cfg.get("token") or "").strip()) and bool(cfg.get("enabled", True))
            resp = {
                "status": "online",
                "database": "roadmap_system.db",
                "excel": "roadmap_system.xlsx",
                "positions_file": "positions_database.json",
                "positions_count": pos_cnt,
                "port": PORT,
                "working_sync": sync_state,
            }
            self.wfile.write(json.dumps(resp).encode("utf-8"))
        elif parsed.path == "/api/working_sync_status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self._send_cors_headers()
            self.end_headers()
            cfg = _load_github_config()
            with _WORKING_SYNC_LOCK:
                sync_state = dict(_WORKING_SYNC_STATUS)
                sync_state["github_configured"] = bool((cfg.get("token") or "").strip()) and bool(cfg.get("enabled", True))
                sync_state["github_repo"] = f"{cfg.get('owner')}/{cfg.get('repo')}"
            self.wfile.write(json.dumps({"success": True, **sync_state}).encode("utf-8"))
        elif parsed.path == "/api/positions":
            try:
                with _POSITIONS_LOCK:
                    db = _load_positions_db()
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                resp = {
                    "success": True,
                    "metadata": db.get("metadata", {}),
                    "positions": db.get("positions", []),
                    "live_ats_pool": db.get("live_ats_pool", []),
                }
                self.wfile.write(json.dumps(resp, ensure_ascii=False).encode("utf-8"))
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "error": str(e)}).encode("utf-8"))
        elif parsed.path == "/api/fetch_url":
            qs = parse_qs(parsed.query)
            target_url = qs.get("url", [""])[0].strip()
            if not target_url:
                self.send_response(400)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "error": "Missing url parameter"}).encode("utf-8"))
                return
                
            try:
                import urllib.request
                import re
                from html import unescape
                
                # Normalize URL
                if not (target_url.startswith("http://") or target_url.startswith("https://")):
                    target_url = "https://" + target_url
                
                req = urllib.request.Request(
                    target_url,
                    headers={
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                        "Accept-Language": "en-US,en;q=0.9,zh-TW;q=0.8,zh;q=0.7"
                    }
                )
                with urllib.request.urlopen(req, timeout=12) as response:
                    raw_bytes = response.read()
                    # Try to detect encoding
                    charset = response.headers.get_content_charset() or "utf-8"
                    try:
                        html_text = raw_bytes.decode(charset, errors="replace")
                    except Exception:
                        html_text = raw_bytes.decode("utf-8", errors="replace")
                
                # Extract title
                title_match = re.search(r"<title[^>]*>(.*?)</title>", html_text, re.IGNORECASE | re.DOTALL)
                title = title_match.group(1).strip() if title_match else target_url
                title = re.sub(r"\s+", " ", unescape(title))
                
                # Strip non-content tags
                cleaned = re.sub(r"<(script|style|svg|noscript|header|footer|nav|aside)[^>]*>.*?</\1>", " ", html_text, flags=re.IGNORECASE | re.DOTALL)
                # Convert line-breaking tags to newlines
                cleaned = re.sub(r"<(p|br|hr|h[1-6]|li|tr|div|section|article)[^>]*>", "\n", cleaned, flags=re.IGNORECASE)
                # Strip all other HTML tags
                cleaned = re.sub(r"<[^>]+>", " ", cleaned)
                # Unescape entities
                cleaned = unescape(cleaned)
                # Normalize whitespace while preserving paragraphs
                lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
                clean_text = "\n".join(lines)
                
                # Limit size to 250KB to keep frontend responsive
                if len(clean_text) > 250000:
                    clean_text = clean_text[:250000] + "\n... [Content truncated for analysis]"
                
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                resp = {
                    "success": True,
                    "url": target_url,
                    "title": title,
                    "text": clean_text,
                    "length": len(clean_text)
                }
                self.wfile.write(json.dumps(resp).encode("utf-8"))
                print(f"[FETCH_URL] Successfully fetched and extracted {len(clean_text)} chars from: {target_url}")
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "error": str(e), "url": target_url}).encode("utf-8"))
                print(f"[FETCH_URL ERROR] {target_url}: {e}")
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/api/save":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")
            try:
                payload = json.loads(body)
                result = _save_working_data_to_disk(payload)
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps(result).encode("utf-8"))
                print(f"[SAVE] Persisted {result.get('saved_files')} | counts={result.get('counts')} | github_configured={result.get('github_configured')}")
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                err_resp = {"success": False, "error": str(e)}
                self.wfile.write(json.dumps(err_resp).encode("utf-8"))
                print(f"[SAVE ERROR] {e}")
        elif self.path == "/api/parse_file":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")
            try:
                payload = json.loads(body)
                filename = payload.get("filename", "")
                import base64, io
                file_bytes = base64.b64decode(payload.get("data", ""))
                ext = os.path.splitext(filename)[1].lower()
                clean_text = ""
                
                if ext == ".pdf":
                    try:
                        import fitz # PyMuPDF
                        doc = fitz.open(stream=file_bytes, filetype="pdf")
                        pages_text = [page.get_text() for page in doc]
                        clean_text = "\n\n".join(pages_text)
                    except Exception:
                        import pypdf
                        reader = pypdf.PdfReader(io.BytesIO(file_bytes))
                        pages_text = [page.extract_text() or "" for page in reader.pages]
                        clean_text = "\n\n".join(pages_text)
                elif ext in [".docx", ".doc"]:
                    import docx
                    doc = docx.Document(io.BytesIO(file_bytes))
                    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
                    for table in doc.tables:
                        for row in table.rows:
                            row_txt = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                            if row_txt:
                                paragraphs.append(row_txt)
                    clean_text = "\n".join(paragraphs)
                elif ext in [".pptx", ".ppt"]:
                    import pptx
                    prs = pptx.Presentation(io.BytesIO(file_bytes))
                    slide_texts = []
                    for slide in prs.slides:
                        for shape in slide.shapes:
                            if hasattr(shape, "text") and shape.text:
                                slide_texts.append(shape.text)
                    clean_text = "\n\n".join(slide_texts)
                else:
                    # plain text (.txt, .md, .csv, .json, .html, etc.)
                    clean_text = file_bytes.decode("utf-8", errors="replace")
                
                # Limit size to 500KB
                if len(clean_text) > 500000:
                    clean_text = clean_text[:500000] + "\n... [Content truncated for analysis]"
                
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                resp = {
                    "success": True,
                    "filename": filename,
                    "text": clean_text,
                    "length": len(clean_text)
                }
                self.wfile.write(json.dumps(resp).encode("utf-8"))
                print(f"[PARSE_FILE] Successfully extracted {len(clean_text)} chars from: {filename}")
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "error": str(e), "filename": filename}).encode("utf-8"))
                print(f"[PARSE_FILE ERROR] {filename}: {e}")
        elif self.path == "/api/positions/save":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode("utf-8")
            try:
                payload = json.loads(body)
                result = _save_positions_to_disk(payload)
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps(result).encode("utf-8"))
                print(f"[POSITIONS SAVE] Persisted {result['total_positions']} unified positions to positions_database.json (open={result['open_positions']})")
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "error": str(e)}).encode("utf-8"))
                print(f"[POSITIONS SAVE ERROR] {e}")
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        # Clean logging
        sys.stderr.write(f"[{self.log_date_time_string()}] {format % args}\n")

def run_server():
    server_address = ("127.0.0.1", PORT)
    httpd = HTTPServer(server_address, SyncHandler)
    print("=" * 60)
    print(f"Data Science Sync Server running on http://127.0.0.1:{PORT}")
    print("Direct background sync enabled: Clicking 'Save' in browser will")
    print("immediately write to roadmap_system.db, SQL dump, and roadmap_system.xlsx!")
    print("=" * 60)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping sync server...")
        httpd.server_close()

if __name__ == "__main__":
    run_server()
