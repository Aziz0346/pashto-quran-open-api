# Pashto Quran Open API

Free, open-source Pashto Quran translation API with two Pashto voices:
ayah-by-ayah audio, plus Omar Khatab's surah-level translation with
Qari Barkatullah Salim's Arabic recitation.
No API key, no account — use it in any app, commercial or
non-commercial, with attribution to
[Pushto Dictionary](https://pushtodictionary.com).

**Live API:** https://api.pushtodictionary.com
**Player demo:** https://api.pushtodictionary.com/v1/player.html

## What you get

- 114 surahs, 6,236 ayahs
- Pashto translation audio, one MP3 per ayah (32 kbps, ~21 hours)
- Arabic text plus Pashto (4 translations), English (3), Dari and
  Urdu translations per ayah
- Combined Arabic qari + Pashto playlists, ayah by ayah
- Offline per-surah download packs (zip, SHA-256 verified)
- SQLite database and full metadata downloads
- **Second translation voice:** Omar Khatab's Pashto translation with
  Qari Barkatullah Salim's Arabic recitation, one MP3 per surah
  (114 surahs + Dua, 47.9 hours) in 48 kbps and 32 kbps renditions

## Endpoints

| Endpoint | Description |
|---|---|
| `GET /v1/index.json` | API index |
| `GET /v1/surahs.json` | List all 114 surahs |
| `GET /v1/surahs/{surah}.json` | Surah with all ayahs, texts, audio URLs |
| `GET /v1/ayahs/{surah}/{ayah}.json` | Single ayah |
| `GET /v1/juz/{juz}.json` | Juz ayah list |
| `GET /v1/combined/{surah}.json` | Arabic qari + Pashto alternating playlist |
| `GET /v1/recitations.json` | Arabic qari list |
| `GET /v1/downloads.json` | Offline per-surah packs |
| `GET /audio/{surah:03d}/{surah:03d}{ayah:03d}.mp3` | Pashto audio, one ayah |
| `GET /v1/translations.json` | Translation voices list |
| `GET /v1/translations/omar-khatab/surahs.json` | Omar Khatab translation, all surahs |
| `GET /v1/translations/omar-khatab/{surah}.json` | Omar Khatab translation, one surah |
| `GET /audio/omar-khatab/{48k,32k}/{surah:03d}.mp3` | Omar Khatab audio, one surah |
| `GET /v1/openapi.json` | OpenAPI 3.1 spec |

```js
const surah = await (await fetch(
  "https://api.pushtodictionary.com/v1/surahs/112.json")).json();
new Audio(surah.ayahs[0].audio.url).play();
```

## Guides

- [Player guide](docs/PLAYER.md) — start at any ayah, combine with a qari
- [Offline downloads](docs/OFFLINE.md) — per-surah packs, Android flow
- [Highlighting sync](docs/HIGHLIGHTING.md) — ayah highlighting with Media3
- [Android example](examples/android-player.kt) — ayah-by-ayah voice
- [Android Omar Khatab example](examples/android-omar-khatab.kt) — surah-level voice, 48k/32k quality, resume, offline verify

## Self-hosting

The API is static files on Cloudflare R2. Create a bucket, connect a
domain, apply `cors.json`, and upload the dataset preserving keys
(`v1/...`, `audio/...`, `downloads/...`) with `scripts/upload.sh`
(rclone) or any S3-compatible tool. Audio and packs are not in this
repo (about 700 MB); fetch them from the live API or the download packs.

## License

MIT for code and documentation. Dataset free to use with attribution
to Pushto Dictionary. The Omar Khatab translation is free to use with
attribution to Omar Khatab, Qari Barkatullah Salim and kabirstori.com,
redistributed with the permission of Omar Khatab / the site owner. Translation texts are credited to their
respective translators; see [LICENSE](LICENSE).
