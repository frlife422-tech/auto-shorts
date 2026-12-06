# Animation & editing techniques (study 2026-12-05) → what the engine does

Sources at the bottom. "Done" items are in `engine3d/world.js`; "Next" is the backlog, in priority order.

## Motion (the 12 principles applied to our procedural rig)
| Technique | What it means | In the engine |
|---|---|---|
| Follow-through & overlapping action | parts stop at different times; heavy/loose parts lag and settle (head, forearms, clothes) | **Done**: every joint is the pose history passed through a damped spring (head and forearms looser, torso stiffer); rhythmic acts (walk, run, lift…) keep their timing |
| Anticipation | a small move the other way before the main one | jump crouch, shove wind-up, high-five pull-back, shocked hop |
| Squash & stretch | volume-preserving deformation on impacts | jumps, landings, shocked, contacts |
| Arcs & slow-in/slow-out | nothing moves in straight linear lines at constant speed | eased walks and blends; bar path curves around the face |
| Moving holds | a held pose keeps breathing; never a dead freeze | breathing, weight shift, blinks, **eye darts while listening (snap, no in-betweens)** |
| Walk: counter-rotation, bob, bent arms | chest twists against the hips; body highest on the passing pose | **Done**: torso yaw against the legs, head stabilised, elbows bend on the forward swing |
| Staging / cheat to camera | faces readable, action silhouetted | 3/4 turn into contacts, occlusion-free camera, hook opens on faces |
| Exaggeration | push poses past real | flop bounce, windmill stumble, hero lens |

## Contact between characters (the most-requested "interaction")
- Contact points must stay locked: hands go to a **world target** with two-bone IK (law of cosines), elbow pole
  down/back/out. Used for: `highfive` (both hands meet mid-air), `pat` (hand on the other's shoulder, 2 pats, the
  other dips), `shove` (both hands to the chest, the other is knocked ~0.9 m back with a fast-out slide and
  windmill arms; `react_act: "flop"` makes them fall after), barbell grip (both hands on the bar).
- The receiver must react, or it reads as two bodies bumping (avatar-contact research): dip, knock-back, hop.
- Sound slightly before/at the contact frame (`clap`, `pat`, whoosh + hit + thud for the shove).
- Camera: a tight two-shot from the wind-up to the reaction (the touch is the joke; both must be in frame).
- Writing: give the contact to the line that *is* the beat ("Deal!" → `highfive`; "Proud of you, bro" → `pat`;
  "Move!" → `shove`). One or two per episode; they cost walk time.

## Editing for comedy shorts
- Comedy lives in the cut: cut to the **reaction** right after the punchline; don't linger on the setup.
- Cut on action (movement hides the cut); whip-pan/smash cut for surprises and contradictions ("I'm never doing
  that" → smash to them doing it).
- Rhythm: a visual change every 2–3 s (sub-cuts, punches, pop-ups); the first 1–2 s must show faces + conflict.
- Sound design carries timing: impacts land exactly on the frame; no shrill/whistle sounds (owner preference).

## Next (backlog)
1. Whip-pan transition with motion blur between shots on big turns of the story.
2. Impact frame (2 frames of high-contrast flash) on the biggest hit of the episode.
3. Brutus lifts Bix overhead (carry); Bix tries to lift the barbell and gets squashed under it.
4. Eye contact with the camera on the punchline (breaking the fourth wall).
5. Cloth/hair secondary (hoodie strings, hair tufts) via the same spring filter.

## Sources
- Follow-through & overlap: https://blog.cg-wire.com/follow-through-overlapping-action ·
  https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
- Moving holds, eye darts: https://blog.animschool.edu/tag/moving-holds/ ·
  https://www.animationapprentice.org/blog/how-to-animate-eye-darts.html ·
  https://www.cgchannel.com/2024/10/10-subtle-tricks-to-improve-your-character-animation/ ·
  https://animationmentor.com/blog/10-advanced-acting-performance-tips-for-animators
- Contact points / interactions: https://www.animationmentor.com/?p=91941 ·
  https://plotagon.freshdesk.com/support/solutions/articles/44001814743-mobile-how-to-make-characters-physically-interact ·
  https://scitepress.org/publishedPapers/2015/53106/pdf/index.html
- Walk mechanics: https://cursa.app/en/page/character-animation-starter-kit-building-a-walk-cycle-with-contacts-passing-and-extremes ·
  https://www.pluralsight.com/blog/tutorials/12-steps-walk-cycle-animation
- Comedy editing: https://www.descript.com/blog/article/learn-how-to-edit-a-comedy-clip-and-make-your-jokes-land ·
  https://air.io/en/youtube-hacks/editing-tricks-for-fast-paced-funny-videos ·
  https://fiveable.me/directing/unit-9/comedy-direction-timing-pacing-visual-gags/study-guide/A8eV02diI4fgIt9g


## Study log — 2026-12-06 (dialogue pace + acting)
- Pace carries comedy more than the line; rapid back-and-forth vs deadpan is set by line length and the action between
  lines ([PremiumBeat](https://www.premiumbeat.com/blog/how-to-edit-comedy-scenes-for-maximum-laughs),
  [Descript](https://descript.com/blog/article/learn-how-to-edit-a-comedy-clip-and-make-your-jokes-land)).
  Applied: cut pauses inside lines to 0.25 s, 0.06 s between lines, comic pauses capped at 0.35 s.
- Editors overlap lines to speed exchanges up ([Motionographer](https://motionographer.com/2022/03/03/7-top-tips-for-animating-sketch-comedy/)).
  Backlog: allow a small negative gap for interruptions ("Bix! Come back—").
- Moving holds: never fully still between actions — breathing, eye darts, small head support moves
  ([AnimSchool blog](https://blog.animschool.edu/tag/animation-tips/page/4)). We already have breathing + eye darts;
  backlog: a slow weight shift on long listening holds.
- Lip sync: hold the lips closed a few frames then "pop" them open; delay the jaw 1–2 frames
  ([CG Channel](https://www.cgchannel.com/2024/10/10-subtle-tricks-to-improve-your-character-animation/)).
  Backlog: mouth pop on the first word of each line.
- Surprise gag: skip the anticipation pose on purpose when the move should surprise (AnimSchool).
