# sync_server.py
# Real-time synchronization server for Data Science Roadmap & Learning System
# Allows instant background saving to SQLite database, SQL dump, and Excel when clicking "Save"

import os
import sys
import json
import datetime
import threading
import subprocess
from http.server import HTTPServer, BaseHTTPRequestHandler
try:
    import sync_system
except Exception as _sync_imp_err:
    sync_system = None
    print(f"[INFO] sync_system optional import deferred ({_sync_imp_err}); /api/positions sync active.")

sys.stdout.reconfigure(encoding='utf-8')

PORT = 8765
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
POSITIONS_DB_FILE = os.path.join(BASE_DIR, "positions_database.json")
_POSITIONS_LOCK = threading.Lock()
_REBUILD_LOCK = threading.Lock()
_REBUILD_PENDING = False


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
            resp = {
                "status": "online",
                "database": "roadmap_system.db",
                "excel": "roadmap_system.xlsx",
                "positions_file": "positions_database.json",
                "positions_count": pos_cnt,
                "port": PORT
            }
            self.wfile.write(json.dumps(resp).encode("utf-8"))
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
                if sync_system is None:
                    raise RuntimeError("sync_system unavailable (missing optional dependency such as openpyxl)")
                result = sync_system.update_from_payload(payload)
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(json.dumps(result).encode("utf-8"))
                print(f"[SAVE] Successfully synchronized: {result.get('counts', {})}")
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self._send_cors_headers()
                self.end_headers()
                err_resp = {"success": False, "error": str(e)}
                self.wfile.write(json.dumps(err_resp).encode("utf-8"))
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
