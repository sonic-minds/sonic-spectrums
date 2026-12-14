#!/usr/bin/env python3
"""Build every Sonic Spectrum slide.

For each spectrum in spectrums.json, reads the sounds in
  <Folder>/sounds/<left>/   and   <Folder>/sounds/<right>/
(the first three audio files in each, in file-name order: start a name with 1, 2, 3 to set the order;
the number is left out of the name shown on the slide) and writes
  <Folder>/Sonic Spectrums - <Left> to <Right>.html
with the sounds and the font built in, so the file works on its own, offline.

Also writes "Sonic Spectrums.html", the deck with every spectrum in order (the order of spectrums.json).

Run:  python3 "_template/build.py"
"""
import base64, json, math, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FONT = HERE / "albert-sans-latin.woff2"
AUDIO = {".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".aac": "audio/aac", ".wav": "audio/wav",
         ".flac": "audio/flac", ".ogg": "audio/ogg", ".aif": "audio/aiff", ".aiff": "audio/aiff"}


def sun(r, r1, r2):
    """A sun: circle of radius r, eight rays from r1 to r2."""
    cx, cy = 180, 190
    rays = []
    for k in range(8):
        a = k * math.pi / 4
        rays.append(f"M{cx + r1 * math.cos(a):.1f} {cy + r1 * math.sin(a):.1f} L{cx + r2 * math.cos(a):.1f} {cy + r2 * math.sin(a):.1f}")
    return f'<svg viewBox="0 0 360 380"><circle cx="{cx}" cy="{cy}" r="{r}"/><path d="{" ".join(rays)}"/></svg>'


def icon(spec):
    if spec.startswith("SUN:"):
        return sun(*map(int, spec[4:].split(":")))
    return spec


def sounds(folder):
    files = sorted((f for f in folder.glob("*") if f.suffix.lower() in AUDIO), key=lambda f: f.name.lower()) if folder.is_dir() else []
    out = []
    for f in files[:3]:
        name = re.sub(r"^\d+\s*[-_.)]?\s*", "", f.stem)
        b64 = base64.b64encode(f.read_bytes()).decode()
        out.append({"name": name, "src": f"data:{AUDIO[f.suffix.lower()]};base64,{b64}"})
    return out, len(files)


def spectrum(sp):
    """One spectrum's data for the page, with its sounds read from its folder."""
    left, right = sp["left"], sp["right"]
    base = ROOT / sp["folder"]
    for side in (left, right):
        (base / "sounds" / side.lower()).mkdir(parents=True, exist_ok=True)
    l, nl = sounds(base / "sounds" / left.lower())
    r, nr = sounds(base / "sounds" / right.lower())
    note = "".join(f"  ({n} files in {s.lower()}, only the first 3 are used)" for n, s in ((nl, left), (nr, right)) if n > 3)
    print(f"  {sp['folder']:20} {len(l)}/3 {left.lower():10} {len(r)}/3 {right.lower():10}{note}")
    return {"id": sp["folder"], "left": left, "right": right,
            "leftSvg": icon(sp["left_icon"]), "rightSvg": icon(sp["right_icon"]), "sounds": {"l": l, "r": r}}


def page(template, font, title, specs):
    # json.dumps escapes "<" and ">" only if asked; keep "</script>" out of the inline data
    data = json.dumps(specs).replace("</", "<\\/")
    return template.replace("__TITLE__", title).replace("__FONT__", font).replace("__SPECTRUMS__", data)


def main():
    template = (HERE / "slide.html").read_text()
    font = base64.b64encode(FONT.read_bytes()).decode()
    print("Spectrums:")
    specs = [(sp, spectrum(sp)) for sp in json.loads((HERE / "spectrums.json").read_text())]
    # The deck: every spectrum, one after the other, like presentation slides
    deck = ROOT / "Sonic Spectrums.html"
    deck.write_text(page(template, font, "Sonic Spectrums", [d for _, d in specs]))
    print(f"Deck:  {deck.name}")
    # Each spectrum on its own too, in its folder
    for sp, d in specs:
        (ROOT / sp["folder"] / f"Sonic Spectrums - {sp['left']} to {sp['right']}.html").write_text(
            page(template, font, f"Sonic Spectrums: {sp['left']} to {sp['right']}", [d]))
    print("Single slides written to each spectrum's folder.")


if __name__ == "__main__":
    main()
