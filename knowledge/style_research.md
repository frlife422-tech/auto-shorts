# Style research: what the most-watched animated shorts do (2026-12-05)

Method: YouTube Shorts search (filter < 4 min) for blocky/3D animated comedy (Roblox, Minecraft, Blender,
"animation meme"), ranked by views; for the top ones we studied the cover + frames at 25/50/75 % of the video
(YouTube's own preview frames). Full video download is blocked for automated clients, so pacing numbers below
come from durations + published research, not from frame-by-frame counts. TikTok blocks automated browsing.

| Views | Length | Channel — title | What we took from it |
|---|---|---|---|
| 1.6 B | 19 s | Boy & Dragon — Halloween Unicorn fishes in Boba | one absurd gag, a loop, a big real-looking prop |
| 755 M | 22 s | AAC Dream — Everyday Sonic life animation | flat saturated background, extreme slapstick (body parts fly), character always centred |
| 500 M | 24 s | Boy & Dragon — Unicorn makes a smoothie | close-ups of the action object, cut every ~2 s |
| 57 M | 46 s | pamtri — Minecraft in a nutshell | low wide-angle camera, exaggerated poses, meme insert |
| 25 M | 64 s | CryoKix — u oof that | "buff vs weak" contrast (our Brutus/Bix), huge close-ups |
| 25 M / 18 M | 58 s / 39 s | Blue Monkey — Talking Blocks / Blowing Chunks | faces huge in the foreground with wide lens, debris particles on impacts, shallow depth of field |
| 9 M | 15 s | Lamput — Art critics were not ready | blurred background, fast action, one visual punchline |
| 8.8 M | 46 s | crustery — Bigger Better Stronger | gym meme: weak character becomes buff, before/after |
| 5 M | 67 s | Awesome3D — Class Clown | cinematic lighting: warm key light, window light, rim light, depth of field |
| 5.5 M / 1.8 M | 41 s / 57 s | OoferGuide, Buapepo (Roblox) | dramatic coloured lighting, dark scenes with one strong light |

## Patterns → what the engine now does
1. **Depth of field.** Almost every top 3D short blurs the background in close-ups → BokehPass, aperture by shot
   (close strongest, wide almost none), focus on the subject's head.
2. **Rim/back light + saturated grade.** Characters pop off the background → rim light per location, colour grade
   (+12 % saturation, +5 % contrast, soft vignette).
3. **Wide-angle low "hero" shots for big reactions** (pamtri, Blue Monkey) → `hero` shot (56° lens, slightly low, close) at the
   start of shocked/angry lines.
4. **Impacts have debris.** Dust puffs on falls, jump landings and the shocked hop (colour per location).
5. **Body contrast is the joke** (CryoKix, crustery): keep Bix small/soft, Brutus huge; give Brutus big lifts
   (`lift` with barbell) and Bix tiny failures.
6. **New places keep it fresh.** Locations: `apartment`, `gym` (Iron Temple: treadmills, power rack, mirror wall),
   `street` (pizza place, bank + ATM, gym front, bench, lamp). Episode field `"set"`.
7. **Clean staging: a face is never hidden.** Before each shot the camera checks the other character's real posed
   body, head, hands and elbows over the whole shot; if anything would cover the subject's face it swings to a clear
   angle, and if there is none it cuts to the reaction of the one in front. Two-shots where one stands far behind
   the other become single shots. Characters turned away from the lens are not used for face shots.
8. **The hook opens on faces.** A mark given in the first line is where the character already stands at frame 0
   (no walking away from the camera in the first seconds).
9. **Shorter is stronger on YouTube** (the billion-view ones are 15–25 s). We keep ≥ 61 s for TikTok rewards; the
   fix is density: a gag or reaction every 2–3 s and a strong loop ending. Consider 20–30 s YouTube cut-downs later
   (test it: tag `cut:short`).

## Not done yet (ideas backlog)
- Whip-pan transitions with motion blur between shots.
- Speed lines on running; impact frames (1–2 white/black flash frames on the biggest hit).
- Eye contact with the camera on punchlines.
- More locations: supermarket, office, beach.

## Sources
- Search results and frames: YouTube (videos listed above by title/channel).
- Exaggeration principle: https://blog.cg-wire.com/exaggeration-animation-principle/
- Comedy timing/spacing (extreme poses, fast payoffs, overshoot): https://fiveable.me/2d-animation/unit-10/manipulating-timing-spacing-comedic-dramatic-effect/study-guide/VThqosnSzDJFFmO6
- Staging and shot sizes: https://medium.com/frame-by-frame/the-three-parts-of-staging-b0324806987b
- Editing comedy shorts fast: https://www.premiumbeat.com/blog/directing-editing-comedy-short/
- Animating sketch comedy: https://motionographer.com/2022/03/03/7-top-tips-for-animating-sketch-comedy/
