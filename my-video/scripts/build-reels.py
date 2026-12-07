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

# No colour change at all (the reel engine then applies no filter).
NEUTRAL = dict(brightness=1, contrast=1, saturate=1, warmth=0, vignette=0, grain=0)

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
    # 2. Client A curl transformation: side-profile hook -> flat "before" ->
    #    finger styling -> spray -> finished curls. Clean, bright, slightly cool.
    "reel2-curls": {
        "grade": dict(brightness=1.04, contrast=1.04, saturate=0.95, warmth=-0.1, vignette=0.15, grain=0.25),
        "focus": "50% 33%",
        "shots": [
            ("IMG_3257", 0.30, 1.60, dict(zoom="in", vol=0.2)),
            ("IMG_3255.1o1P", 0.50, 2.00, dict(t="flash", vol=0.3)),
            ("IMG_3252", 1.00, 2.20, dict(vol=0.3)),
            ("IMG_3255.1o1P", 7.00, 8.40, dict(t="zoom", vol=0.5)),
            ("IMG_3255.1JR5", 1.00, 2.30, dict(vol=0.5)),
            ("IMG_3255.1Oxv", 0.50, 1.70, dict(zoom="punch", vol=0.5)),
            ("IMG_3255.1JR5", 6.00, 7.30, dict(vol=0.5)),
            ("IMG_3256.1c_-", 9.00, 10.40, dict(vol=0.5)),
            ("IMG_3256.1OHV", 13.00, 14.40, dict(t="zoom", vol=0.5)),
            ("IMG_3256.1vNp", 6.50, 8.50, dict(t="flash", zoom="in", vol=0.2)),
            ("IMG_3256.1bkt", 0.00, 1.50, dict(vol=0.2)),
            ("IMG_3257", 2.00, 4.30, dict(zoom="out", vol=0.2)),
        ],
    },
    # 5. Black & white process in fast cuts with zoom transitions, popping
    #    into colour on the reveal. Punchy, high contrast.
    "reel5-bw-to-color": {
        "grade": dict(brightness=1.0, contrast=1.12, saturate=1.1, warmth=0.1, vignette=0.35, grain=0.45),
        "shots": [
            ("IMG_3276", 1.00, 2.00, dict(bw=True, vol=0.3)),
            ("IMG_3298", 1.00, 1.90, dict(bw=True, t="zoom", vol=0.7)),
            ("IMG_3307", 2.00, 2.90, dict(bw=True, vol=0.7)),
            ("IMG_3298", 16.00, 16.90, dict(bw=True, t="zoom", vol=0.7)),
            ("IMG_3300", 3.00, 3.80, dict(bw=True, vol=0.7)),
            ("IMG_3307", 9.00, 9.80, dict(bw=True, t="zoom", vol=0.7)),
            ("IMG_3303", 3.00, 3.80, dict(bw=True, zoom="punch", vol=0.7)),
            ("IMG_3279", 5.00, 5.90, dict(bw=True, t="zoom", vol=0.6)),
            ("IMG_3322", 4.00, 5.00, dict(bw=True, vol=0.5)),
            ("IMG_3318", 4.00, 7.00, dict(t="flash", zoom="in", vol=0.2)),
            ("IMG_3324", 2.00, 4.00, dict(vol=0.2)),
            ("A9C12", 9.00, 12.00, dict(zoom="out", vol=0.0)),
        ],
    },
    # 6. Double feature: both clients intercut, fast, warm and bright.
    "reel6-double": {
        "grade": dict(brightness=1.05, contrast=1.0, saturate=1.0, warmth=0.25, vignette=0.2, grain=0.2),
        "shots": [
            ("IMG_3256.1vNp", 7.00, 7.90, dict(zoom="punch", focus="50% 33%", vol=0.2)),
            ("IMG_3312", 2.50, 3.40, dict(zoom="punch", vol=0.2)),
            ("IMG_3255.1o1P", 1.00, 1.80, dict(t="flash", focus="50% 33%", vol=0.3)),
            ("IMG_3276", 1.00, 1.80, dict(vol=0.3)),
            ("IMG_3255.1JR5", 2.00, 2.80, dict(focus="50% 33%", vol=0.5)),
            ("IMG_3298", 3.00, 3.80, dict(vol=0.6)),
            ("IMG_3255.1Oxv", 2.00, 2.80, dict(focus="50% 33%", vol=0.5)),
            ("IMG_3307", 12.00, 12.80, dict(vol=0.6)),
            ("IMG_3256.1OHV", 14.00, 14.80, dict(focus="50% 33%", vol=0.5)),
            ("IMG_3278", 2.50, 3.30, dict(vol=0.6)),
            ("IMG_3257", 0.50, 2.30, dict(t="flash", zoom="in", focus="50% 33%", vol=0.2)),
            ("IMG_3313", 1.00, 2.80, dict(zoom="in", vol=0.2)),
            ("IMG_3256.1bkt", 0.00, 1.50, dict(focus="50% 33%", vol=0.2)),
            ("IMG_3318", 6.00, 8.00, dict(zoom="out", vol=0.2)),
        ],
    },
    # 7. Before / after strobe (Client A, front view): alternating after and
    #    before, fast at first and slowing down, ending on a held "after".
    #    Built below from the strobe timing.
    "reel7-strobe": {
        "grade": dict(brightness=1.03, contrast=1.08, saturate=1.0, warmth=0.0, vignette=0.3, grain=0.3),
        "strobe": dict(after=("IMG_3256.1OWy", 0.3), before=("IMG_3255.1o1P", 0.3), focus="50% 33%"),
    },
    # ---- Mateo client (the "Mateo barber" folder). No colour grade at all:
    # the footage keeps exactly the colour it has. Hook first, zoom-ins.
    # M1. Side part summary, like the reference: finished side as the hook,
    #     then the whole process in quick cuts, back to the result.
    "mateo1-side-part": {
        "grade": NEUTRAL,
        "shots": [
            ("IMG_3383", 16.00, 18.50, dict(zoom="in", vol=0.3)),
            ("IMG_3378_w0", 0.50, 2.00, dict(t="flash", vol=0.4)),
            ("IMG_3378_w0", 4.00, 5.20, dict(vol=0.6)),
            ("IMG_3378_w0", 15.50, 16.70, dict(vol=0.6)),
            ("IMG_3378_w0", 21.00, 22.20, dict(zoom="in", vol=0.6)),
            ("IMG_3378_w0", 37.50, 38.70, dict(vol=0.6)),
            ("IMG_3379", 10.00, 11.40, dict(zoom="in", vol=0.6)),
            ("IMG_3379", 36.00, 37.30, dict(vol=0.6)),
            ("IMG_3379", 44.00, 45.20, dict(zoom="punch", vol=0.6)),
            ("IMG_3378_w0", 94.50, 96.00, dict(vol=0.6)),
            ("IMG_3383", 11.00, 12.40, dict(vol=0.6)),
            ("IMG_3375", 4.50, 6.00, dict(zoom="in", vol=0.6)),
            ("IMG_3375", 11.50, 14.50, dict(t="flash", zoom="out", vol=0.3)),
        ],
    },
    # M2. Back design: finished neck design as the hook -> plain back ->
    #     design being drawn -> final design.
    "mateo2-back-design": {
        "grade": NEUTRAL,
        "shots": [
            ("IMG_3381", 0.30, 2.80, dict(zoom="in", vol=0.3)),
            ("IMG_4915_w0", 1.00, 2.50, dict(t="flash", vol=0.4)),
            ("IMG_4915_w85", 5.00, 6.30, dict(vol=0.6)),
            ("IMG_4915_w115", 5.00, 6.20, dict(vol=0.6)),
            ("IMG_4915_w115", 25.00, 26.20, dict(zoom="punch", vol=0.6)),
            ("IMG_4915_w170", 5.50, 6.70, dict(vol=0.6)),
            ("IMG_4915_w170", 15.00, 16.30, dict(zoom="in", vol=0.6)),
            ("IMG_4915_w170", 25.00, 26.20, dict(vol=0.6)),
            ("IMG_3381", 15.00, 16.20, dict(vol=0.6)),
            ("IMG_4915_w290", 10.00, 11.50, dict(zoom="punch", vol=0.6)),
            ("IMG_3381", 40.00, 41.30, dict(vol=0.6)),
            ("IMG_3381", 63.00, 65.50, dict(t="flash", zoom="out", vol=0.3)),
        ],
    },
    # M3. Mirror reaction as the hook -> fast process -> the full reveal with
    #     their real voices ("T'es prêt ?" ... "Impeccable").
    "mateo3-mirror-reveal": {
        "grade": NEUTRAL,
        "shots": [
            ("IMG_3386", 19.00, 23.00, dict(zoom="in", vol=1.0)),
            ("IMG_3378_w0", 0.50, 1.70, dict(t="flash", vol=0.4)),
            ("IMG_3378_w0", 8.30, 9.10, dict(vol=0.5)),
            ("IMG_3379", 20.00, 20.80, dict(vol=0.5)),
            ("IMG_3378_w0", 66.30, 67.10, dict(vol=0.5)),
            ("IMG_3379", 50.00, 50.80, dict(zoom="punch", vol=0.5)),
            ("IMG_4915_w170", 15.00, 15.80, dict(vol=0.5)),
            ("IMG_3383", 12.00, 12.80, dict(vol=0.5)),
            ("IMG_3385", 9.00, 9.80, dict(vol=0.5)),
            ("IMG_3384", 72.00, 72.80, dict(vol=0.5)),
            ("IMG_3386", 13.60, 17.20, dict(t="flash", vol=1.0)),
            ("IMG_3386", 23.00, 32.50, dict(zoom="in", vol=1.0)),
        ],
    },
    # M4. Result tour: the finished cut from every angle, slow push-ins.
    "mateo4-result-tour": {
        "grade": NEUTRAL,
        "shots": [
            ("IMG_3384", 71.00, 74.00, dict(zoom="in", vol=0.3)),
            ("IMG_3385", 9.00, 12.00, dict(t="flash", vol=0.4)),
            ("IMG_3375", 0.30, 2.30, dict(zoom="drift", vol=0.3)),
            ("IMG_3381", 0.50, 2.50, dict(zoom="in", vol=0.3)),
            ("IMG_3383", 16.00, 18.00, dict(zoom="punch", vol=0.3)),
            ("IMG_3386", 9.00, 11.50, dict(zoom="in", vol=0.3)),
            ("IMG_3375", 11.50, 14.50, dict(t="flash", zoom="out", vol=0.3)),
        ],
    },
    # L1. Longer, story-style (natural sound, real banter, fast-forwarded
    #     process, punch zooms on the funny bits), reaction as the hook.
    "mateo5-story-long": {
        "grade": NEUTRAL,
        "shots": [
            ("IMG_3386", 19.00, 23.00, dict(zoom="in", vol=1.0)),
            ("IMG_3378_w0", 0.00, 3.00, dict(t="flash", vol=0.6)),
            ("IMG_3378_w0", 46.00, 47.40, dict(zoom="punch", vol=1.0)),
            ("IMG_3378_w0", 55.40, 61.40, dict(zoom="in", vol=1.0)),
            ("IMG_3378_w0", 4.00, 8.00, dict(speed=2, vol=0)),
            ("IMG_3378_w0", 14.00, 20.00, dict(speed=2, vol=0)),
            ("IMG_3379", 8.00, 16.00, dict(speed=2, vol=0)),
            ("IMG_3379", 34.00, 44.00, dict(speed=2, zoom="in", vol=0)),
            ("IMG_3378_w255", 5.50, 9.00, dict(zoom="punch", vol=1.0)),
            ("IMG_3378_w295", 5.00, 11.00, dict(speed=2, vol=0)),
            ("IMG_3375", 4.00, 14.60, dict(zoom="in", vol=1.0)),
            ("IMG_4915_w170", 5.00, 20.00, dict(t="flash", speed=3, vol=0)),
            ("IMG_3381", 0.30, 3.00, dict(zoom="in", vol=0.4)),
            ("IMG_3385", 4.50, 12.50, dict(vol=1.0)),
            ("IMG_3386", 13.60, 19.00, dict(t="flash", vol=1.0)),
            ("IMG_3386", 19.00, 23.00, dict(zoom="punch", vol=1.0)),
            ("IMG_3386", 23.00, 32.50, dict(zoom="in", vol=1.0)),
            ("IMG_3384", 71.00, 75.50, dict(zoom="out", vol=0.4)),
        ],
    },
    # L2. Longer, chronological with the real sounds; back design as the
    #     hook, ends on the front view and "Impeccable".
    "mateo6-session-long": {
        "grade": NEUTRAL,
        "shots": [
            ("IMG_3381", 0.30, 3.00, dict(zoom="in", vol=0.4)),
            ("IMG_3386", 0.10, 3.10, dict(t="flash", vol=1.0)),
            ("IMG_4915_w0", 1.00, 4.00, dict(vol=0.6)),
            ("IMG_3378_w0", 8.00, 12.00, dict(zoom="in", vol=0.8)),
            ("IMG_3378_w0", 21.00, 24.00, dict(vol=0.8)),
            ("IMG_3379", 8.00, 12.00, dict(zoom="in", vol=0.8)),
            ("IMG_3379", 36.00, 40.00, dict(vol=0.8)),
            ("IMG_3383", 11.00, 14.00, dict(zoom="punch", vol=0.8)),
            ("IMG_4915_w115", 5.00, 9.00, dict(vol=0.8)),
            ("IMG_4915_w170", 15.00, 19.00, dict(zoom="in", vol=0.8)),
            ("IMG_4915_w290", 10.00, 14.00, dict(vol=0.8)),
            ("IMG_3384", 9.00, 13.00, dict(vol=1.0)),
            ("IMG_3384", 24.00, 28.80, dict(zoom="in", vol=1.0)),
            ("IMG_3386", 9.00, 11.00, dict(t="flash", vol=0.6)),
            ("IMG_3386", 28.50, 32.50, dict(zoom="in", vol=1.0)),
            ("IMG_3375", 0.30, 2.50, dict(zoom="drift", vol=0.4)),
            ("IMG_3381", 63.00, 65.50, dict(zoom="out", vol=0.4)),
        ],
    },
}

# Strobe shot lengths in frames at 30fps (same rhythm as the BarberCuts edit).
STROBE = [3] * 10 + [4] * 3 + [5] * 5 + [6, 7, 7, 8, 9, 12, 13, 15, 12, 18, 34]


def strobe_shots(spec):
    played = {"after": 0.0, "before": 0.0}
    shots = []
    for i, f in enumerate(STROBE):
        look = "after" if i % 2 == 0 else "before"
        clip, start = spec[look]
        a = start + played[look]
        played[look] += f / 30
        shots.append((clip, round(a, 4), round(a + f / 30, 4),
                      dict(focus=spec["focus"], zoom="in" if i == len(STROBE) - 1 else "none")))
    return shots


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
        raw = strobe_shots(spec["strobe"]) if "strobe" in spec else spec["shots"]
        for clip, a, b, o in raw:
            s = {"clip": resolve(clip), "inSec": a, "outSec": b,
                 "zoom": o.get("zoom", "none"), "transition": o.get("t", "cut"),
                 "speed": o.get("speed", 1), "volume": o.get("vol", 0),
                 "focus": o.get("focus", spec.get("focus", CLIENT_B_FOCUS))}
            if o.get("bw"):
                s["bw"] = True
            shots.append(s)
        json.dump({"shots": shots, "grade": spec["grade"]}, open(f"{OUT}/{rid}.json", "w"), indent=1)
        secs = sum((s["outSec"] - s["inSec"]) / s["speed"] for s in shots)
        secs -= sum(8 / 30 for i, s in enumerate(shots) if i and s["transition"] == "fade")
        print(f"{rid}: {len(shots)} shots, {secs:.1f}s")


if __name__ == "__main__":
    main()
