---
name: "nougen-gta"
version: "1.0.0"
description: "Signal-red vertical video system for the NouGen GTA Nuke clip pipeline: a 1080x1920 canvas split into a 640px facecam band and a 1280px gameplay field on a #FF2419 divider, with a locked gasp flash-zoom beat."
colors: {"--bg": "#080c0c", "--panel": "#121718", "--panel-solid": "#121718", "--panel-2": "#1c2324", "--panel-hover": "#273031", "--line": "#313a3b", "--line-glow": "#4a5556", "--text": "#f7f0ef", "--muted": "#aba2a1", "--accent": "#ff8e7c", "--accent-2": "#ffb3a6", "--accent-purple": "#baa6ff", "--accent-green": "#73d083", "--accent-cyan": "#3ac9f3", "--danger": "#ff6fae", "--warn": "#ffd27d", "--focus": "#ff8e7c", "--control-ink": "#080c0c", "--signal-red": "#FF2419"}
---

# nougen-gta

## referenceWorld

9:16 short-form clips built by the nougengta pipeline (kenji builder, UDCT templates), burned-in captions, streamer nameplate, facecam over gameplay.

## antiPatterns

Reject stretched or distorted streamers, gameplay bleeding into the facecam band, black padding, generated background extensions, borrowed crop coordinates, and any claim of success from an FFmpeg exit code alone. No pipeline language in titles.

## materiality

Near-black teal-tinted ground (#080c0c -> #121718 -> #1c2324) with one hard Signal Red (#FF2419) divider at y=640 and a lifted coral accent (#ff8e7c) for on-ground UI and captions.

## density

Fixed 1080x1920 frame, facecam band 1080x640 at y=0, gameplay 1080x1280 at y=640. Captions and nameplate sit on top of composition, applied last.

## motionGrammar

Gasp beat: at the peak open-mouth frame, flash-zoom the facecam to full frame for 0.5 to 1.0 s, optional micro freeze or brief slow-mo into the punch-in, then snap back to the contract layout. 30 fps.

## interactionPhysics

Not interactive. Output is a rendered clip; verification is by extracted-frame inspection, never exit status.

## informationHierarchy

1 facecam face, 2 gameplay payoff, 3 title (named person + what they did + stakes), 4 captions, 5 streamer nameplate centered at x=540.

## responsiveBehavior

Single fixed canvas 1080x1920 at 30 fps, loudness I=-16 TP=-1.5 LRA=11. The v10-blur no-cam variant has no facecam band and no gasp zoom.

## Accessibility

Warm white ink (#f7f0ef) on #080c0c exceeds AAA. Burned-in captions are required; creator captions are kept, never doubled. Signal Red is a structural divider, not a text color.

## brandVoice

Titles follow [named person] + [what they did] + [stakes]. No name, no post. Banned: pipeline language (sound, spike, detector, found), spoilers, unverified actor names.

## iconography

No icon set. One structural mark: the full-width Signal Red divider with the streamer nameplate centered on it.

## dataViz

Not applicable to the output. Build logs report measured facecam boxes from source frames, never manifest-trusted values.

## stateGrammar

Beats: setup, escalation, payoff, exit. Build states: verified-in-frame true or false; ready_to_post defaults false; never auto-publish through an API.

## provenance

Derived read-only from nougengta templates/gtanuke.udct.json and specs/facecam-composition-contract-v1-20261212.md (Dave, locked 2026-12-12). Accent and ramp synthesized from #FF2419 by tools/nd.py synth, not hand-picked. Grounds and accent are inferred; the divider red, canvas, bands, and timings are source facts.
