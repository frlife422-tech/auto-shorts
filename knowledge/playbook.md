# Bix & Brutus — production playbook

The rules every new episode is written and rendered against. Each rule says where it comes from:
**[research]** = outside sources (links at the bottom), **[ours]** = learned from our own videos
(see `performance.csv` and `learnings.md`). When our own numbers disagree with research, ours win.

## 1. Script
- **Hook in the first 1–2 s** [research]: the first line is a shout, a question or an absurd claim, never a greeting.
  The hook banner (episode `hook`) states the conflict in ≤ 9 words. Formulas in `hooks.json`.
- **One conflict, one escalation ladder, one payoff.** Bix wants the easy way, Brutus wants the hard way;
  each exchange raises the stakes; the payoff flips who wins.
- **A new beat every ~2 s** [research: visual change every 1.5–2 s; under ~1.2 s reads as noise]:
  lines of 1–3 s, max ~4 s. The engine sub-cuts lines longer than 3 s (speaker → listener reaction → speaker).
- **Physical comedy in every line block** [research + ours: the push-up "huss" episode was the best one]:
  give a body action (`act`) to the speaker *and* a reaction (`react_act`/`react`) to the listener.
- **Ending loops into the start** [research: rewatches]: the last line should make the first line make sense again,
  or cut mid-action so a replay feels seamless. Write the ending first.
- **≥ 61.5 s with content, not padding** (TikTok Creator Rewards needs > 1 min). ~22–24 lines, **≥ 880 characters
  of dialogue per language** [ours: since 2026-12-06 pauses are cut, the voices run ~13.7 chars/s incl. gaps, so
  820 chars ≈ 61.5 s]. The render prints a WARNING when silence has to pad the end.
- **Near-continuous dialogue** [ours: owner, 2026-12-06 — gaps make people swipe; research: pace carries comedy more
  than the line]: 0.06 s between lines, pauses inside a line cut to ≤ 0.25 s, `"pause"` (after a line) capped at 0.35 s
  and used only as a comic beat before a punchline. Comedy timing comes from short lines and quick back-and-forth.
- **Series**: a cliffhanger end card per episode (`"cta": {"en": "PART 3? FOLLOW!", ...}`); the next part gets
  `"priority": true` so the daily run renders it first.
- **Portuguese is written, not translated** [owner, 2026-12-07: some PT lines sounded odd]: write each PT line as a
  Brazilian would say it, keeping the joke, not the English words. Avoid calques ("Não é assim que X funciona",
  "dar de ombros com confiança", "sócio" for a gym member → "aluno"); keep one form of address (`você`, never mixed
  with `teu`/`tu`); everyday slang where it fits (tá duro, bora, shape, boleto); use the full tense ("Paguei com o
  MEU cartão", not "Paga com"). Read every PT line out loud before it goes in the queue.
- Money = humour only (being broke, rent, payday). Never investing or financial advice.
- Memes: use the *format* (a catchphrase, a rhythm like "huss huss huss"), never copyrighted audio or characters.

## 2. Acting (engine `act` values)
talk, point, flex, curl, squat, lift (barbell), run (treadmill / jogging), shrug, angry, shocked, jump, facepalm, sit, sit_eat, phone, plank, pushup, flop, walk(auto), idle.
- **Contacts** (the speaker walks up and touches the other; the other reacts automatically): `highfive`, `pat`
  (hand on shoulder), `shove` (knock-back; add `"react_act": "flop"` to make them fall). 1–2 per episode, on the
  line that *is* the beat. See `animation_techniques.md`.
- Locations (`"set"`): `apartment` (marks: couch, gym, tv, floor, door…), `gym` (treadmill, treadmill2, rack, bench,
  mirror, dumbbells), `street` (atm, shop, bank, bench, lamp). left/right/center/floor/door exist everywhere; old names
  map to the closest spot. See `style_research.md` for why.
- Seasonal episodes: `"not_before": "YYYY-MM-DD"` keeps them out of the daily queue until that date.
- Change `mark` (left, right, center, couch, gym, floor, door, tv) to make characters cross the room; the engine
  plans a path around the furniture and makes them stand up first when they were sitting or lying.
- Repeating the same `act` on the next line keeps the animation going (no restart).
- `shocked` lines get: hop with squash/stretch, "!" pop-up (**silent** [ours: the owner disliked its sound, removed 2026-12-05]), zoom punch, close-up. Use 2–4 per episode, not more.
- `angry` → anger vein, **no sound** [ours: the owner found the steam whistle grating, removed 2026-12-05]; `sad` → sweat drop + gulp; `flex` → sparkle; `shrug` → "?"; money words → "$" + cash register.
- Extra pop-ups and sounds per line: `"fx": [{"kind": "money|heart|zzz|sparkle|question|sweat|anger|shock", "who": "bix", "at": 0.4}]`,
  `"sfx": "scratch"` or `[{"name": "trombone", "at": 1.2}]`. Library: see `assets/sfx/` (`tools/make_sfx.py`).

## 3. Editing / sound
- Voices reviewed locally can be kept in `voices/<id>/<lang>/` (mp3 + json): the daily run reuses them (no credits,
  same audio as the preview).
- Whoosh on the first cut after the hook; SFX on every physical gag; record scratch / sad trombone for a flop moment.
- Music under the voices, ducked by sidechain compression (louder in the gaps, quiet under words).
- Captions word by word, active word yellow, never covering faces (top third is the hook banner, centre is captions).
- Zoom punches on the first shouted word of a line (at most one every 1.5 s).
- Camera never tight on someone walking; push-ups/planks are framed side-on and whole-body.

## 4. Publishing
- 1 video/day per language: EN on YouTube + TikTok + Instagram, PT only on the PT YouTube channel.
- Title = the conflict as a question or a claim, ≤ 60 chars, 1 emoji max. 3–5 hashtags.
- TikTok: Personal account, "AI-generated" label on, trending sound at 5–10 % volume.
- Post at the time the analytics show the audience online (fill in `learnings.md` once there are 2 weeks of data).

## 5. The learning loop
1. Every episode carries `tags` (theme, format, gag types, meme) so results can be grouped.
2. `tools/fetch_stats.py` (weekly workflow) appends views/likes/comments per platform to `performance.csv`.
3. Every ~10 episodes: compare tags by views per day and average view %; write the conclusions to `learnings.md`
   and move the winning formats up in `topics.json` (status `next`).

## Sources
- Visual change every 1.5–2 s, below 1.2 s = noise: https://aibrify.com/en/blog/youtube-shorts-retention-curve-playbook
- Pattern interrupt in the first 1.5 s: https://www.opus.pro/blog/youtube-shorts-hook-formulas
- Retention / length data: https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention
- Loops, rewatches (and their limits): https://vidiq.com/blog/post/double-youtube-watch-time-looping-shorts ,
  https://www.capcut.com/create/short-form-video-loop-count , https://fliki.ai/blog/youtube-shorts-algorithm-explained
- January gym-rush meme formats: https://www.tiktok.com/discover/january-1st-gym-memes?lang=en ,
  https://www.tiktok.com/discover/crowded-gym-new-years
- Animation principles used in the engine (anticipation, squash & stretch with constant volume, overshoot,
  secondary motion): the classic "12 principles of animation" (Thomas & Johnston, *The Illusion of Life*).
