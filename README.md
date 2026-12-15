# Sonic Spectrums

Interactive exercise slides for Sonic Minds workshops, one per spectrum (from the UI Workshop template). Drag the handle between the two ends, play the three sounds for each side (a click plays a sound and makes it that side's pick, in yellow), and place each person's answer with Enter to see the room average.

**`Sonic Spectrums.html` is the deck:** every spectrum, one after the other, like presentation slides. Each spectrum's folder also has its own single-slide file. Every file has its sounds built in, so it works offline in any browser.

## Presenting

| Key | Does |
|---|---|
| ↓ ↑ · Page Down / Page Up · a presentation clicker | Next / previous spectrum |
| Home / End | First / last spectrum |
| G or Esc | All spectrums at once: click one (or use the arrows and Enter) to jump to it |
| ← → or drag | Move the handle (Shift for bigger steps) |
| 1–6 | Play and pick a sound (1–3 left side, 4–6 right side) |
| Space | Play / pause |
| Enter · Backspace · R | Place an answer · undo the last answer · reset this spectrum |
| × on a sound (hover) · Z | Remove that sound · undo the removal (or click Undo) |
| F | Full screen |
| E | Edit: show the track names and add or remove sounds. The deck opens hidden, showing "Sound 1"–"Sound 6" instead of names |

Moving the mouse shows these hints and the slide controls (bottom right) for a moment. The address ends in the spectrum's name (for example `#warm-cold`), so a bookmark or reload opens that spectrum. Answers and picks stay on each spectrum while the file is open; reopening it starts clean.

## Adding sounds

1. Put three audio files (mp3, m4a, wav, aac, flac, ogg, aiff) in each side's folder, for example `Soft-Hard/sounds/soft/` and `Soft-Hard/sounds/hard/`.
   Start the file names with 1, 2, 3 to set their order: `1 Pillow.mp3` shows as "Pillow".
2. Rebuild the slides:

```bash
python3 "_template/build.py"
```

This rebuilds the deck and every single-slide file.

### Or add and remove them in the deck

Drop sound files onto a slot (or onto either half of a slide), or click the × on a sound to remove it (Undo or Z brings it back). The browser remembers these changes, so they're still there when you close the deck and open it again later, in the same browser. They stay in that browser only. To build them into the files (for another computer, or to share):

1. Open the deck with `#export-sounds` at the end of its address (in the same browser). It downloads `Sonic Spectrums sounds.json` to Downloads.
2. Run:

```bash
python3 "_template/import_sounds.py"
```

It puts each sound in its spectrum's folder as `1 Name`, `2 Name`, `3 Name`, moves any sound you replaced or removed to that spectrum's `sounds/_removed` folder (nothing is deleted), and rebuilds.

## Template

- `_template/slide.html`: the slide design (shared by all spectrums)
- `_template/spectrums.json`: each spectrum's folder, two end names and symbols, in deck order. Add an entry here for a new spectrum.
- `_template/build.py`: builds every slide from the two above
- `_template/import_sounds.py`: brings sounds added in the browser into the folders, then runs the build
