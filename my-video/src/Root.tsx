import { Composition, Folder } from "remotion";
import { HelloWorld } from "./HelloWorld";
import { Logo } from "./HelloWorld/Logo";
import { Title } from "./HelloWorld/Title";
import { Cuts, cutsDuration, defaultShots } from "./Cuts";
import { BarberCuts, barberCutsDuration } from "./BarberCuts";
import { ClipEdit, CLIP_EDIT_FRAMES } from "./ClipEdit";
import { VlogEdit, loadVlogEdit } from "./VlogEdit";
import { BarberReel, loadReel } from "./BarberReel";

// Instagram reels made from the "Barber videos" Drive folder.
const REELS = [
  "reel1-result-first",
  "reel2-curls",
  "reel3-asmr",
  "reel4-loop",
  "reel5-bw-to-color",
  "reel6-double",
  "reel7-strobe",
  "mateo1-side-part",
  "mateo2-back-design",
  "mateo3-mirror-reveal",
  "mateo4-result-tour",
  "mateo5-story-long",
  "mateo6-session-long",
];

// Each <Composition> is an entry in the sidebar!

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Folder name="Elements">
        <Composition
          id="Logo"
          component={Logo}
          durationInFrames={150}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={{
            logoColor1: "#91EAE4",
            logoColor2: "#86A8E7",
          }}
        />
        <Composition
          id="Title"
          component={Title}
          durationInFrames={115}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={{
            titleText: "Welcome to Remotion",
            titleColor: "#000000",
          }}
        />
      </Folder>
      <Composition
        // You can take the "id" to render a video:
        // bunx remotion render HelloWorld
        id="HelloWorld"
        component={HelloWorld}
        durationInFrames={150}
        fps={30}
        width={1920}
        height={1080}
        // You can override these props for each render:
        // https://www.remotion.dev/docs/parametrized-rendering
        defaultProps={{
          titleText: "Welcome to Remotion",
          titleColor: "#000000",
        }}
      />
      <Composition
        // Vertical 9:16 video made only of hard cuts.
        // Render it with: npx remotion render Cuts
        id="Cuts"
        component={Cuts}
        durationInFrames={cutsDuration(defaultShots)}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ shots: defaultShots }}
      />
      <Composition
        // Before/after hard-cut barber edit. Needs the footage downloaded first:
        // scripts/fetch-footage.sh, then: npx remotion render BarberCuts
        id="BarberCuts"
        component={BarberCuts}
        durationInFrames={barberCutsDuration}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          // AFTER shots: footage 58s-62.2s converted from the phone's HDR the
          // same way as the BEFORE clips, so all shots share one color grade.
          footage: "footage/after-sdr.mp4",
          // Before shots come from a cleaned copy of footage 4s-8s with the
          // neck strip removed (scripts/remove-neck-strip.py).
          beforeFootage: "footage/before-clean.mp4",
          beforeStartSec: 0,
          // Last three BEFORE shots (23, 25, 27) use moments where the client
          // moves his head (footage 16.9s, 0.3s and 3.55s, strip removed),
          // joined into one clip, so they don't look like still photos.
          lateBeforeFootage: "footage/before-clean-late.mp4",
          lateBeforeFromShot: 23,
          afterStartSec: 0,
          song: "footage/reference-audio.m4a",
          songVolume: 1,
          // The HDR conversion already gives the darker, natural look, so no
          // extra grading is applied here.
          brightness: 1,
          contrast: 1,
        }}
      />
      <Composition
        // Beat-synced cut of the second haircut clip, with the song from the
        // audio-source recording. Files come from scripts/fetch-footage.sh;
        // see scripts/README-clip-edit.md for how they are prepared.
        id="ClipEdit"
        component={ClipEdit}
        durationInFrames={CLIP_EDIT_FRAMES}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          clip: "footage/clip2-sdr.mp4",
          song: "footage/clip2-song.m4a",
        }}
      />
      <Composition
        // Barbershop conversation edit with subtitles. Shot list, subtitles
        // and length come from public/footage/vlog/edit.json (not in git).
        id="VlogEdit"
        component={VlogEdit}
        durationInFrames={30}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ segments: [], captions: {} }}
        calculateMetadata={loadVlogEdit}
      />
      {REELS.map((id) => (
        <Composition
          key={id}
          id={id}
          component={BarberReel}
          durationInFrames={30}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={{ reel: id }}
          calculateMetadata={loadReel}
        />
      ))}
    </>
  );
};
