# Ayah highlighting sync

Because each MP3 is exactly one ayah, highlighting needs no timing
data: the player's current item index IS the ayah being played.

- Pashto only: `ayahIndex = player.currentMediaItemIndex`
- Arabic + Pashto: `ayahIndex = player.currentMediaItemIndex / 2`
  (even item = Arabic, odd item = Pashto, same ayah)

## Android (Media3)

```kotlin
player.addListener(object : Player.Listener {
    override fun onMediaItemTransition(mediaItem: MediaItem?, reason: Int) {
        val ayahIndex = if (combinedMode)
            player.currentMediaItemIndex / 2
        else
            player.currentMediaItemIndex
        highlightAyah(ayahIndex)          // update row background
        recyclerView.smoothScrollToPosition(ayahIndex)
    }
})
```

Tips:
- Give each MediaItem a mediaId of the ayah ref (`"112:1"`) and read
  `mediaItem.mediaId` in the callback — safer than index math if the
  queue is ever filtered or reordered.
- Highlight Arabic text and Pashto translation rows together; use a
  different shade while the Pashto item plays
  (`currentMediaItemIndex % 2 == 1` in combined mode).
- Repeat-one-ayah: `player.repeatMode = Player.REPEAT_MODE_ONE`
  repeats the current item; for repeat Arabic+Pashto pair, seek back
  two items on transition instead.
- Playback speed: `player.setPlaybackSpeed(0.75f)` works per item.
- Save position: store surah, ayahIndex and mode; restore with
  `setMediaItems(items, startIndex, 0L)` as in PLAYER.md.

Web demo with highlighting: https://api.pushtodictionary.com/v1/player.html
