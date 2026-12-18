# Offline per-surah downloads

`GET /v1/downloads.json` lists 114 packs, one per surah:

```
https://api.pushtodictionary.com/downloads/surah-112.zip
```

Each pack contains `audio/{surah}/*.mp3` (one MP3 per ayah),
`surah.json` (texts + audio metadata) and `combined.json`
(Arabic qari + Pashto playlist). The manifest gives `bytes` and
`sha256` per pack — verify both after downloading.

Sizes: smallest packs are a few hundred KB; Al-Baqarah is about
24 MB; all 114 packs together are about 308 MB. Let users download
per surah, not everything at once.

## Android flow

1. Fetch `/v1/downloads.json`, show pack size before downloading.
2. Download with WorkManager (survives app close, Wi-Fi constraint
   optional), reporting progress from bytes read / `bytes`.
3. Verify SHA-256 of the zip; delete and retry on mismatch.
4. Unzip into `filesDir/pashto_quran/` preserving `audio/{surah}/`.
5. Mark the surah downloaded in your DB (surah number, pack sha256).
6. Play local-first: if `audio/{surah}/{surah}{ayah}.mp3` exists on
   disk use the file URI, otherwise stream the API URL.

```kotlin
fun ayahUri(context: Context, surah: Int, ayah: Int): Uri {
    val local = File(context.filesDir,
        "pashto_quran/audio/%03d/%03d%03d.mp3".format(surah, surah, ayah))
    return if (local.exists()) Uri.fromFile(local)
    else Uri.parse("https://api.pushtodictionary.com/audio/%03d/%03d%03d.mp3"
        .format(surah, surah, ayah))
}
```

Delete pack = delete `audio/{surah}/` folder and clear the DB flag.
Arabic qari audio is not in the pack; cache it separately with
Media3 SimpleCache or download from the qari template in
`/v1/recitations.json` the same way.
