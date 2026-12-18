#!/usr/bin/env python3
"""Upload r2_open_api package to Cloudflare R2 via REST API (bearer token from Secure Vault surrogate).
Resumable: progress in upload_progress.jsonl; skips keys already uploaded with matching size.
Rate: Cloudflare REST limit 1200 req/5min account-wide; we pace to ~200/min.
"""
import json, sys, time, mimetypes, urllib.request, urllib.error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

ACCOUNT_ID = "20d5e01e859a42a271cbbb77ea695f06"
BUCKET = "pashto-quran-api"
ROOT = Path(__file__).parent / "r2_open_api"
PROGRESS = Path(__file__).parent / "upload_progress.jsonl"
SKIP = {"upload.sh", "cors.json"}
CTYPE = {".mp3": "audio/mpeg", ".json": "application/json", ".html": "text/html; charset=utf-8",
         ".md": "text/markdown; charset=utf-8", ".csv": "text/csv; charset=utf-8",
         ".db": "application/octet-stream", ".zip": "application/zip", ".sh": "text/plain"}

done = {}
if PROGRESS.exists():
    for line in PROGRESS.read_text().splitlines():
        try:
            d = json.loads(line); done[d["key"]] = d["size"]
        except Exception:
            pass

files = [p for p in sorted(ROOT.rglob("*")) if p.is_file() and p.name not in SKIP]
todo = [(p, p.relative_to(ROOT).as_posix()) for p in files if done.get(p.relative_to(ROOT).as_posix()) != p.stat().st_size]
print(f"total {len(files)} already {len(files)-len(todo)} todo {len(todo)}", flush=True)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        raise RuntimeError("redirect refused")

opener = urllib.request.build_opener(NoRedirect())
start = time.time(); sent = 0; failed = []

def upload(item):
    p, key = item
    data = p.read_bytes()
    url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/r2/buckets/{BUCKET}/objects/{key}"
    for attempt in range(5):
        req = urllib.request.Request(url, data=data, method="PUT")
        req.add_header("Content-Type", CTYPE.get(p.suffix, "application/octet-stream"))
        req.add_header("Cache-Control", "public, max-age=31536000, immutable" if p.suffix == ".mp3" else "public, max-age=3600")
        add_surrogate_to_request(req, "custom.cloudflare-r2", allowed_hosts=["api.cloudflare.com"])
        try:
            with opener.open(req, timeout=120) as r:
                body = json.loads(r.read())
            if body.get("success"):
                return key, len(data), None
            err = str(body.get("errors"))[:200]
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code} {e.read()[:200]!r}"
            if e.code == 429:
                time.sleep(30 * (attempt + 1)); continue
            if e.code in (401, 403):
                return key, 0, err
        except Exception as e:
            err = str(e)[:200]
        time.sleep(3 * (attempt + 1))
    return key, 0, err

# pace: submit in batches, ~200/min
BATCH = 100
with open(PROGRESS, "a") as prog:
    for i in range(0, len(todo), BATCH):
        batch = todo[i:i + BATCH]
        t0 = time.time()
        with ThreadPoolExecutor(max_workers=10) as ex:
            for fut in as_completed([ex.submit(upload, it) for it in batch]):
                key, size, err = fut.result()
                if err:
                    failed.append((key, err)); print("FAIL", key, err, flush=True)
                else:
                    prog.write(json.dumps({"key": key, "size": size}) + "\n"); prog.flush()
        sent += len(batch)
        print(f"{sent}/{len(todo)} elapsed {int(time.time()-start)}s failed {len(failed)}", flush=True)
        wait = 30 - (time.time() - t0)  # 100 per 30s = 200/min
        if wait > 0 and i + BATCH < len(todo):
            time.sleep(wait)
print("DONE failed", len(failed))
for k, e in failed[:20]:
    print(k, e)
