// Pashto Quran Open API — Android Media3 example
// Start at any ayah, Arabic qari + Pashto translation, highlighting sync.

fun arabicUrl(folder: String, surah: Int, ayah: Int) =
    "https://everyayah.com/data/$folder/%03d%03d.mp3".format(surah, ayah)

fun pashtoUrl(surah: Int, ayah: Int) =
    "https://api.pushtodictionary.com/audio/%03d/%03d%03d.mp3".format(surah, surah, ayah)

// Build the combined queue for a surah (ayahCount from /v1/surahs.json)
fun combinedItems(surah: Int, ayahCount: Int, qariFolder: String = "Alafasy_128kbps") =
    (1..ayahCount).flatMap { ayah ->
        listOf(
            MediaItem.Builder()
                .setUri(arabicUrl(qariFolder, surah, ayah))
                .setMediaId("$surah:$ayah:ar").build(),
            MediaItem.Builder()
                .setUri(pashtoUrl(surah, ayah))
                .setMediaId("$surah:$ayah:ps").build()
        )
    }

// Play starting at the clicked ayah (NOT from the beginning):
// player.setMediaItems(combinedItems(112, 4), (startAyah - 1) * 2, 0L)
// player.prepare(); player.play()

// Highlighting: current ayah = player.currentMediaItemIndex / 2
// (even item = Arabic, odd item = Pashto, same ayah).
// See docs/HIGHLIGHTING.md and docs/OFFLINE.md for the full guides.
