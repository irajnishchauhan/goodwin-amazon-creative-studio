#!/usr/bin/env python3
"""
GOODWIN BATTERIES — Live Editable Creative Production Dashboard Server
Serves dashboard UI + live JSON API connected directly to actual project files:
- GET  /api/state            -> live studio_state.json
- POST /api/approval         -> updates creative approval status, appends revision note, syncs 07_APPROVAL/{Pending,Approved,Rejected}/
- POST /api/sku-asin         -> updates Amazon ASIN for any SKU in studio_state.json + 02_PRODUCT_DATABASE/SKU_Master/sku_database.json
- GET  /files/<rel_path>     -> serves actual project images & downloadable exports
"""
import json
import mimetypes
import shutil
import urllib.parse
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DASH_DIR = ROOT / "dashboard"
STATE_PATH = DASH_DIR / "data/studio_state.json"
SKU_DB_PATH = ROOT / "02_PRODUCT_DATABASE/SKU_Master/sku_database.json"
APPROVAL_DIR = ROOT / "07_APPROVAL"
PORT = 8787

def recompute_summary(state: dict) -> dict:
    creatives = state.get("creatives", [])
    s = state["summary"]
    s["pending_approvals"] = sum(1 for c in creatives if c.get("approval_status") == "Pending")
    s["approved_creatives"] = sum(1 for c in creatives if c.get("approval_status") == "Approved")
    s["rejected_creatives"] = sum(1 for c in creatives if c.get("approval_status") == "Rejected")
    s["compliance_failures"] = sum(1 for c in creatives if not c.get("compliance_passed", False))
    s["final_exports"] = len(creatives)
    if creatives:
        s["avg_quality_score"] = round(sum(c.get("total_score", 0) for c in creatives) / len(creatives), 1)
    state["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return state

def sync_approval_folders(creative: dict, new_status: str):
    fname = creative["filename"]
    sku_id = creative.get("sku_id", "")
    src_export = ROOT / creative["rel_path"]
    for folder in ("Pending", "Approved", "Rejected"):
        for cand in (APPROVAL_DIR / folder / fname, APPROVAL_DIR / folder / sku_id / fname):
            if cand.exists():
                cand.unlink()
    target_dir = (APPROVAL_DIR / new_status / sku_id) if (sku_id and sku_id.startswith("SKU_") and sku_id != "SKU_001") else (APPROVAL_DIR / new_status)
    target_dir.mkdir(parents=True, exist_ok=True)
    if src_export.exists():
        shutil.copy2(src_export, target_dir / fname)

class StudioHandler(BaseHTTPRequestHandler):
    def _send_json(self, obj, status=200):
        raw = json.dumps(obj, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _send_file(self, path: Path, download=False):
        if not path.exists() or not path.is_file():
            self.send_error(404, "File not found")
            return
        # Ensure path stays inside ROOT
        try:
            path.resolve().relative_to(ROOT.resolve())
        except ValueError:
            self.send_error(403, "Forbidden")
            return
        ctype, _ = mimetypes.guess_type(str(path))
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{path.name}"')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)
        if path in ("/", "/index.html"):
            self._send_file(DASH_DIR / "index.html")
        elif path == "/api/state":
            state = json.loads(STATE_PATH.read_text())
            self._send_json(state)
        elif path == "/api/seo":
            seo_path = ROOT / "02_PRODUCT_DATABASE/SKU_Master/amazon_india_seo_listings_30_skus.json"
            self._send_json(json.loads(seo_path.read_text()) if seo_path.exists() else [])
        elif path.startswith("/files/"):
            rel = urllib.parse.unquote(path[len("/files/"):])
            self._send_file(ROOT / rel, download=("download" in qs))
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        if self.path == "/api/approval":
            cid = body.get("id")
            new_status = body.get("status")
            note = (body.get("note") or "").strip()
            if new_status not in ("Pending", "Approved", "Rejected"):
                return self._send_json({"error": "Invalid status"}, 400)
            state = json.loads(STATE_PATH.read_text())
            found = None
            for c in state["creatives"]:
                if c["id"] == cid:
                    c["approval_status"] = new_status
                    rev_num = len(c.get("revision_history", [])) + 1
                    c.setdefault("revision_history", []).append({
                        "version": f"rev-{rev_num}",
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "score": c["total_score"],
                        "note": note or f"Status updated to {new_status} via Studio Dashboard.",
                    })
                    sync_approval_folders(c, new_status)
                    found = c
                    break
            if not found:
                return self._send_json({"error": "Creative not found"}, 404)
            recompute_summary(state)
            STATE_PATH.write_text(json.dumps(state, indent=2))
            return self._send_json({"ok": True, "creative": found, "summary": state["summary"]})

        elif self.path == "/api/sku-asin":
            sku_id = body.get("sku_id")
            asin = (body.get("amazon_asin") or "").strip() or "PENDING_CLIENT_INPUT"
            state = json.loads(STATE_PATH.read_text())
            updated = False
            for s in state["skus"]:
                if s["sku_id"] == sku_id:
                    s["amazon_asin"] = asin
                    updated = True
                    break
            if not updated:
                return self._send_json({"error": "SKU not found"}, 404)
            STATE_PATH.write_text(json.dumps(state, indent=2))
            if SKU_DB_PATH.exists():
                db = json.loads(SKU_DB_PATH.read_text())
                for s in db.get("skus", []):
                    if s["sku_id"] == sku_id:
                        s["amazon_asin"] = asin
                SKU_DB_PATH.write_text(json.dumps(db, indent=2))
            return self._send_json({"ok": True, "sku_id": sku_id, "amazon_asin": asin})

        self.send_error(404, "Not Found")

    def log_message(self, fmt, *args):
        pass

if __name__ == "__main__":
    print(f"GOODWIN Creative Studio Dashboard running at http://localhost:{PORT}")
    HTTPServer(("127.0.0.1", PORT), StudioHandler).serve_forever()
