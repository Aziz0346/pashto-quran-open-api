// Pashto Quran Open API — Omar Khatab voice, Android Media3 snippet
// Surah-level Arabic (Qari Barkatullah Salim) + Pashto translation (Omar Khatab).
// Attribution to show in the app: Omar Khatab, Qari Barkatullah Salim, kabirstori.com
//
// Metadata (duration, exact bytes, SHA-256 for both qualities):
//   GET https://api.pushtodictionary.com/v1/translations/omar-khatab/surahs.json
//   GET https://api.pushtodictionary.com/v1/translations/omar-khatab/{surah}.json   (115 = Dua)
//
// Requires: androidx.media3:media3-exoplayer (same as the ayah-by-ayah voice)

import androidx.media3.common.MediaItem
import androidx.media3.common.MediaMetadata
import java.io.File

enum class OmarQuality(val folder: String) { HIGH_48K("48k"), LOW_32K("32k") }

fun omarKhatabUrl(surah: Int, quality: OmarQuality = OmarQuality.HIGH_48K): String {
    require(surah in 1..115) // 1..114 surahs, 115 = Dua
    val file = if (surah == 115) "115-dua.mp3" else "%03d.mp3".format(surah)
    return "https://api.pushtodictionary.com/audio/omar-khatab/${quality.folder}/$file"
}

// Prefer a downloaded file when present, otherwise stream.
fun omarKhatabItem(
    surah: Int,
    surahNameEn: String,
    quality: OmarQuality = OmarQuality.HIGH_48K,
    downloadedFile: File? = null
): MediaItem {
    val uri = if (downloadedFile?.exists() == true) downloadedFile.toURI().toString()
              else omarKhatabUrl(surah, quality)
    return MediaItem.Builder()
        .setUri(uri)
        .setMediaId("omar-khatab:$surah")
        .setMediaMetadata(
            MediaMetadata.Builder()
                .setTitle(if (surah == 115) "Dua" else "Surah $surahNameEn")
                .setArtist("Qari Barkatullah Salim · Omar Khatab (Pashto)")
                .build()
        )
        .build()
}

// Play one surah, resuming where the user left off:
//   val item = omarKhatabItem(112, "Al-Ikhlas", OmarQuality.HIGH_48K, localFileOrNull)
//   player.setMediaItem(item, savedPositionMs)   // 0L for a fresh start
//   player.prepare(); player.play()
//
// Save player.currentPosition against mediaId "omar-khatab:{surah}" on pause/stop,
// and restore it above — these are long files (Al-Baqarah is ~3.7 hours),
// so resume matters more here than in ayah mode.
//
// Play through the whole Quran in order (names from surahs.json):
//   val items = (1..115).map { omarKhatabItem(it, names[it] ?: "", quality, localFiles[it]) }
//   player.setMediaItems(items, startSurah - 1, savedPositionMs)
//
// Offline: download omarKhatabUrl(surah, LOW_32K) with WorkManager, then verify
// file length and SHA-256 against audio["32k"].bytes / .sha256 from
// /v1/translations/omar-khatab/{surah}.json before marking it downloaded.
// Full set is 690 MB at 32k / 1.03 GB at 48k, so offer per-surah downloads,
// not a single "download all" without showing that size first.
//
// Note: this voice is surah-level only — no ayah highlighting or tap-an-ayah
// start. Keep the ayah-by-ayah voice for reading mode; use this one for
// "listen to the full surah with translation".
