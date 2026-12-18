# Ayah-by-ayah playback + combining with a qari

Every MP3 in this API is **one single ayah** (e.g. `/audio/112/112001.mp3`
is only 112:1, about 3.3 seconds). There is no full-surah MP3.

If clicking ayah 5 starts the surah from ayah 1, the bug is in the player
queue: the playlist was rebuilt and started at index 0. Fix: build the
playlist once, then start it at the clicked ayah's index.

## Pashto only (Android, Media3 ExoPlayer)

```kotlin
val items = surah.ayahs.map { MediaItem.fromUri(it.audio.url) }
player.setMediaItems(items, startAyahIndex, 0L) // startAyahIndex = ayahNumber - 1
player.prepare()
player.play()
// Highlight: player.currentMediaItemIndex is the ayah index being played.
```

## Arabic qari + Pashto translation, ayah by ayah

Queue two items per ayah: Arabic recitation first, then Pashto.
Start index for ayah N is `(N - 1) * 2`.

```kotlin
fun arabicUrl(folder: String, surah: Int, ayah: Int) =
    "https://everyayah.com/data/$folder/%03d%03d.mp3".format(surah, ayah)

val items = surah.ayahs.flatMap { a ->
    listOf(
        MediaItem.fromUri(arabicUrl("Alafasy_128kbps", a.surahNumber, a.ayahNumber)),
        MediaItem.fromUri(a.audio.url) // Pashto translation
    )
}
player.setMediaItems(items, (startAyahNumber - 1) * 2, 0L)
player.prepare()
player.play()
// Current ayah = player.currentMediaItemIndex / 2
// Even index = Arabic, odd index = Pashto.
```

Qari folders (Alafasy, Husary, Abdul Basit, Minshawi, Maher Al-Muaiqly,
Saud Ash-Shuraym, Ahmed Al-Ajamy, Hudhaify) are listed in
`/v1/recitations.json`.

## Ready-made combined playlist

`GET /v1/combined/{surah}.json` returns the alternating Arabic/Pashto
sequence for a surah with an `index` per item, so any player can queue it
directly and start at `(ayahNumber - 1) * 2`.

## Web demo

https://api.pushtodictionary.com/v1/player.html — click any ayah and
playback starts from that ayah, in Arabic+Pashto, Pashto-only, or
Arabic-only mode.
