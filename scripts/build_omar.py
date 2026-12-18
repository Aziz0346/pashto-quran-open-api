#!/usr/bin/env python3
"""Build Omar Khatab / Barkatullah Salim surah-level translation for the API.
Originals: browser downloads (permission from Omar Khatab/site owner confirmed by Aziz 2026-12-18).
Outputs into r2_open_api/: audio/omar-khatab/{48k,32k}/{surah:03d}.mp3 (+115-dua),
v1/translations/omar-khatab/{index,surahs,{n}}.json, v1/translations.json,
downloads/omar-khatab-{48k,32k}.zip ; updates v1/index.json + v1/LICENSE.md + index.html note.
"""
import hashlib, json, re, shutil, subprocess, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path.home() / "workspace/goals/pashto-quran-audio-and-metadata-scrape/hidden_files"
ROOT = BASE / "r2_open_api"
ORIG = BASE / "kabirstori/originals"
ORIG.mkdir(parents=True, exist_ok=True)
API = "https://api.pushtodictionary.com"

# collect originals with canonical names
src_dirs = [Path.home() / "workspace/browser_downloads/sess-3716547323",
            Path.home() / "workspace/browser_downloads/node-session-ec5ea0d6-a557-47dc-bb8b-3ccc22c9bde3"]
found = {}
for d in src_dirs:
    for p in d.glob("*.mp3"):
        m = re.search(r"-(\d{3}\.[A-Za-z0-9-]+\.mp3)$", p.name)
        if m:
            found[m.group(1)] = p
print("originals found:", len(found))
assert len(found) == 115, sorted(set(range(1, 116)) - {int(k[:3]) for k in found})
for name, p in found.items():
    dst = ORIG / name
    if not dst.exists() or dst.stat().st_size != p.stat().st_size:
        shutil.copy2(p, dst)

def probe(p):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration,bit_rate,size", "-show_entries", "stream=codec_name,sample_rate,channels",
        "-of", "json", str(p)])
    j = json.loads(out); f, s = j["format"], j["streams"][0]
    return dict(duration=round(float(f["duration"]), 3), bit_rate=int(f["bit_rate"]),
                size=int(f["size"]), codec=s["codec_name"], sample_rate=int(s["sample_rate"]),
                channels=int(s["channels"]))

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

REND = {"48k": dict(bitrate="48k", rate=24000), "32k": dict(bitrate="32k", rate=16000)}
jobs = []
for name in sorted(found):
    num = int(name[:3])
    out_name = "115-dua.mp3" if num == 115 else f"{num:03d}.mp3"
    for r, cfg in REND.items():
        out = ROOT / "audio/omar-khatab" / r / out_name
        out.parent.mkdir(parents=True, exist_ok=True)
        jobs.append((ORIG / name, out, cfg))

def encode(job):
    src, out, cfg = job
    if out.exists() and out.stat().st_size > 1000:
        return out.name, "skip"
    tmp = out.with_suffix(".tmp.mp3")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn",
        "-codec:a", "libmp3lame", "-b:a", cfg["bitrate"], "-ar", str(cfg["rate"]), "-ac", "1",
        "-id3v2_version", "0", "-write_xing", "0", str(tmp)])
    tmp.replace(out)
    return out.name, "done"

print("encoding", len(jobs), "files...")
with ThreadPoolExecutor(max_workers=4) as ex:
    for i, (n, st) in enumerate(ex.map(encode, jobs), 1):
        if i % 40 == 0: print(i, "/", len(jobs), flush=True)
print("encode complete")

surahs = {s["surah_number"]: s for s in json.load(open(ROOT / "v1/surahs.json"))["surahs"]}
rows = []
for name in sorted(found):
    num = int(name[:3]); is_dua = num == 115
    out_name = "115-dua.mp3" if is_dua else f"{num:03d}.mp3"
    op = probe(ORIG / name)
    row = dict(number=num, source_file=name, is_dua=is_dua,
               duration_seconds=op["duration"],
               original=dict(bytes=op["size"], bitrate_kbps=round(op["bit_rate"] / 1000),
                             sample_rate_hz=op["sample_rate"], channels=op["channels"],
                             sha256=sha(ORIG / name)),
               audio={})
    if not is_dua:
        s = surahs[num]
        row.update(surah_number=num, surah_slug=s["surah_slug"], surah_name_en=s["surah_name_en"],
                   surah_name_ar=s["surah_name_ar"], surah_meaning_en=s["surah_meaning_en"],
                   ayah_count=s["surah_ayah_count"], revelation_type=s["revelation_type"],
                   juz_start=s["juz_start"], juz_end=s["juz_end"])
    else:
        row.update(surah_name_en="Dua (supplication after completion)", surah_name_ar="دعاء")
    for r in REND:
        p = ROOT / "audio/omar-khatab" / r / out_name
        row["audio"][r] = dict(url=f"{API}/audio/omar-khatab/{r}/{out_name}",
                               bytes=p.stat().st_size, sha256=sha(p),
                               bitrate_kbps=int(r[:2]), sample_rate_hz=REND[r]["rate"], channels=1)
    rows.append(row)

tot_dur = round(sum(r["duration_seconds"] for r in rows), 1)
tot = {r: sum(x["audio"][r]["bytes"] for x in rows) for r in REND}
meta = dict(
    id="omar-khatab", name="Omar Khatab Pashto translation with Qari Barkatullah Salim",
    language="Pashto", includes_arabic_recitation=True, granularity="surah",
    qari="Qari Barkatullah Salim", translator="Omar Khatab", narrator="Omar Khatab",
    source="kabirstori.com", source_url="https://kabirstori.com/quran-sharif-pa-pakhto/",
    attribution="Arabic recitation by Qari Barkatullah Salim; Pashto translation by Omar Khatab; source: kabirstori.com",
    license="Free to use in any application, commercial or non-commercial, with attribution to Omar Khatab, Qari Barkatullah Salim and kabirstori.com. Redistributed with the permission of Omar Khatab / the site owner.",
    counts=dict(surahs=114, dua=1, files=115, duration_seconds=tot_dur,
                duration_hours=round(tot_dur / 3600, 2),
                bytes_48k=tot["48k"], bytes_32k=tot["32k"],
                original_bytes=sum(r["original"]["bytes"] for r in rows)),
    renditions={r: dict(bitrate_kbps=int(r[:2]), sample_rate_hz=REND[r]["rate"], channels=1,
                        format="mp3",
                        url_template=f"{API}/audio/omar-khatab/{r}/{{surah:03d}}.mp3",
                        example=f"{API}/audio/omar-khatab/{r}/112.mp3") for r in REND},
    endpoints=dict(index=f"{API}/v1/translations/omar-khatab/index.json",
                   surahs=f"{API}/v1/translations/omar-khatab/surahs.json",
                   surah=f"{API}/v1/translations/omar-khatab/{{surah}}.json",
                   download_48k=f"{API}/downloads/omar-khatab-48k.zip",
                   download_32k=f"{API}/downloads/omar-khatab-32k.zip"),
    notes="Each MP3 is one full surah: Arabic recitation and Pashto translation alternating ayah by ayah inside the file. No per-ayah timestamps; for ayah-by-ayah playback use the default translation endpoints.")

tdir = ROOT / "v1/translations/omar-khatab"; tdir.mkdir(parents=True, exist_ok=True)
(tdir / "index.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
(tdir / "surahs.json").write_text(json.dumps(dict(count=len(rows), **{k: meta[k] for k in
    ("id", "name", "attribution", "license")}, surahs=rows), ensure_ascii=False, indent=1))
for row in rows:
    (tdir / f"{row['number']}.json").write_text(json.dumps(
        dict(translation="omar-khatab", attribution=meta["attribution"], **row),
        ensure_ascii=False, indent=1))

translations = dict(count=2, translations=[
    dict(id="pashto-ayah", name="Pashto translation (ayah by ayah)", granularity="ayah",
         language="Pashto", includes_arabic_recitation=False,
         audio_url_template=f"{API}/audio/{{surah:03d}}/{{surah:03d}}{{ayah:03d}}.mp3",
         combined_playlist=f"{API}/v1/combined/{{surah}}.json",
         surahs=f"{API}/v1/surahs.json", ayah=f"{API}/v1/ayahs/{{surah}}/{{ayah}}.json"),
    dict(id="omar-khatab", name=meta["name"], granularity="surah", language="Pashto",
         includes_arabic_recitation=True, qari=meta["qari"], translator=meta["translator"],
         attribution=meta["attribution"], index=meta["endpoints"]["index"],
         surahs=meta["endpoints"]["surahs"], surah=meta["endpoints"]["surah"])])
(ROOT / "v1/translations.json").write_text(json.dumps(translations, ensure_ascii=False, indent=1))

# offline zips (stored, mp3 already compressed)
for r in REND:
    zp = ROOT / "downloads" / f"omar-khatab-{r}.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_STORED) as z:
        for row in rows:
            out_name = "115-dua.mp3" if row["is_dua"] else f"{row['number']:03d}.mp3"
            z.write(ROOT / "audio/omar-khatab" / r / out_name, f"omar-khatab/{r}/{out_name}")
        z.writestr("surahs.json", (tdir / "surahs.json").read_text())
        z.writestr("LICENSE.txt", meta["attribution"] + "\n" + meta["license"] + "\n")
    print(zp.name, zp.stat().st_size)

# update main index
idxp = ROOT / "v1/index.json"; idx = json.load(open(idxp))
idx["version"] = "1.1.0"
idx["translations"] = translations["translations"]
idx["endpoints"]["translations"] = f"{API}/v1/translations.json"
idx["endpoints"]["omar_khatab_index"] = meta["endpoints"]["index"]
idx["endpoints"]["omar_khatab_surahs"] = meta["endpoints"]["surahs"]
idx["endpoints"]["omar_khatab_surah"] = meta["endpoints"]["surah"]
idxp.write_text(json.dumps(idx, ensure_ascii=False, indent=1))

lic = ROOT / "v1/LICENSE.md"; txt = lic.read_text()
if "Omar Khatab" not in txt:
    lic.write_text(txt.rstrip() + "\n\n## Omar Khatab translation (audio/omar-khatab/)\n\n"
        "Arabic recitation by Qari Barkatullah Salim; Pashto translation by Omar Khatab; "
        "source: kabirstori.com. Free to use in any application, commercial or non-commercial, "
        "with attribution to Omar Khatab, Qari Barkatullah Salim and kabirstori.com. "
        "Redistributed with the permission of Omar Khatab / the site owner.\n")

print(json.dumps(meta["counts"], indent=1))
print("DONE")
