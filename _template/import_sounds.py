#!/usr/bin/env python3
"""Build the sounds added or removed in the deck (in a browser) into the files.

1. Open the deck with "#export-sounds" at the end of its address. The browser downloads
   "Sonic Spectrums sounds.json" to Downloads.
2. Run:  python3 "_template/import_sounds.py"        (uses the newest one in Downloads)
         python3 "_template/import_sounds.py" FILE   (or a given file)

Each sound goes to <Spectrum>/sounds/<side>/ as "1 Name.mp3", "2 …", "3 …" (its slot on the slide).
A sound that is replaced or removed is moved to <Spectrum>/sounds/_removed/, never deleted.
Then the deck and the single-spectrum files are rebuilt.
"""
import base64, functools, json, re, shutil, subprocess, sys, time
from pathlib import Path

print = functools.partial(print, flush=True)
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AUDIO = (".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".aif", ".aiff")
EXT = {"audio/mpeg": ".mp3", "audio/mp3": ".mp3", "audio/mp4": ".m4a", "audio/x-m4a": ".m4a", "audio/aac": ".aac",
       "audio/wav": ".wav", "audio/x-wav": ".wav", "audio/wave": ".wav", "audio/flac": ".flac", "audio/x-flac": ".flac",
       "audio/ogg": ".ogg", "audio/aiff": ".aiff", "audio/x-aiff": ".aiff"}


def clean(name):
    stem = Path(name).stem if Path(name).suffix.lower() in AUDIO else name
    stem = re.sub(r"^\d+\s*[-_.)]?\s*", "", stem)
    return re.sub(r'[/\\:*?"<>|]', "-", stem).strip() or "Sound"


def current(folder):
    files = sorted((f for f in folder.glob("*") if f.is_file() and f.suffix.lower() in AUDIO), key=lambda f: f.name.lower())
    return files[:3] + [None] * (3 - len(files[:3])), files[3:]


def set_aside(f, spectrum_dir):
    bin_ = spectrum_dir / "sounds" / "_removed"
    bin_.mkdir(parents=True, exist_ok=True)
    dest = bin_ / f.name
    if dest.exists():
        dest = bin_ / f"{f.stem} ({time.strftime('%Y%m%d-%H%M%S')}){f.suffix}"
    shutil.move(str(f), str(dest))


def main():
    if len(sys.argv) > 1:
        src = Path(sys.argv[1]).expanduser()
    else:
        found = sorted((Path.home() / "Downloads").glob("Sonic Spectrums sounds*.json"), key=lambda f: f.stat().st_mtime)
        if not found:
            sys.exit('No "Sonic Spectrums sounds.json" in Downloads. Open the deck with #export-sounds first.')
        src = found[-1]
    data = json.loads(src.read_text())
    if data.get("format") != "sonic-spectrums-sounds":
        sys.exit(f"{src.name} isn't a Sonic Spectrums sounds file.")
    print(f"From {src}  ({len(data['slots'])} changes)")

    by_folder = {}
    for item in data["slots"]:
        spectrum_dir = ROOT / item["spectrum"]
        if not spectrum_dir.is_dir():
            print(f"  skipped: no folder for {item['spectrum']}")
            continue
        by_folder.setdefault((spectrum_dir, item["sideName"].lower()), []).append(item)

    for (spectrum_dir, side), items in sorted(by_folder.items(), key=lambda kv: (kv[0][0].name, kv[0][1])):
        folder = spectrum_dir / "sounds" / side
        folder.mkdir(parents=True, exist_ok=True)
        slots, extra = current(folder)
        new = list(slots)
        for item in sorted(items, key=lambda i: int(i["slot"])):
            k = int(item["slot"]) - 1
            if not 0 <= k < 3:
                continue
            old = slots[k]
            if item.get("removed"):
                new[k] = None
                print(f"  {spectrum_dir.name} / {side} {k + 1}: removed" + (f" {old.name}" if old else ""))
                if old:
                    set_aside(old, spectrum_dir)
                continue
            if not item.get("data"):
                print(f"  {spectrum_dir.name} / {side} {k + 1}: no sound data, skipped")
                continue
            head, b64 = item["data"].split(",", 1)
            raw = base64.b64decode(b64)
            if old and old.read_bytes() == raw:   # already in the folder
                continue
            mime = head[5:].split(";")[0]
            ext = Path(item["name"]).suffix.lower()
            ext = ext if ext in AUDIO else EXT.get(mime, ".mp3")
            tmp = folder / f".incoming-{k}{ext}"
            tmp.write_bytes(raw)
            if old:
                set_aside(old, spectrum_dir)
            new[k] = (tmp, clean(item["name"]))
            print(f"  {spectrum_dir.name} / {side} {k + 1}: {clean(item['name'])}" + (f"  (replaces {old.name})" if old else ""))
        for k, entry in enumerate(new):   # write the slots back as "1 Name", "2 Name", "3 Name"
            if entry is None:
                continue
            f, name = entry if isinstance(entry, tuple) else (entry, clean(entry.name))
            target = folder / f"{k + 1} {name}{f.suffix.lower()}"
            if f != target:
                f.rename(target)
        for f in extra:
            print(f"  note: {f.relative_to(ROOT)} is a 4th file and isn't used")

    subprocess.run([sys.executable, str(HERE / "build.py")], check=True)


if __name__ == "__main__":
    main()
