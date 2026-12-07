import { fade } from "@remotion/transitions/fade";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import React from "react";
import {
  AbsoluteFill,
  Easing,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import type { CalculateMetadataFunction } from "remotion";

// Aesthetic barber reels in the style of the reference account: no text,
// tight framing, rhythm cuts, flash / zoom transitions, a colour grade and
// light film grain. Each reel is described by a JSON file in
// public/footage/reels/<id>.json (made by scripts/build-reels.py).

export const REEL_FPS = 30;
const FADE_FRAMES = 8;

type Zoom = "none" | "in" | "out" | "punch" | "drift";
type Transition = "cut" | "flash" | "zoom" | "blur" | "fade";

export type ReelShot = {
  clip: string; // file in public/footage/barber/ (without .mp4)
  inSec: number;
  outSec: number;
  speed?: number; // 0.5 = slow motion, 1.5 = faster
  zoom?: Zoom;
  focus?: string; // transform-origin, e.g. "50% 40%"
  transition?: Transition; // how this shot comes in
  volume?: number; // natural sound level, 0 = muted
  bw?: boolean; // this shot in black & white
};

export type Grade = {
  brightness: number;
  contrast: number;
  saturate: number;
  warmth: number; // -1 cool … +1 warm
  vignette: number; // 0 … 1
  grain: number; // 0 … 1
};

export type BarberReelProps = {
  reel: string;
  shots?: ReelShot[];
  grade?: Grade;
};

const shotFrames = (s: ReelShot) =>
  Math.max(1, Math.round(((s.outSec - s.inSec) / (s.speed ?? 1)) * REEL_FPS));

export const loadReel: CalculateMetadataFunction<BarberReelProps> = async ({
  props,
}) => {
  const data = await fetch(staticFile(`footage/reels/${props.reel}.json`)).then(
    (r) => r.json(),
  );
  const shots: ReelShot[] = data.shots;
  const frames = shots.reduce((sum, s) => sum + shotFrames(s), 0);
  const overlaps =
    shots.filter((s, i) => i > 0 && s.transition === "fade").length *
    FADE_FRAMES;
  return {
    props: { ...props, shots, grade: data.grade },
    durationInFrames: frames - overlaps,
  };
};

const Shot: React.FC<{ shot: ReelShot; grade: Grade }> = ({ shot, grade }) => {
  const frame = useCurrentFrame();
  const frames = shotFrames(shot);
  const p = Math.min(1, frame / Math.max(1, frames - 1));
  const ease = Easing.inOut(Easing.quad)(p);

  let scale = 1;
  let tx = 0;
  if (shot.zoom === "in") scale = 1 + 0.12 * ease;
  if (shot.zoom === "out") scale = 1.12 - 0.12 * ease;
  if (shot.zoom === "punch") scale = 1.22;
  if (shot.zoom === "drift") {
    scale = 1.08;
    tx = interpolate(ease, [0, 1], [-18, 18]);
  }

  // Transition into this shot (first few frames).
  let flash = 0;
  let blur = 0;
  if (shot.transition === "flash") {
    flash = interpolate(frame, [0, 7], [0.95, 0], {
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.quad),
    });
  }
  if (shot.transition === "zoom") {
    scale *= interpolate(frame, [0, 7], [1.3, 1], {
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });
    blur = interpolate(frame, [0, 6], [10, 0], { extrapolateRight: "clamp" });
  }
  if (shot.transition === "blur") {
    blur = interpolate(frame, [0, 8], [16, 0], {
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.quad),
    });
  }

  const sat = shot.bw ? 0 : grade.saturate;
  const warm = grade.warmth;
  // A neutral grade leaves the footage's own colour untouched (no filter).
  const neutral =
    grade.brightness === 1 && grade.contrast === 1 && sat === 1 && warm === 0;
  const filter =
    [
      neutral ? "" : `brightness(${grade.brightness})`,
      neutral ? "" : `contrast(${grade.contrast})`,
      neutral ? "" : `saturate(${sat})`,
      neutral
        ? ""
        : warm > 0
          ? `sepia(${0.18 * warm})`
          : `hue-rotate(${warm * 8}deg)`,
      blur > 0 ? `blur(${blur}px)` : "",
    ]
      .join(" ")
      .trim() || "none";

  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ filter }}>
        <OffthreadVideo
          src={staticFile(`footage/barber/${shot.clip}.mp4`)}
          trimBefore={Math.round(shot.inSec * REEL_FPS)}
          playbackRate={shot.speed ?? 1}
          volume={shot.volume ?? 0}
          muted={!shot.volume}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `translateX(${tx}px) scale(${scale})`,
            transformOrigin: shot.focus ?? "50% 40%",
          }}
        />
      </AbsoluteFill>
      {warm < 0 ? (
        <AbsoluteFill
          style={{
            backgroundColor: "rgb(90,130,200)",
            mixBlendMode: "soft-light",
            opacity: -warm * 0.25,
          }}
        />
      ) : null}
      {flash > 0 ? (
        <AbsoluteFill style={{ backgroundColor: "#fff", opacity: flash }} />
      ) : null}
    </AbsoluteFill>
  );
};

// Film grain: an inline SVG noise layer whose pattern changes every 2 frames,
// very light.
const Grain: React.FC<{ amount: number }> = ({ amount }) => {
  const frame = useCurrentFrame();
  if (amount <= 0) return null;
  const seed = Math.floor(frame / 2) % 60;
  return (
    <AbsoluteFill
      style={{
        mixBlendMode: "overlay",
        opacity: 0.22 * amount,
        pointerEvents: "none",
      }}
    >
      <svg width="100%" height="100%">
        <filter id={`grain${seed}`}>
          <feTurbulence
            type="fractalNoise"
            baseFrequency="0.9"
            numOctaves={2}
            seed={seed}
          />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#grain${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

const Vignette: React.FC<{ amount: number }> = ({ amount }) =>
  amount > 0 ? (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,${0.55 * amount}) 100%)`,
        pointerEvents: "none",
      }}
    />
  ) : null;

const DEFAULT_GRADE: Grade = {
  brightness: 1,
  contrast: 1,
  saturate: 1,
  warmth: 0,
  vignette: 0,
  grain: 0,
};

export const BarberReel: React.FC<BarberReelProps> = ({ shots, grade }) => {
  const g = grade ?? DEFAULT_GRADE;
  if (!shots?.length) return <AbsoluteFill style={{ background: "#000" }} />;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <TransitionSeries>
        {shots.flatMap((s, i) => {
          const items: React.ReactNode[] = [];
          if (i > 0 && s.transition === "fade") {
            items.push(
              <TransitionSeries.Transition
                key={`t${i}`}
                presentation={fade()}
                timing={linearTiming({ durationInFrames: FADE_FRAMES })}
              />,
            );
          }
          items.push(
            <TransitionSeries.Sequence
              key={`s${i}`}
              durationInFrames={shotFrames(s)}
            >
              <Shot shot={s} grade={g} />
            </TransitionSeries.Sequence>,
          );
          return items;
        })}
      </TransitionSeries>
      <Vignette amount={g.vignette} />
      <Grain amount={g.grain} />
    </AbsoluteFill>
  );
};
