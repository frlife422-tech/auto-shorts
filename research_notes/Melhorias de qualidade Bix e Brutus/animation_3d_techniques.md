# 3D character animation, camera and look-development techniques for procedurally animated blocky comedy characters (Bix & Brutus engine)

Research notes, 2026-12-06. Method: web searches across animation-education blogs, studio interviews, Three.js docs and forum threads, Valve and Blender Studio material, and the Rhubarb Lip Sync README, which was read in full. Page fetches for schoolofmotion.com, masterallarts.pages.dev and cs.princeton.edu failed: the session's network allowlist does not include them. For those sources, only the search-result summaries were available, so details from them are marked "(search summary)".

How the current engine compares (read from `/home/user/auto-shorts/engine3d/world.js`, not from the web):
- Every surface uses `MeshStandardMaterial` (PBR, roughness 0.7–0.85) with ACES tone mapping.
- Lights: one HemisphereLight, one shadow-casting sun with a 2048 shadow map, and a blue-ish DirectionalLight as rim.
- Outlines are an inverted hull: a `BackSide` black copy of each box.
- Post-processing: a custom 13-tap Bokeh pass, then a grade pass (saturation, contrast, vignette). A code comment says the stock 41-tap bokeh took about 60 % of a frame in software GL.
- The face is a 256 px canvas texture redrawn each frame:
  - The eyes are ellipses with a pupil that moves only horizontally (`look`).
  - Each brow is a single rectangle whose angle is fixed by the emotion; the brows cannot be animated on their own.
  - The mouth is one ellipse whose size follows loudness, quantised to 6 levels. There are no visemes.
- There is no ambient occlusion, no toon ramp and no smear or stepped timing.

---

## 1. Acting for comedy: posing, timing, holds, takes, smears, eyes and brows

### Takeaway
Comedy reads through clear key poses (a strong line of action and a readable silhouette), contrasting timing (a fast move into a frozen hold, a big anticipation into a small payoff), and structured "takes" (start, anticipation, accent, settle). Our system already blends poses with springs. The cheapest large win is a timing layer: per-act anticipation, overshoot and settle; holds that are moving holds; the take and double-take pattern; and fast eye darts with blinks on direction changes. It needs no new rig.

### Cited Findings
**Posing, line of action, silhouette**
- Animation Mentor's posing tutorial critiques a pose under four headings: meaning, silhouette, line of action and contrapposto (counter-pose). For strong actions it advises lining the line of action up with the direction of force and lengthening it. It tells beginners to avoid complex, contact-heavy poses and to aim for clean silhouettes first. — [Animation Mentor blog](https://www.animationmentor.com/?p=96066) (search summary)
- Audiences read a character's outline first and fill in the details afterwards, so hands and limbs should sit clear of the body. A mostly vertical pose has almost no line of action; foot and hand placement can strengthen it. — [Lynda "Learning Character Animation": silhouetting](https://www.lynda.com/Animation-tutorials/Silhouetting-flow/134617/159431-4.html), [strong lines of action](https://www.lynda.com/Animation-tutorials/Creating-strong-lines-action-poses/134617/159430-4.html) (search summary)
- "If you are able to read the pose by looking at the silhouette, then your pose is indeed strong." The practical test is to view the character as a black shape. — [AnimSchool blog, line-of-action tag](https://blog.animschool.edu/tag/line-of-action/) (search summary)
- A pose reads only if the character is placed correctly relative to the camera. — [Renderosity article](https://www.renderosity.com/article/10238/-) (search summary)
- A curved line of action carries more force than a straight or S-shaped one. — [Tuts+ design tutorial](https://design.tutsplus.com/zh-hant/tutorials/----vector-5554) (search summary; a 2D illustration source)

**Timing, spacing and holds**
- Timing is the number of frames between key events; more frames read as slower. Spacing is how positions are spread between those events; even spacing reads as constant speed, uneven spacing as acceleration. — [Cursa starter kit, summarising Williams-style timing](https://cursa.app/en/page/character-animation-starter-kit-timing-spacing-and-ease-without-over-complication)
- The Animator's Survival Kit (Richard Williams) has chapters on "It's all in the timing and the spacing", on extremes and breakdowns, and on keys. The book's own wording on favouring and moving holds could not be retrieved online. — [Survival Kit text (archive.org)](https://dn721807.ca.archive.org/0/items/taskav-01/The__Animator%27s_Survival_Kit%5B1%5D_text.pdf)
- A moving hold keeps a key pose alive for a long time. You must ease into it at least a little. The two basic variants are the overshoot hold (zip past the destination, then quickly recover into the intended pose) and the long ease-in pose. — [Animation Mentor, "Why all animators need to master the moving hold"](https://animationmentor.com/blog/why-all-animators-need-to-master-the-moving-hold)
- Long holds on key poses let the audience absorb a reaction, and a sudden freeze after quick motion adds surprise. — [Fiveable study guide, timing for comedic effect](https://fiveable.me/2d-animation/unit-10/manipulating-timing-spacing-comedic-dramatic-effect/study-guide/VThqosnSzDJFFmO6) (a study aid, so lower authority)
- A small action following a large anticipation is a comedy staple. — [Game Developer, "Adding weight to your game design part 2: anticipation"](https://gamedeveloper.com/design/adding-weight-to-your-game-design-part-2-anticipation) (search summary)
- Anticipation primes the audience; a bigger wind-up calls for a bigger payoff; a pause before the punchline is the comedy version. — [skills.sh anticipation-payoff](https://www.skills.sh/dylantarre/animation-principles/anticipation-payoff) (a user-made skill file, so low authority); anticipation is one of Thomas & Johnston's 12 principles — [Wikipedia: Anticipation (animation)](https://Www.Wikipedia.org/wiki/Anticipation_(animation))
- Comic timing comes from pacing and pauses that set up an expectation and then subvert it. — [MasterClass, comedic timing](https://masterclass.com/articles/guide-to-comedic-timing)

**Takes and double takes**
- A take is built from four key poses: start, anticipation, accent and settle. The anticipation pose opposes the accent (for example, crouch and squash before a stretched "pop"), and the timing exaggerates the eases into and out of the anticipation. A double take adds a head shake between the anticipation and the accent. A variant adds an extra anticipation so the character can "absorb" what it is reacting to. — [School of Motion, "How to animate character takes"](https://www.schoolofmotion.com/blog/how-to-animate-character-takes) (search summary; the page fetch was blocked, so no frame counts were obtained)

**Stepped timing ("on twos")**
- Animal Logic (The Lego Movie) used stepped keys on twos, threes, even sixes, because "the curse of CG is that it always makes things look too smooth". In one Batman and Robin dialogue scene the body moved on fours or sixes while the mouth stayed on twos. — [MPA, "How The Lego Movie got its stop-motion look"](https://www.motionpictures.org/2014/02/how-the-lego-movie-got-its-stop-motion-look/); [Animation Magazine](https://animationmagazine.net/?p=221174) (search summaries)
- The Lego Movie 2 mixed smooth shots with shots on twos, threes and fours for a "child-like stop-motion feeling". — [Animation Magazine](https://animationmagazine.net/?p=231495) (search summary)

**Smears and stretch frames**
- A smear is an in-between that fakes motion blur by distorting the subject across 1–2 frames. The term traces to Williams's Survival Kit. The earliest notable 3D smear is credited to Hotel Transylvania (2012), and CG rigs were originally poorly suited to smears. — [Wikipedia: Smear frame](https://Www.Wikipedia.org/wiki/Smear_frame) (the article carries a single-source warning)
- Spider-Verse built smears from squash and stretch plus 2D overlays, and animated its characters on 12 or 8 fps. The Mitchells vs. the Machines used the same toolset more sparingly, with hand-drawn elements on cards in Houdini. — [Cartoon Brew](https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html); [/Film](https://slashfilm.com/1159829/the-mitchells-vs-the-machines-pushed-the-limits-of-the-tech-from-spider-man-into-the-spider-verse) (search summaries)

**Eyes, blinks and brows**
- Blink style should follow emotion: half blinks for casual characters, rapid blinks for nervousness, held open eyes for fear; slower blinks for fatigue or sadness, quicker ones for excitement. Pupil changes should be paired with a blink or a dart. Animation Mentor warns against the "blink every 2 seconds" rule of thumb. — [Animation Mentor, tutorial on blinks and eye movement](https://www.animationmentor.com/blog/tutorial-animate-blinks-eye-movement/); [AM Tips & Tricks: Blinks](https://newsletters.animationmentor.com/newsletter/1105/feature_tiptricks.html) (search summaries)
- Eye-dart timing and direction communicate more than almost anything else in a scene. — [Animation Mentor](https://www.animationmentor.com/?p=10065) (search summary)
- Eye darts should be very fast, ideally with no in-betweens. Large darts usually pair with a blink. A blink is a quick close, a brief hold, and a slower open. — [Bloop Animation, blinking animation](https://www.bloopanimation.com/blinking-animation/); [Bloop, eyes and eyebrows](https://www.bloopanimation.com/lesson/eyes-and-eyebrows-2) (search summaries)
- Brows can move more slowly than the eyes and trail them. An offset on the lid or brow adds texture. "Thoughts lead the eyes and the eyes lead the body." — [AnimSchool blog, eye animation](https://blog.animschool.edu/tag/eye-animation/); [UW posing/animation course notes](https://courses.cs.washington.edu/courses/cse457/01sp/lectures/16-animation-principles.pdf) (search summaries; secondary student and course material)

### Inferences
- **Take generator, high priority.** Add a `take` / `doubleTake` act built from four keys:
  1. start pose;
  2. anticipation, which squashes down and leans away from the stimulus, eyes closed or narrowed, lasting about 4–6 frames;
  3. accent, a stretch upward and toward the stimulus with eyes wide, brows high, the mouth in an "O", lasting 2–3 frames, and possibly a smear frame;
  4. settle, a moving hold that overshoots and returns over 8–15 frames.

  A double take inserts a head shake (alternate ±yaw with 2–3 frames per swing) between the first glance and the accent. The frame counts are my estimate for 30 fps; no source gave numbers because the School of Motion page could not be fetched.
- **Freeze then snap.** Comedy beats should end in a "hit" frame followed by an almost-still hold. Keep breathing and eye darts going, but scale body springs down to about 10 %. Our continuous spring follow-through probably makes every beat look equally busy. Contrast is the joke.
- **Moving holds instead of dead holds.** When an act's main pose is reached, either overshoot by about 10 % and decay back, or keep a very slow drift (1–3 % of the pose delta) across the hold. Our breathing already helps; add a slow drift of head tilt and torso lean.
- **Silhouette check (automatic).** For blocky characters, the arms often overlap the torso when seen from the front. Add a cheap test at pose design time: project the hand and elbow positions to screen space for the chosen camera and push the arms out and away from the torso's screen rectangle when they overlap. Prefer 3/4 camera angles for gesture acts (point, shrug, flex).
- **Line of action.** Add a spine-curve parameter to each act: pelvis tilt, chest counter-tilt, and a head that continues the curve. Lean the whole body into the direction of force for shove, push and point.
- **Optional stepped style.** Quantise body poses to twos (or threes for "hits") and keep the mouth and camera on ones, Lego-style. Render cost: if the camera is also static during a stepped stretch, identical frames can be reused, which saves up to 50 % of render time on those stretches.
- **Smears for box rigs.** On frames where a limb's angular speed is above a threshold, scale the limb box along its motion direction by 1.5–2.5× and shrink it to about 0.8× across (keeping volume), for 1–2 frames only. Alternatively add 2–3 "multiples" (ghost copies of the forearm or hand at earlier positions). Cost is negligible: a few extra boxes.
- **Eyes.** Make darts last 1–2 frames with no easing, and add a blink on large darts and on head turns over about 30°. Let the brows lag the eyes by 2–4 frames. Make blink duration depend on emotion: about 6 frames normally, a slow 10–12 frame blink for sad or tired, and a double blink for disbelief.

### Gaps
- No source gave specific frame counts for take timing (the School of Motion page was blocked).
- I could not retrieve Williams's own text on "favouring" or moving holds.
- No quantitative data was found on how often top comedy shorts use holds.

---

## 2. Lip sync without visemes, or with cheap visemes, using ElevenLabs word and character timings

### Takeaway
Use the Rhubarb / Hanna-Barbera 6+3 mouth set (A–F plus G, H, X). Drive it from text: word → phonemes from CMUdict (English) or letter rules (Portuguese), with phoneme times spread over ElevenLabs' character alignment. Shift shapes 1–2 frames early. Keep loudness only for jaw amplitude, and add jaw and head accents on stressed vowels, which CMUdict marks with stress digits.

### Cited Findings
- **Rhubarb's mouth set:**
  - A: closed, slight lip pressure; used for P, B, M.
  - B: slightly open with clenched teeth; most consonants (K, S, T) and EE as in "bee".
  - C: open; EH as in "men", AE as in "bat". Also the in-between from A or B to D.
  - D: wide open; AA as in "father".
  - E: slightly rounded; AO as in "off", ER as in "bird". The in-between from C or D to F, and never wider than C.
  - F: puckered; UW as in "you", OW as in "show", W.
  - G (extended): upper teeth on the lower lip; F, V.
  - H (extended): tongue raised behind the upper teeth, for long L. Open at least as far as C, less than D.
  - X (extended): idle rest, lips closed and relaxed.

  Shapes A–F are "the absolute minimum". Transitions to check for smoothness: A→C→D, B→C→D, C→E→F, D→E→F. Rhubarb's phonetic recognizer is language-independent; pocketSphinx is English-only. A dialog text file improves recognition. — [Rhubarb Lip Sync README (GitHub)](https://github.com/DanielSWolf/rhubarb-lip-sync)
- Oculus/Meta's lipsync uses 15 visemes (sil, PP, FF, TH, DD, kk, CH, SS, nn, RR, aa, E, ih, oh, ou) and interpolates between them over time. — [Meta OVRLipSync viseme reference](https://developers.meta.com/horizon/documentation/unity/audio-ovrlipsync-viseme-reference/) (search summary)
- The CMU Pronouncing Dictionary is a public-domain map of English words to ARPABET. npm packages exist: `cmu-pronouncing-dictionary` (ESM only, v3.0.0), `cmudict`, and `@stdlib/datasets-cmudict` (which includes manner-of-articulation data). No npm package for phoneme→viseme mapping was found, so the table has to be written by hand. — [cmu-pronouncing-dictionary on GitHub](https://github.com/words/cmu-pronouncing-dictionary); [Wikipedia: CMU Pronouncing Dictionary](https://en.wikipedia.org/wiki/CMU_Pronouncing_Dictionary)
- Lip-sync practice from animation blogs:
  - Block the jaw first as a separate pass, then lips and corners.
  - Keying the jaw on every sound makes it chatter.
  - The jaw drops on open vowels and stressed syllables.
  - Find the accents in the sentence and avoid linear transitions.
  - Open the jaw 1–2 frames before the sound is heard.
  - Lips must press together on M, B and P.
  - Check the animation with the sound muted.
  - If the head moves with the dialogue, the face and mouth shapes become "less critical".
  - Finish by layering brows, head tilts and breaths.

  — [Pluralsight, "Proven tips for animating believable lip sync"](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync); [RMCAD, "Lip Sync Like a Pro"](https://www.rmcad.edu/blog/lip-sync-like-a-pro-dialogue-animation-performance/); [AWN, "Inspired 3D: Lip-Sync and Facial Animation"](https://www.awn.com/print/vfxworld/inspired-3d-lip-sync-and-facial-animation-part-2) (search summaries; practitioner advice)
- On the Lego films the mouth was animated on twos even when the body was on fours or sixes. — [MPA](https://www.motionpictures.org/2014/02/how-the-lego-movie-got-its-stop-motion-look/) (search summary)
- For simple blocky Roblox heads, Roblox's own docs say you only need a few expressions, such as JawDrop and eyes closed. — [Roblox Creator Docs: Animate heads](https://create.roblox.com/docs/art/characters/facial-animation/animate-heads) (search summary)

### Inferences
- **Proposed ARPABET → Rhubarb table.** It is built from Rhubarb's shape descriptions above; the exact assignment of the less common phonemes is my own:
  - P, B, M → A
  - F, V → G
  - L → H
  - AA, AH (stressed), AW (onset) → D
  - EH, AE, AY (onset), EY, AH (unstressed) → C
  - AO, ER, OY (onset), R → E
  - UW, UH, OW, W → F
  - IY, IH, Y, and all other consonants (T, D, N, K, G, NG, S, Z, SH, ZH, CH, JH, TH, DH, HH) → B
  - silence → X

  Diphthongs (AY, AW, OY, EY, OW) should move from their onset shape to the next one halfway through.
- **Timing pipeline.**
  1. For each word, take its span from ElevenLabs' character alignment.
  2. Look up its phonemes; for out-of-vocabulary words, fall back to letter rules.
  3. Divide the span among the phonemes. Weight vowels about 2× and consonants 1×, or align a phoneme to the letters it came from if a grapheme alignment is available.
  4. Shift everything 1–2 frames earlier (about 33–66 ms at 30 fps).
  5. Merge any shape shorter than 2 frames into its neighbour, except closures (A), which must show for at least 1–2 frames on P, B and M.
  6. Map pauses longer than about 150 ms to X.
- **Portuguese episodes.** CMUdict is English-only. Portuguese spelling is close enough to phonemic that a letter-rule mapper works reasonably:
  - "m/b/p" → A
  - "f/v" → G
  - "l/lh" → H
  - "a/á/ã" → D
  - "e/é/ê" → C
  - "o/ó/ô" → E
  - "u" and final "o" → F
  - "i" and other consonants → B
  - nasal "ão/õe" → E then F

  This is an untested heuristic. The alternative is Rhubarb's language-independent phonetic recognizer run on the audio.
- **Combine with loudness.** Viseme picks the shape; loudness (current data) scales jaw opening within that shape. For example, D at low volume becomes a smaller D. This keeps energy in shouted lines.
- **Accents.** CMUdict vowels carry stress digits (1 = primary). On a primary-stressed vowel in a word the TTS emphasises (detect a loudness peak or an all-caps or "!" word in the script), add:
  - an extra jaw drop of about 15 %;
  - a head nod: drop 3–5° over 3 frames, then recover over 6;
  - a brow raise.

  This applies "the head moves with the dialogue" cheaply.
- **Canvas drawing.** Our face is already a 2D canvas, so the 9 shapes are straightforward to draw. A, X and B are lines or teeth bars, C and D are open ellipses of different size, E is a smaller rounded ellipse, F is a small "o", G is teeth over the lip, H is an open mouth with a tongue. Cost is negligible.

### Gaps
- No published standard ARPABET → Rhubarb mapping was found; the table above is derived from Rhubarb's own shape descriptions.
- I did not verify the exact format of ElevenLabs' alignment output in this session; the brief says character alignment is available.
- No evaluation was found of text-based versus audio-based viseme timing quality.

---

## 3. Expressions on simple faces (Roblox and Minecraft practice): texture swaps versus geometry

### Takeaway
Blocky-character animators get emotion mostly from swapping or switching between a library of eye, brow and mouth variants (texture or decal swaps) and from separately controllable eyes and brows. They do not deform geometry. Our canvas-drawn face is already the right architecture. What is missing is independent, animatable parameters (brow height and angle per side, lid height per eye, pupil x/y and size, mouth corner curve, asymmetry) so that expressions can blend and act rather than switch preset by emotion.

### Cited Findings
- In Moon Animator, Roblox animators make a blink by swapping a closed-eyes face decal between two normal faces. A community Blender rig exports a 2D face texture pack directly to Moon Animator to make swapping faster. — [Roblox DevForum: change/animate faces in Moon Animation Suite](https://devforum.roblox.com/t/how-to-changeanimate-faces-in-moon-animation-suite/589563); [DevForum: 2D Face Rig & Exporter](https://devforum.roblox.com/t/2d-face-rig-exporter-for-altiwyres-face-pack-blender-40-to-roblox/4818532) (search summaries)
- Roblox's Face Animation Editor builds expressions by combining several FACS pose sliders on one frame and interpolates between expressions keyed on different frames. Its Symmetry toggle mirrors one side. Some combinations collide and need correctives. — [Roblox Creator Docs: Animate heads](https://create.roblox.com/docs/art/characters/facial-animation/animate-heads); [FACS poses reference](https://create.roblox.com/docs/en-us/avatar/dynamic-heads/facs-poses-reference) (search summaries)
- Blockbench's face-rig guidance: several mouth shapes and several eye variants, switched between to create expressions, driven by Molang expressions. — [Blockbench wiki: Animation Expressions](https://www.blockbench.net/wiki/guides/animation-expressions) (search summary)
- A Minecraft Blender rig tutorial starts expressions with the eyebrows and makes the left and right top of the mouth editable separately, with a movable bottom lip. — [Planet Minecraft, "How to Minecraft model & animate in Blender, part 5: facial expressions"](https://www.planetminecraft.com/blog/how-to-minecraft-model-animate-in-blender-part-5---facial-expressions/) (2013; search summary)
- Minecraft rigs expose eye height, size and placement. Flat eyes driven by shape keys follow a "focus" bone, which is a look-at target. — [Apex Hosting rig blog](https://apexminecrafthosting.com/rig-blog/); [Blenderartists thread](https://blenderartists.org/t/minecraft-rig-and-animation/525490) (search summaries)
- Low-resolution pixel textures get blurred by interpolation in Blender unless filtering is set to closest. — [Blenderartists, Minecraft characters help](https://blenderartists.org/t/help-minecraft-animation-characters/684578) (search summary)

### Inferences
- **Refactor `drawFace` into continuous parameters:**
  - `browL/R {y, angle, curl}`
  - `lidTopL/R`, `lidBotL/R` (a lower lid pushing up gives "smug" or "suspicious")
  - `pupil {x, y, scale}`
  - `eyeScale` (wide eyes)
  - `mouth {shape, open, cornerL, cornerR, offsetX}`

  Emotions become presets of these values that blend over 3–6 frames instead of switching in one frame. This enables asymmetry, which is the main comedy asset of simple faces: one raised brow (skeptical), a mouth pushed to one side (smirk), one squinted eye.
- **Add vertical pupil motion and pupil shrink.** Today pupils move only horizontally. "Shocked" pupils already shrink, but shrinking (and growing for "cute" moments) could be animated as an accent.
- **Comic face "specials" as texture overlays** (all cheap 2D canvas drawing): sweat drop, anger vein, spiral or "X" eyes for flop or knockout, blush, gritted teeth, a tear stream, dot eyes ("blank stare" deadpan, a staple of reaction humour). The project's memory note says the anger and shock emotes stay silent; that concerns sound only. These are standard anime/manga-derived conventions; I did not find a single authoritative source for them.
- **Canvas resolution.** A 256 px face texture may look soft in close-ups at 1080×1920. Raise it to 512 px for close shots, or redraw the face only when parameters change, to keep the cost the same.

### Gaps
- I found no current Mine-imator-specific facial acting tutorial.
- I found no breakdown from a top blocky-comedy channel describing its exact face set.

---

## 4. Camera language for comedy: close-ups, reactions, the 180° rule, comedy wide, crash zoom, whip pan, dutch angle, shake, rack focus

### Takeaway
Comedy cinematography alternates between two modes: static, flat, centred "deadpan" framing (Wes Anderson), where stillness sells the joke, and kinetic punctuation such as whip pans, crash zooms and things entering or leaving frame (Edgar Wright). Each move should be motivated by a beat. Our automatic cuts every 2–3 s are content-blind. Cuts should follow story beats instead: cut to the reaction after the line, and keep the camera still on the punchline.

### Cited Findings
- Crash and whip zooms are fast zooms that focus attention. In comedy they heighten absurdity or surprise. They become predictable if used at the same beat every time, and they fail when the reaction or context does not warrant extra attention. — [Wikipedia: Whip zoom](https://en.wikipedia.org/wiki/Whip_zoom); [PremiumBeat, mastering zoom and punch-in](https://www.premiumbeat.com/blog/mastering-zoom-and-punch-in); [Tasteray, zooming in comedy](https://www.tasteray.com/articles/movie-zooming-in-comedy) (search summaries)
- A whip pan blurs the picture into streaks. It can read as comedic or frantic, or it can guide the gaze. In Hot Fuzz, Edgar Wright's whip pans "whip the audience between deadpan faces and absurd action". — [Wikipedia: Whip pan](https://en.wikipedia.org/wiki/Whip_pan); [CineD, whip pans](https://www.cined.com/whip-pans-when-and-why-filmmakers-use-them/) (search summaries)
- Edgar Wright's visual comedy finds humour through framing, camera movement, editing, sound effects and music. His techniques include things entering frame and people leaving frame in funny ways, matching scene transitions, and action synced to music. — [No Film School, Edgar Wright physical comedy](https://nofilmschool.com/2014/05/edgar-wright-physical-comedy-using-cinematography); [PremiumBeat, "8 comedy techniques Edgar Wright does right"](https://www.premiumbeat.com/blog/8-comedy-techniques-edgar-wright-does-right) (search summaries)
- Wes Anderson's comedy framing is symmetrical and centred, flat and head-on against a wall rather than into a corner. It uses tableau shots, top-down inserts, and a still camera or plainly foregrounded movement. — [No Film School, Wes Anderson style guide](https://nofilmschool.com/style-in-wes-anderson-movies); [The Conversation, "The Wes Anderson recipe"](https://theconversation.com/the-wes-anderson-recipe-a-detailed-guide-on-how-to-recreate-the-directors-aesthetic-206886) (search summaries)
- Get the reaction shot, because the payoff depends partly on the response. Wait for the reaction before moving the camera; let the setup land before swinging to the punchline. — [Videomaker, how to create funny videos](https://www.videomaker.com/?p=72054199); [Tasteray, moving camera in comedy](https://www.tasteray.com/articles/movie-moving-camera-comedy) (search summaries)
- In computer animation the camera is often animated "for no good reason". It should behave like a real person filming. — [UW CSE458 cinematography slides](https://courses.cs.washington.edu/courses/cse458/19au/content/projects/project7/resources/cinematography_2019.pdf) (search summary)

### Inferences
- **Beat-driven shot planner** (replacing fixed 2–3 s cuts). Classify each line as setup, punchline or reaction (from script tags or a simple heuristic: the last line of an exchange is the punchline).
  - Setup lines: two-shot or medium, with slow push-ins allowed.
  - Punchline: a locked-off camera framing the speaker, or a comedy wide when the gag is physical.
  - Reaction: cut to the listener's close-up after the line ends and hold 0.6–1.2 s of silence. This is where the take from section 1 plays.

  The 2–3 s cadence can remain as a maximum shot length, not as a rule.
- **Comedy wide / deadpan tableau.** Use a symmetric, centred, frontal wide with both characters and a static camera for awkward-silence beats and for physical gags (falls, flops, shoves). Physical comedy needs the whole body and the space in frame; close-ups hide it.
- **Crash zoom.** Ramp the FOV, or dolly in, over 3–5 frames to a close-up on a shocked or angry reaction. Limit it to at most once or twice per episode so it does not become predictable, as the sources warn.
- **Whip pan as a transition** between the two characters or between locations. Rotate the camera yaw fast over 4–6 frames and add a directional blur on those frames only: one full-screen pass of 8–12 taps along x, costing roughly the same as the current 13-tap bokeh, and only during the whip.
- **Handheld shake.** Use smoothed noise on camera position and rotation (amplitude about 0.5–1°) only on impact or chaos beats (shove, flop, jump landing) as a trauma value that decays over about 0.3 s, never constant. Negligible cost.
- **Dutch angle.** Roll the camera 8–15° for a "something is off" or embarrassment beat, or a low dutch for Brutus intimidation. Use it rarely.
- **Rack focus.** The Bokeh pass already exists. Animate `focus` from the speaker to the listener over 8–12 frames on a reaction cut-in, so there is no cut. This costs nothing beyond the existing pass.
- **180° rule.** Keep the camera on one side of the line between Bix and Brutus within a scene, so Bix stays screen-left and Brutus screen-right. Only cross it with a visible camera move, or deliberately at a scene break. The current shot types (top, contact, low) are probably chosen without respect for the axis. This is standard film grammar; no single source was captured in this session.

### Gaps
- No reliable source on shots per minute or average shot length in top animated comedy shorts was found in this session. The parallel research on blocky shorts (task #12) may cover it.
- No source specific to animation (rather than live action) on crash-zoom and whip-pan use was found.

---

## 5. Lighting and look: what makes blocky renders look premium, and what is cheap in software GL

### Takeaway
The cheapest premium upgrades are in the shading model, not post effects:
- wrapped or half-Lambert diffuse with a warm-tinted terminator, or a 2–3 band toon ramp;
- a fresnel rim term on characters;
- only one shadow-casting light;
- coloured fill and "bounce" accent lights;
- faked contact and ambient occlusion with baked gradients or blob shadows.

Screen-space AO is the most expensive candidate on CPU. If used at all, it should be N8AO or GTAO at half resolution with few samples.

### Cited Findings
- **Valve, TF2 "Illustrative Rendering".** A diffuse light-warping function implemented as a 1D lightwarp texture gives high-contrast shading with red-tinged terminators. Half-Lambert (cos·0.5 + 0.5, squared) wraps light further around the form. A directional "ambient cube" supplies indirect light. Rim highlights, rather than dark outlines, emphasise silhouettes. — [Mitchell, Francke, Eng, SIGGRAPH 2007 course notes](https://www.advances.realtimerendering.com/s2007/Mitchell-IllustrativeRenderingInTF2(Siggraph07%20Course%20Notes).pdf); [Mitchell, "Shading in Valve's Source Engine" 2006](https://advances.realtimerendering.com/s2006/Mitchell-ShadingInValvesSourceEngine.pdf); [Valve Developer Wiki: Lightwarp](https://developer.valvesoftware.com/wiki/Lightwarp) (search summaries; the PDFs could not be fetched in this session)
- **Blender Studio, "Wing It!".**
  - Nearly every character had a rim light to lift it off the background.
  - Outlines rendered on a separate layer could be lit separately for stylised rims.
  - Environment accent lights created colour casts, gradients and fake bounce light.
  - The sun key was usually the only light casting shadows.

  — [Blender Studio, shading and rendering of Wing It!](https://studio.blender.org/blog/shading-and-rendering-of-wing-it); [Wing It! from concept to render](https://studio.blender.org/blog/wing-it-from-concept-to-render/) (search summaries)
- Three-point lighting for a cube-craft figure: key neutral or slightly yellow, rim bluish, plus fill. — [Tutkit, Blender lighting for a Cubecraft figure](https://www.tutkit.com/en/text-tutorials/28187-blender-lighting-learn-light-setup-for-your-cubecraft-figure) (search summary)
- Minecraft skin renders: AO with lower light strength suits profile images; no AO with stronger light suits banners and thumbnails. — [Planet Minecraft, skins render practice](https://www.planetminecraft.com/blog/minecraft-skins-render-practice/) (search summary)
- Stylised shadows under arms, necks and folds read like AO and cannot come from diffuse shadowing alone. — [B. J. Ayers, Genshin NPR shader blog](https://bjayers.artstation.com/blog/category/5) (search summary)
- **Three.js toon pieces.**
  - `MeshToonMaterial` takes a `gradientMap` whose texture needs `NearestFilter` for hard bands.
  - The `OutlineEffect` addon works only with WebGLRenderer, and it outlines objects regardless of material, though it is intended for toon. (One search summary claimed it outlines only toon materials. The official docs page was not fetched, so treat that as unverified.)
  - An inverted hull is a cheap outline; an edge-detect post pass is more precise.

  — [Three.js docs: OutlineEffect](https://threejs.org/docs/pages/OutlineEffect.html); [MeshToonMaterial docs](https://neofixer.arizona.edu/css/CSSOrbit/asteroidJS/three/docs/api/en/materials/MeshToonMaterial.html); [discourse: MeshToonMaterial shading contrast](https://discourse.threejs.org/t/meshtoonmaterial-shading-contrast/21260) (search summaries)
- **Fresnel rim on built-in Three.js materials.** Patch them through `onBeforeCompile` by string-replacing `#include <...>` shader chunks. The usual rim term is `rim = 1.0 - max(0.0, dot(viewDir, normal))` raised to a power. — [discourse.threejs.org, "Fresnel Shader or similar effect"](https://discourse.threejs.org/t/fresnel-shader-or-similar-effect/9997); [discourse: emissionMap + fresnel](https://discourse.threejs.org/t/material-with-emissionmap-and-fresnel-shader/6223) (search summaries)
- **AO cost ranking in Three.js.**
  - GTAOPass is better quality than SSAOPass but more expensive; SAOPass and GTAOPass are both "more expensive" than SSAOPass.
  - N8AO looks clean with about 6 samples, whereas the old SSAO needs more than 20.
  - N8AO's half-resolution mode gives roughly a 2–4× speed-up.
  - N8AO is third-party, not part of Three.js core.

  — [Three.js docs: SSAOPass](https://threejs.org/docs/pages/SSAOPass.html); [GTAOPass](https://threejs.org/docs/pages/GTAOPass.html); [N8AO README](https://github.com/N8python/n8ao); [discourse: best SSAO](https://discourse.threejs.org/t/best-ssao-that-is-on-par-with-sketchfab-quality-performance/54284.md) (search summaries)
- **Our own measurement (from code, not the web).** A 41-tap full-screen bokeh cost about 60 % of a frame in SwiftShader; reducing it to 13 taps cut that to about a third. — `/home/user/auto-shorts/engine3d/world.js` comment near line 1532

### Inferences (with cost estimates relative to our ~0.45 s per frame)
- **(Cheap, about +0–3 %) Wrap or half-Lambert plus a warm terminator on characters.** Patch `MeshStandardMaterial` with `onBeforeCompile` (or move characters to `MeshToonMaterial` with a 3-step `gradientMap`: shadow tint about 60 % brightness, slightly warmer or redder than the lit colour). This gives the TF2 / "Roblox ad" look where boxes read as clean planes. Box faces have constant normals, so banding is crisp with no artefacts. The shader is per-pixel but trivial.
- **(Cheap, about +1–2 %) Fresnel rim on characters only.** On boxes, the fresnel only lights faces seen at grazing angles, so it acts like edge highlighting. Combine it with the existing blue rim DirectionalLight, or mask it to the side facing away from the key. Pass it through `onBeforeCompile`.
- **(Cheap, about 0 %) Light design.**
  - Keep one shadow caster: the sun already is.
  - Make the hemisphere sky and ground colours set-specific (a warm floor bounce for the apartment, cool for the street).
  - Add 1–2 non-shadow "accent" PointLights to fake bounce (for example warm under the characters from a wooden floor).
  - Keep characters 10–20 % brighter or more saturated than the set, so they separate. This is a staging principle consistent with Wing It!'s rim lift.
- **(Cheap, about 0 %) Fake AO.**
  - Bake vertex-colour or texture gradients that darken the bottoms of walls and furniture and the corners of rooms.
  - Put a soft dark blob decal under each character's feet and under props, in addition to the shadow map, to anchor contact.
  - Darken the bottom 15 % of each limb box slightly (a vertex-colour gradient), giving built-in "AO" at joints, the sleeve-cuff effect.

  These give most of the AO look for free.
- **(Expensive, about +40–100 % per frame) Real SSAO.** SSAOPass needs more than 20 samples per pixel at 1080×1920. Based on our bokeh measurement (13 taps was still a large share of the frame), expect at least a 0.3 s per frame increase for SSAO or GTAO at full resolution. N8AO in half-resolution "Performance" mode is the only realistic option; estimate +0.1–0.2 s per frame. These are untested estimates; measure on one shot first. The fake-AO techniques above are likely enough for flat box geometry.
- **(Medium, about +10–20 %) Bloom.** UnrealBloomPass does several downsample and blur passes; at reduced resolution the cost is moderate. It is only worth it for practical lights (neon signs on the street set, gym lights). Optional.
- **Outlines.** The inverted hull is already the cheapest correct choice. Improvements:
  - Scale thickness with camera distance so lines stay about 2–3 px at 1080 width; constant world-space thickness makes them chunky in close-ups and thin in wides.
  - Colour outlines a dark version of the object's colour rather than near-black; the sets will look softer and more premium.
  - Consider outlines only on characters and key props, not set geometry, so the characters pop.
- **Texture detail on blocky characters.**
  - Add small 2D canvas detail: fabric noise, seams, a printed logo on Bix's hoodie, a subtle gradient (lighter top, darker bottom) on each body box.
  - Use `NearestFilter` only if a pixel-art look is wanted; otherwise linear filtering at 128–256 px.
  - Gradients on boxes are the single most-used trick in polished Roblox and Minecraft renders. This is my observation; no citable source was found.
- **Set dressing density.** No source was found. Inference: the props in the background of a medium shot should create 3 depth layers (foreground occluder, mid characters, background wall with frames or shelves), and the depth of field should separate them.

### Gaps
- No measured frame-time benchmarks of Three.js AO or bloom passes on SwiftShader were found. All cost numbers above are estimates extrapolated from our own bokeh measurement.
- Could not fetch the TF2 paper for exact rim formulas.
- No authoritative source on set-dressing density for blocky shorts.

---

## 6. Physicality: weight, secondary motion, cloth and hair bounce, squash and stretch on blocky rigs, contacts, props

### Takeaway
Weight comes from timing, volume-preserving squash and stretch at impacts, and overlapping secondary parts that lag the main motion. Box rigs can do all three by scaling boxes non-uniformly and by adding small spring-driven sub-parts (hood, strings, cap brim, belly or pec box, held props). These are cheap procedural additions on top of the existing springs.

### Cited Findings
- Volume preservation is "the most important rule" of squash and stretch: a stretch along X must come with a squash in Y and Z. — [Lasseter, "Principles of traditional animation applied to 3D computer animation"](https://courses.cs.washington.edu/courses/cse557/08wi/projects/animator/linkedItems/lasseter.pdf); [SIGGRAPH HyperGraph: squash and stretch](https://education.siggraph.org/static/HyperGraph/animation/character_animation/principles/squash_and_stretch.htm) (search summaries)
- Overlapping action means parts follow in turn after the lead part starts the move (eyes lead the head). Secondary action means simultaneous supporting motions, such as arms swinging during a walk. — [UW CSE457 animation principles](https://courses.cs.washington.edu/courses/cse457/01sp/lectures/16-animation-principles.pdf) (search summary)
- Follow-through and drag on non-animated parts (cloth, fat bellies) can be done procedurally at runtime. — [Game Developer, "The 12 principles of animation in video games"](https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games) (search summary)
- Overdoing squash and stretch causes cartoony distortion, and extreme squashes need appropriate topology. — [Creative Bloq, "10 ways to create more expressive character rigs"](https://creativebloq.com/advice/10-ways-to-create-more-expressive-character-rigs) (search summary)
- A "Squishy Box Rig" is a recognised tutorial subject (Modo 12-principles series). Scale-only squash and stretch is limited compared with deforming rigs. — [Digital Production, 12 principles in Modo](https://digitalproduction.com/2014/11/11/die-12-animationsprinzipien-in-modo-erklaert/); [School of Motion squash-and-stretch rig](https://www.schoolofmotion.com/blog/squash-and-stretch-rig-in-after-effects) (search summaries)

### Inferences
- **Whole-body squash and stretch at contact events, as a scale on the hips group with volume kept.** For example, a jump landing: frame 0 at scaleY 0.85 and scaleXZ 1.08, back to 1.0 over 4–6 frames with a small overshoot (1.03). Take-off: stretch to 1.1. Limit it to ±15 % to stay "blocky but alive". The head can squash a little less than the body so the face stays readable.
- **Secondary parts with springs:**
  - Bix's hood box and hoodie strings: 2 small boxes with pendulum springs driven by torso acceleration.
  - Brutus's chest or pec box: a vertical spring jiggle on flex, jump and shove.
  - Any cap, hair tuft or backpack.

  Each is about 1–3 extra boxes, so render cost is negligible.
- **Weight differences between characters.**
  - Brutus (heavy): longer anticipations, slower accelerations, bigger squash on landing, camera shake on his landings or stomps.
  - Bix (light): quicker, snappier, more overshoot.

  Encode these as per-character multipliers on timing and spring stiffness.
- **Contacts and props.**
  - Lock feet with IK during plants (already done for contacts), and add 1–2 frames of "impact compression" when hands hit (high-five, shove, pat): both hands stop dead, the bodies recoil.
  - Props should carry inertia: they lag the hand by a spring and settle after the hand stops.
  - A "hit" frame should coincide with a sound effect and a micro camera shake.

### Gaps
- No source specific to blocky-character squash-and-stretch limits was found; the ±15 % figure is my judgement.

---

## 7. Prioritised implementation list (synthesis for the engine)

### Takeaway
The highest-impact, lowest-cost changes are in acting and face (visemes, face parameters, takes, holds) and in beat-aware camera. The look upgrades (wrap or toon shading, rim fresnel, fake AO) are cheap. Real SSAO is the only clearly expensive item and is likely unnecessary.

### Cited Findings
- Head motion synced to dialogue reduces reliance on exact mouth shapes. — [Pluralsight lip sync tips](https://www.pluralsight.com/resources/blog/software-development/proven-tips-animating-believable-lip-sync)
- Eye darts and blinks communicate more than almost anything else. — [Animation Mentor](https://www.animationmentor.com/?p=10065)
- Rim light on characters plus a single shadow caster is studio practice for stylised films. — [Blender Studio Wing It!](https://studio.blender.org/blog/shading-and-rendering-of-wing-it)
- SSAO and GTAO are the costly AO options; N8AO at half resolution is the efficient one. — [Three.js GTAOPass docs](https://threejs.org/docs/pages/GTAOPass.html); [N8AO](https://github.com/N8python/n8ao)

### Inferences
Each item gives its estimated render cost and effort.

1. **Text-driven visemes (Rhubarb A–H plus X)** from ElevenLabs alignment and CMUdict (English) or letter rules (Portuguese). Shift 1–2 frames early, hold at least 2 frames, scale jaw by loudness, add a jaw and head-nod accent on stressed vowels. *Cost 0; effort about 1–2 days.*
2. **Parametric face** with independent and asymmetric brows, upper and lower lids, pupil x/y and size, and mouth corners. Emotions become blendable presets; add comic overlays (sweat, vein, X eyes, dot eyes, blush). *Cost 0; effort about 1 day.*
3. **Eye and blink timing rules:** darts of 1–2 frames, a blink on large darts and head turns, emotion-dependent blink speed, brows lagging eyes by 2–4 frames. *Cost 0; effort hours.*
4. **Beat-aware shot planner** (setup, punchline, reaction). Reaction close-up held after punchlines; comedy wide for physical gags; respect the 180° line; maximum shot length instead of a fixed cut cadence. *Cost 0; effort about 1–2 days.*
5. **Take and double-take acts plus a timing layer:** anticipation, accent, settle; an overshoot moving hold; freeze-after-snap; a small action after a big anticipation. *Cost 0; effort about 1–2 days.*
6. **Look:** wrap or half-Lambert, or a 3-band toon ramp with a warm terminator on characters; fresnel rim; per-set hemisphere colours; non-shadow bounce accent lights; outline thickness compensated for distance and tinted. *Cost about +2–5 %; effort about 1 day.*
7. **Fake AO and contact:** blob shadows under feet and props, gradient-darkened box bottoms, baked corner darkening in sets. *Cost about 0; effort hours.*
8. **Camera punctuation (each used sparingly):** crash zoom on shock, whip pan with directional blur on transitions, impact shake as a decaying trauma value, rack focus on reaction cut-ins, an occasional dutch. *Cost about 0, or +~20 % on whip frames only; effort about 1 day.*
9. **Squash and stretch with volume kept** on jumps, landings and impacts; spring-driven secondary parts (hood, strings, pecs, props); per-character weight multipliers. *Cost 0; effort about 1 day.*
10. **Smears and multiples** on fast limb motion (1–2 frames). *Cost 0; effort hours.* Optional **stepped body animation on twos** (mouth on ones) for a crisp "stop-motion" feel. This could also cut render time on static-camera stretches by reusing frames.
11. **Optional and expensive:** N8AO in half-resolution performance mode (estimated +0.1–0.2 s per frame), or bloom for neon on the street set (+10–20 %). Measure on one shot before adopting.

### Gaps
- None of the cost percentages have been benchmarked in our SwiftShader setup. They are estimates anchored to the measured bokeh cost noted in `world.js`.
- Shot-variety statistics (cuts per minute) for top animated comedy shorts were not found in this session.
