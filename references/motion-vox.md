# Vox collage explainers: frame-by-frame motion study

Goal: find out why Vox-style collage explainers feel alive and deliberate, and turn that into parameters the `collage.py` engine can implement for 9:16 videos. This report covers techniques only, not content.

Every number below came from tools in `tools/` run on the downloaded clips. ORB similarity tracking (`motion.py`), phase correlation (`pan.py`), ink-front tracking (`front.py`, `hl.py`), bbox tracking (`bbox.py`, `redbox.py`), per-slot pixel counts (`slots.py`) and ROI completion curves (`progress.py`). Contact sheets come from `sheet.py`. Labels: **[M]** means measured, **[V]** means read from the frames by eye, and **[I]** means inferred.

## Sources (sections only, ≤480p)

Source clips run at 23.976 fps, except `vox_2024`, which runs at 25 fps. Below, "f" means a source frame (about 41.7 ms). To convert to 30 fps, multiply by 1.25.

| id | Title | URL | Section |
|---|---|---|---|
| dr_childlabor | These photos ended child labor in the US (Vox Darkroom) | https://www.youtube.com/watch?v=ddiOJLuu2mo | 40–130 s |
| dr_hindenburg | How the Hindenburg killed an entire industry (Vox Darkroom) | https://www.youtube.com/watch?v=g9bkQ7OiEdQ | 30–120 s |
| mc_native | How the US stole thousands of Native American children (Missing Chapter) | https://www.youtube.com/watch?v=UGqWRyBCHhw | 60–150 s |
| mc_trailer | Missing Chapter: A new series about hidden histories | https://www.youtube.com/watch?v=2IBxAGXhBxk | full |
| ew_repetition | Why we really really really like repetition in music (Earworm) | https://www.youtube.com/watch?v=HzzmqUoQobc | 60–150 s |
| ew_s2 | Earworm is back with Season 2 | https://www.youtube.com/watch?v=JoufCLlY8QE | full |
| vox_streaming | Why the era of cheap streaming is over | https://www.youtube.com/watch?v=ObL2xm5NrCk | 40–130 s |
| vox_2024 | 2024, in 4 minutes | https://www.youtube.com/watch?v=bcGxg3c1HE8 | 20–110 s |

One age-gated video ("Why the Soviets doctored this iconic photo") could not be downloaded, so the Hindenburg episode replaced it.

## Headline findings

1. **Stillness is the default. Motion arrives in short, fast bursts.** Archival stills barely move. One `ew_s2` still pushed in only 0.4 % over 0.7 s **[M]**. The `mc_native` photo pair held at exactly 0 px of motion for about 4.3 s, then accelerated into a truck **[M]**. On `dr_childlabor` the background drift is about 0.9 % of frame height per second **[M]**. The life comes from cuts, annotations and the occasional big move, not from a constant Ken Burns on everything.
2. **Hand-made elements animate on twos.** The highlighter front, the chart line and a document scroll all update every 2nd frame, which is about 12 fps **[M]**. The photo-table truck steps every 2–3 frames, which is about 10 fps **[M]**. The camera pull-back and the timeline pan update every frame **[M]**. The mix of a 24 fps camera and 12 fps "drawn" layers is a large part of the hand-made feel.
3. **No overshoot or bounce anywhere.** None of the measured moves overshoot **[M]**. Settles approach their target asymptotically.
4. **Moves are asymmetric.** Big moves accelerate exponentially, then decay exponentially. Each frame the speed changes by a ratio: ×1.3–1.4 per frame while accelerating, ×0.91 per frame while decelerating **[M]**. Small UI moves use a strong ease-out (cubic or quart) **[M]**.
5. **Labels and annotations start 3–4 frames after the cut, not on it** **[M]**. The cut lands first and the explanation follows about 0.15 s later.
6. **No motion blur on fast pans**, even at 23 % of the frame width per frame **[V]**. There is also no animated grain. Frame-to-frame difference on flat paper areas is ≤0.1 levels **[M]**, though YouTube compression could hide very fine grain **[I]**.
7. **Paper is near-neutral, not cream.** Measured colors: `#e4e4e1` (newsprint, Darkroom), `#ebeae9` (grid paper, Earworm) and `#e4e4e4` (streaming chapter card) **[M]**. Accent colors are flat and few. Darkroom red labels measure `#d1304b` and red arrows `#bb3451`. The Earworm label yellow is `#f9ff09`. The highlighter yellow measures `#c1b61a`, a multiply blend over `#a3958e` paper **[M]**.

## Measured timings

### Entrances and text reveals

| # | Element (clip @ time) | Duration | Easing shape (evidence) | Overshoot | Stagger / hold | Tag |
|---|---|---|---|---|---|---|
| E1 | Red caption label "INDUSTRIAL REVOLUTION / 1760–1840" (dr_childlabor 9.47) | 9–10 f | S-curve opacity with blur→sharp. Completion 0.03, .09, .19, .30, .40, .52, .66, .78, .88, 1.0. No position change. | no | starts 3 f after the hard cut; holds about 3.5 s | M |
| E2 | Name label "LEWIS WICKES HINE / 1874–1940" (dr_childlabor 44.30) | 8 f | Same fade plus de-blur. Completion .03, .13, .19, .36, .55, .72, .82, .91, 1.0. | no | starts 4 f after the cut; the year sits on a smaller second bar | M |
| E3 | Chart line draws left→right (dr_childlabor 1.04) | 14 f | **Linear, on twos.** The front advances +0.114 W every 2 f, 7 steps (one data segment per step). | no | the grid and title are already present at the cut; the line starts 2 f in | M |
| E4 | Red marker arrow on the chart (dr_childlabor 1.58) | 6–7 f | Stroke length grows 24, 51, 116, 233, 417, 724, 849 px. Mostly ease-in, ending abruptly with the arrowhead. | no | starts 2 f after the line finishes | M |
| E5 | Red arrow from the paper margin onto a photo detail (dr_childlabor 18.35) | 7 f | Stroke px 48, 155, 318, 618, 1074, 1454, 1578. Ease-in-out with the peak speed at frames 4–5. | no | starts 3 f after the cut; the shot then holds 2.3 s | M |
| E6 | Quote, word by word (dr_childlabor 65.9 "The dictum, then, of the social worker, is…") | 2–6 f per word | Hard on, no fade (checked at 2 f resolution). The line stays **center-aligned and re-centers as it grows**. | no | speech-locked; the background photo is dimmed to about 50 % | V |
| E7 | Book-title card "SOCIAL PHOTOGRAPHY: / HOW THE CAMERA MAY HELP / (1909)" (dr_childlabor 61.5) | words at f4, f10, f28, f34, f38, f40, f44, f50 | Hard-on per word. Two tiers: bold caps title over smaller light caps. | no | 2–18 f gaps that follow speech | M |
| E8 | Highlighter sweep over a printed line (mc_native 23.48) | about 52 f for about 6 words | **Steps on twos or threes.** The front runs 0.35→0.95 W, about 0.015 W/f early and 0.003 W/f late, so it decelerates (58 % done at 50 % time). | no | follows the narration; a second highlight comes about 3 s later; then a punch-in cut | M |
| E9 | Typewriter chapter title "Subscribers" (vox_streaming 2.79) | 22 f for 11 letters | 2 f per letter, sometimes 2 letters per step. Left-anchored, hard-on per letter. | no | starts 13 f after the white flash clears | M |
| E10 | Lower-third name typewriter "Richard Henry Pratt" (mc_native 45.55) | 30 f for 19 chars | about 1.6 f per char with an irregular, human cadence (pauses at word breaks). Serif white text. A thin accent bar fades and grows in after 10 f. | no | starts about 14 f after the cut | V |
| E11 | Icon row: subscriber icons (vox_streaming 12.89) | pop in 1 f | **Hard pop, no fade.** Each icon then shrinks about 10–12 % in linear size over about 20 f, ease-in-out (icon 3 area 4172→3227 px). | no | stagger 6, 7, 5 f (speech-locked). The "$" badge on icon n lands with icon n+1. | M |
| E12 | Logo slam, then shrink to header (vox_streaming 11.97) | 15 f | Width 0.787→0.177 W. Progress .21, .42, .56, .66, .74, .80, .84, .88, … = **ease-out quart**. It moves to cy 0.166 at the same time. | no | then the panel fades in about 3 f, and icons start 9 f later | M |
| E13 | CD case drops onto paper (ew_s2 44.17) | 10 f | Scale 1.096→1.0, rotation −2.2°→0. Rotation settles fast (−2.2→−0.76 in 1 f, ease-out); scale settles ease-in-out. | no | next swap 22 f later | M |
| E14 | CD case "nudge" (ew_s2 41.50) | 5 f | Holds 3 f, then rotates +1.5°→0 ease-in-out. | no | each cover is held 10–16 f | M |
| E15 | Headline card writes on in pink bars (ew_repetition 72.8) | about 26 f | The bar starts as a 1-px caret, grows vertically, then wipes horizontally per line. Text sits on the bar. | no | starts right after the card lands | V |
| E16 | Map region growth with a year counter (mc_native 7.6) | — | Hard swaps per year, about 3.5 f per year (22 years in 78 f). No tween between shapes. | no | the year first holds about 30 f, then ticks | M (counter) / V |

### Transitions and camera

| # | Transition (clip @ time) | Duration | Shape | Tag |
|---|---|---|---|---|
| T1 | Headline flurry: hard cuts between newspaper headlines (dr_childlabor 0.13) | holds 8, 7, 7 f | hard cut, each card centered, underline already drawn | M |
| T2 | Chart → archival photo (dr_childlabor 9.43) | 0 f | hard cut, no blur, no flash | M |
| T3 | Photo → film plate inset on paper (dr_childlabor 13.43) | 0 f | hard cut. The plate is a static 70 % W rectangle, centered (bbox x 128–725 of 854, y 24–455 of 480). | M |
| T4 | Portrait → portrait via black (dr_childlabor 44.17) | 2 f of black | dip-to-black "blink" | M |
| T5 | TV-off line plus white flash (vox_streaming 1.96) | about 10 f | A horizontal white line grows across the screen (5 f), full white (2 f), then fades from white into the new card (3–4 f) | V |
| T6 | Pull-back: full-frame clip shrinks into a card on a timeline (ew_repetition 72.16) | 20 f | Width 845→200 px (scale 1.0→0.24). Deltas 7, 14, 24, 28, 35, 41, 48, 58, 70, 71, 52, 32 … 9, 5, 4, 3 = **ease-in-out, peak at 45 % of the move**. The timeline line and the "2015" tag stay fixed in screen space and do not scale. | M |
| T7 | Timeline truck 2015→1882 (ew_repetition 75.62) | about 45 f, about 3 screen widths | Speed 17, 26, 37, 52, 69, 91, 118 … about 200 px/f peak, then 186, 169, 151, 134, 119, 106, 96 … 10 px/f. **Expo-in (×1.35/f) for 10 f, expo-out (×0.91/f) for 35 f.** No motion blur. | M |
| T8 | Same-document punch-in cut (mc_native 29.28) | 0 f | hard cut to about 2.3× scale on the same highlighted passage | V |
| T9 | Document tilt after a cut (mc_native 22.81) | 42 f | moves 27 px up (5.6 % H), roughly linear for 25 f, then ease-out into a hold | M |
| T10 | Photo-table truck (mc_native 70.6) | about 130 f | **steps every 2–3 f**. Per-step dx grows ×1.1 from 0.9 to 94 px (4.6 % W per frame), then decays ×0.91. Preceded by a dead-still 4.3 s hold. | M |
| T11 | Document scroll (vox_streaming 26.0) | about 40 f | **on twos.** Per-step dy 23.7, 20.6, 18.3, 16.2 … 4.0 px (×0.88/step) = expo-out | M |
| T12 | Archival-photo beat montage (ew_s2 21.60–26.48) | holds 15, 8, 12, 17, 14, 19, 9, 12, 11 f (mean about 13 f ≈ 0.54 s) | hard cuts locked to the music; stills nearly static; includes a split into 2 and 3 side-by-side panels | M |
| T13 | CD-cover stop-motion swaps (ew_s2 41.5–45.5) | holds 16, 10, 10, 14, 14, 22, 10 f | hard cut plus a small settle (E13/E14) | M |
| T14 | Social-video triptych (vox_2024 60.16) | 0 f | all 3 vertical panels appear at once on the cut (no stagger), 2 px gutters, held 34 f | V |
| T15 | Logo assembles from horizontal slice-glitch (ew_s2 10.34) | about 15 f | letters scale from one big glyph to the full word, with row-slice offsets | V |
| T16 | Slow drift on a held still (dr_childlabor 9.43–13.1) | whole shot | **constant-velocity** linear drift of +16.2 px over 88 f (0.18 px/f, smooth, every frame) | M |
| T17 | Slow rotate on a held portrait (dr_childlabor 44.3–48.4) | whole shot | −0.75° over 4 s (0.19°/s) plus 6 px drift, linear | M |
| T18 | Slow push on a document (mc_native 20.7–22.7) | 2 s | scale 1.000→1.0105 (0.5 %/s), linear | M |

Shot lengths from scene detection (threshold 0.25; fast pans inflate the count in `mc_native`) **[M]**. Median shots run 2.67 s (Darkroom child labor), 1.96 s (Hindenburg), 0.88 s (Earworm S2 promo), 0.88 s (2024 recap) and 2.75 s (streaming). Explainer sections hold about 2–4 s per image. Montage and promo sections run about 0.5–0.9 s.

## Reusable recipes (engine parameters)

Recipes are written for 30 fps; source frames were converted ×1.25 and rounded. Positions are fractions of the frame (W, H).

1. **Caption label (Darkroom style).** A white bold sans in caps on a flat red bar (`#d1304b`, about 4 % H tall, padding 0.5 em). An optional second line of smaller text sits on a smaller bar directly below and centered. Entry starts 4 frames after the cut. It runs 11 frames with opacity on a smoothstep curve (`3t²−2t³`) and a Gaussian blur going from 6 px to 0 px on the same curve. There is no translate and no scale. Hold until the cut, with no exit animation (the cut removes it).
2. **Hand-drawn marker arrow.** A red stroke (`#bb3451`, about 0.6 % W wide) on a slightly curved Bézier, drawn with a trim-path. It starts 4 frames after the cut and draws in 8 frames, ease-in-out cubic with the peak speed near 60 %. The arrowhead pops in on the last frame. Start the tail on the paper margin outside the photo and end the head on the detail, so the annotation crosses the photo edge. The arrow is not animated on twos.
3. **Highlighter swipe.** A yellow bar with multiply blend (`#f2e600` at about 75 % opacity), about 1.15× x-height tall, with rough ends. The front moves left→right on twos, holding each value for 2 frames (sometimes 3). Duration is set by the spoken words, about 7 frames per word at 30 fps. Use an ease-out with a long linear start: `p = 1−(1−t)^1.6` matches the measured 58 % at half time. On a multi-line phrase, run line 2 after line 1 finishes. After the swipe, hold about 2 s, then hard-cut to a 2–2.5× punch-in on the same passage.
4. **Line chart draw plus callout.** Show the grid and title at the cut. Two frames later, draw the polyline linearly, one data segment per step, with steps on twos (each segment visible for about 2–3 frames). Then add the callout arrow (recipe 2) 2 frames after the line ends.
5. **Word-by-word quote.** Dim the background image to 50 % brightness. Set the text in a white sans at about 3 % H, center-aligned, re-centering the line each time a word is added. Each word appears hard (no fade) on its spoken timestamp. On a new sentence, clear the line and start over. Bold the quoted words, as in "Let there be light."
6. **Typewriter title / lower third.** For a chapter title, add a left-anchored letter every 2–3 frames in a heavy serif; it may add 2 letters in one step. For a lower third, use about 2 frames per character with a jitter of 0–2 extra frames at word breaks. A thin vertical accent bar to the left fades in and grows to full height over 12 frames, starting once the first word is complete.
7. **Logo or hero slam, then dock.** Cut in with the element filling about 79 % W at the center. On the same frame, start a scale-and-move to its header slot (about 18 % W, cy 0.17) over 19 frames with an ease-out quart (`1−(1−t)^4`) and no overshoot. Fade the container panel in over 4 frames right after, then start the staggered content (recipe 8) 11 frames later.
8. **Staggered icon or item pop.** Each item appears hard at 110 % scale, then eases to 100 % over 25 frames (smoothstep). The stagger is 6–9 frames, or the item is locked to the word that names it. A secondary badge ("$", a number) on item n pops at the same moment as item n+1. Add connector lines last, drawing them in 4–6 frames each with a 3-frame stagger.
9. **Pull-back into context.** A full-frame clip or photo scales to 0.24 over 25 frames with an ease-in-out cubic (the peak speed at about 45 % of the move is acceptable). Anchor it so the card's bottom edge lands on a timeline line at y 0.71 H. Draw the timeline line and year tag on the frame before the pull-back starts, and keep them in screen space at a constant size. No drop shadow; the paper grid is revealed behind.
10. **Big truck or pan between groups.** Hold everything still first; the measured hold was 4.3 s. Then translate the whole board 1–3 screen widths with an asymmetric expo curve. Speed grows ×1.3 per frame for about 25 % of the duration, then decays ×0.92 per frame for the rest. The measured peak was about 0.2 W per frame on the Earworm timeline and 0.05 W per frame on the photo table. No motion blur. Optionally step it on twos for a stop-motion feel (the Missing Chapter table).
11. **Physical object drop (stop-motion).** The object enters at scale 1.10 and rotation −2°. Over 1–2 frames the rotation goes to −0.8° (ease-out). Scale and the remaining rotation settle to 1.0 and 0° over 12 frames, ease-in-out. Hold for 12–20 frames, then hard-cut to the next object. Jitter the position by ±1 % between objects.
12. **Montage cadence.** For a burst of archival stills, hard-cut on the beat, about 0.55 s or 16 frames per still (range 10–24), with nearly static stills (push ≤0.5 %/s). For explanation shots, hold 2–4 s with one constant-velocity drift: either translate 0.6–1 % of H per second or rotate 0.2°/s. Never ease these drifts; keep them linear for the whole shot.

## Composition rules observed

- **One focal object per frame, big.** Darkroom plates fill about 70 % W centered on paper. In the Earworm timeline card, the photo is 24 % W centered above the line, with its headline card stacked above it. Album covers take about 30 % W, dead center **[M/V]**.
- **Paper surrounds the subject.** A neutral light-gray (`#e4e4e1`) newsprint, grid paper or desk is visible on 2–4 sides. Annotations (arrows, notes) live on the paper layer and cross the photo edge **[V]**.
- **Text goes in the image's negative space or on its own bar.** Labels sit centered over the subject's quiet area (about cx 0.5, cy 0.55–0.6), or text is placed full-screen over a dimmed image. Lower thirds sit left in the dark area of the photo (x 0.1–0.5, y 0.75) **[V]**.
- **Two type tiers at most per card.** A bold caps main line goes over a smaller, lighter sub-line, both center-aligned **[V]**.
- **Accent palette is 1–2 flat colors per series.** Darkroom uses red (`#d1304b` for labels, `#bb3451` for strokes). Earworm uses yellow (`#f9ff09`) and pink. Missing Chapter uses a yellow highlighter. Vox streaming uses a blue chart with yellow highlights **[M]**.
- **Grids for side-by-side material.** Use 2 or 3 equal vertical panels with 2 px gutters (social videos, repeated faces), with all panels appearing on the same cut **[V]**.
- **The same object recurs in tighter crops.** The same document is shown wide, then the paragraph with a highlight, then a 2.3× punch-in, so each step cuts closer to the point **[V]**.

## Translating to 9:16

These points are inferred **[I]**. The rules are resolution-agnostic once expressed as fractions. In vertical, the focal plate should be about 80–86 % of W (not 70 %), because the width is now the tight dimension. Use the extra height for a stacked label above or below the plate rather than over it. Timeline and truck moves become vertical (moving up the board), using the same expo curve. Keep the label and arrow start 4 frames after the cut. Keep elements on twos and the camera at full frame rate.

## Measured vs inferred summary

- **Measured:** every row tagged M, the hex colors, the zero temporal grain on flat paper, the stepped (on-twos) updates, the shot-length medians, and every easing ratio quoted.
- **Read from frames, no number:** word-by-word re-centering, the TV-off flash, the logo slice-glitch, the triptych, the lower-third accent bar, and the pink bar write-on.
- **Inferred:** that the stepping is deliberate rather than a 12 fps render (the camera in the same shots moves every frame, which supports "deliberate"); that compression may hide fine grain; and all 9:16 adaptations.

## Contact sheets saved

These are in `sheets/`. Each tile is labelled with its frame index and source time.

- `sheets/cl_chart_in.png`: headline flurry (7–8 f holds), linear on-twos chart draw, then the red arrow.
- `sheets/mc_highlight_zoom.png`: highlighter sweep, every frame, showing the 2-frame steps.
- `sheets/ew_shrink.png`: pull-back from full frame to the timeline card (20 f), with the line and tag fixed in screen space.
- `sheets/ew_timeline_b.png`: timeline truck 2015→1882 with an expo in/out.
- `sheets/vs_icons.png`: logo slam and dock, then the staggered icon pops and connector lines.
- `sheets/cl_quote.png`: word-by-word centered quote over a dimmed photo, plus an arrow on the next shot.

More sheets are in `frames/`: overviews `ov_*.png`, `cl_label_zoom.png`, `cl_name.png`, `cl_arrow_photo.png`, `cl_social.png`, `vs_chapter.png`, `ew2_albums.png`, `ew2_fans.png`, `mc_photos.png`, `mc_lowerthird.png`, `v24_triptych.png` and `ew2_logo.png`.
