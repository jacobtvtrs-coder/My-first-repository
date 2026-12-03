"""Writes the shot lists for the barber reels: public/footage/reels/<id>.json.

Each reel is deliberately different (structure, footage, order, length,
pace, transitions, colour grade) so Instagram trial reels don't treat them
as the same video. Style follows the reference account: no text, tight
framing, rhythm cuts, the finished cut as a hook, flash / zoom transitions.

Shots: (clip, in, out, options)  - clip is the start of a file name in
public/footage/barber/ (e.g. "IMG_3312"; add ".1KR_" etc. when a name repeats).
Options: zoom (none|in|out|punch|drift), t (cut|flash|zoom|blur|fade),
speed, vol (natural sound level), bw (black & white).

Usage: python3 scripts/build-reels.py [reel ids...]
"""

import glob
import json
import os
import sys

OUT = "public/footage/reels"

CLIENT_B_FOCUS = "50% 38%"

REELS = {
    # 1. His signature format: finished cut as the hook -> flash -> the whole
    #    process in quick rhythm cuts -> reveal from several angles.
    "reel1-result-first": {
        "grade": dict(brightness=1.03, contrast=1.06, saturate=1.05, warmth=0.15, vignette=0.25, grain=0.3),
        "shots": [
            ("IMG_3312", 1.00, 2.30, dict(zoom="in", vol=0.3)),
            ("IMG_3275", 0.30, 1.50, dict(t="flash", vol=0.3)),
            ("IMG_3277", 0.20, 1.60, dict(vol=0.6)),
            ("IMG_3278", 1.00, 2.40, dict(vol=0.6)),
            ("IMG_3300", 0.50, 1.90, dict(t="zoom", vol=0.8)),
            ("IMG_3302", 0.00, 1.20, dict(vol=0.8)),
            ("IMG_3303", 1.50, 2.70, dict(vol=0.8)),
            ("IMG_3304", 0.50, 1.70, dict(vol=0.8)),
            ("IMG_3303", 5.00, 5.90, dict(zoom="punch", vol=0.8)),
            ("IMG_3322", 1.00, 2.30, dict(vol=0.5)),
            ("IMG_3318", 0.50, 3.50, dict(t="flash", zoom="in", vol=0.3)),
            ("IMG_3313", 0.50, 2.00, dict(vol=0.3)),
            ("IMG_3324", 1.00, 3.00, dict(zoom="out", vol=0.3)),
        ],
    },
    # 3. ASMR: slower, longer close-ups with the real sounds, soft fades,
    #    moody cool grade, opens on the tool tray.
    "reel3-asmr": {
        "grade": dict(brightness=0.93, contrast=1.15, saturate=0.8, warmth=-0.35, vignette=0.6, grain=0.5),
        "shots": [
            ("IMG_3337", 0.00, 3.00, dict(zoom="drift", vol=0.6)),
            ("IMG_3277", 0.30, 2.10, dict(t="fade", vol=0.9)),
            ("IMG_3279", 2.00, 5.00, dict(t="fade", zoom="in", vol=0.6)),
            ("IMG_3300", 0.50, 3.50, dict(t="blur", zoom="in", vol=1.0)),
            ("IMG_3304", 0.30, 3.00, dict(vol=1.0)),
            ("IMG_3303", 0.50, 3.00, dict(zoom="in", vol=1.0)),
            ("IMG_3322", 0.50, 3.00, dict(t="fade", vol=0.6)),
            ("IMG_3318", 3.00, 6.60, dict(t="fade", speed=0.8, zoom="out", vol=0.0)),
        ],
    },
    # 4. Result loop: only the finished cut, dreamy slow motion, warm film
    #    look; the last shot leads back into the first so it replays smoothly.
    "reel4-loop": {
        "grade": dict(brightness=1.0, contrast=1.05, saturate=0.9, warmth=0.5, vignette=0.4, grain=0.6),
        "shots": [
            ("IMG_3313", 0.30, 1.70, dict(zoom="in", speed=0.8)),
            ("IMG_3318", 1.00, 2.40, dict(zoom="drift", speed=0.8)),
            ("IMG_3324", 0.50, 1.90, dict(zoom="out", speed=0.8)),
            ("A9C12", 8.30, 10.10, dict(zoom="in", speed=0.8)),
            ("IMG_3312", 0.30, 1.70, dict(zoom="drift", speed=0.8)),
            ("IMG_3320", 2.60, 4.30, dict(zoom="out", speed=0.8)),
        ],
    },
}


def resolve(prefix):
    files = sorted(glob.glob(f"public/footage/barber/{prefix}*.mp4"))
    if not files:
        raise SystemExit(f"no converted clip for {prefix}")
    if len(files) > 1 and "." not in prefix:
        raise SystemExit(f"{prefix} matches {len(files)} files: add part of the Drive id")
    return os.path.basename(files[0])[:-4]


def main():
    os.makedirs(OUT, exist_ok=True)
    ids = sys.argv[1:] or list(REELS)
    for rid in ids:
        spec = REELS[rid]
        shots = []
        for clip, a, b, o in spec["shots"]:
            s = {"clip": resolve(clip), "inSec": a, "outSec": b,
                 "zoom": o.get("zoom", "none"), "transition": o.get("t", "cut"),
                 "speed": o.get("speed", 1), "volume": o.get("vol", 0),
                 "focus": o.get("focus", CLIENT_B_FOCUS)}
            if o.get("bw"):
                s["bw"] = True
            shots.append(s)
        json.dump({"shots": shots, "grade": spec["grade"]}, open(f"{OUT}/{rid}.json", "w"), indent=1)
        secs = sum((s["outSec"] - s["inSec"]) / s["speed"] for s in shots)
        secs -= sum(8 / 30 for i, s in enumerate(shots) if i and s["transition"] == "fade")
        print(f"{rid}: {len(shots)} shots, {secs:.1f}s")


if __name__ == "__main__":
    main()
