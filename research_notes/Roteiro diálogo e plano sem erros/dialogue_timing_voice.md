# Dialogue timing and AI voice delivery for Bix & Brutus (state as of 2026-12-07)

Scope note: this complements `reports/Melhorias de qualidade Bix e Brutus.md`, which already proposes a `punch` tag (0.4–0.6 s beat before the punchline, raising `MAX_PAUSE` only for punchlines), held reaction shots, and visemes from the ElevenLabs alignment. None of that is repeated here except where new evidence changes it.

Research constraints that affect confidence: in this session `elevenlabs.io`, `pmc.ncbi.nlm.nih.gov` and most other sites could not be fetched (network allowlist). ElevenLabs API facts below were verified from the **official ElevenLabs Python SDK v2.81.0** (downloaded from PyPI on 2026-12-07; its docstrings are generated from ElevenLabs' API definition), and the rest from search-engine summaries of the official pages. Anything not verified that way is labelled.

Measurements of the current pipeline (done here on `voices/0012/{en,pt}/*.json`, the kept ElevenLabs takes for episode 0012, i.e. after `TEMPO` and `_tighten`):

| | EN Bix (Will) | EN Brutus | PT Bix (João Pedro, after atempo 1.15) | PT Brutus |
|---|---|---|---|---|
| median words/min (first word start to last word end) | 179 | 184 | 185 | 164 |
| median chars/s of script text | 16.3 | 15.5 | 16.2 | 14.9 |

- Effective silence between lines (tail kept + `LINE_GAP` 0.06 + next clip's lead-in, from alignment timestamps): EN median **0.15 s** (range −0.05 to 0.85 s), PT median **0.19 s** (range −0.07 to 0.49 s). Word gaps inside a line: p90 0.09–0.12 s, max 0.21–0.24 s.
- Script size: episodes 0004–0012 are 888–951 chars (EN) and 879–1,004 chars (PT), 21–28 lines. Each line also carries a default emotion tag (`[excited] `, `[annoyed] `…, ~10–12 chars), which ElevenLabs bills as text.

---

## 1. Turn-taking research: what gap between turns, how often overlap, and should the gap vary per line type?

### Takeaway
Real conversation targets a gap of roughly 0–200 ms (mode ~200 ms; medians 0 ms in English, +100 ms across 10 languages), with most transitions between ~100 ms of overlap and ~500 ms of gap. Gaps carry meaning: long gaps (≥ ~700 ms) are heard as a coming "no"/disagreement, so a fixed 0.06 s gap is close to the natural median but flattens the meaning that timing carries. The gap should vary per response type, within tight bounds.

### Cited Findings
- Stivers et al. 2009 (PNAS 106(26):10587–10592), 10 languages: all languages avoid overlap and minimise silence between turns; language means differ within ~250 ms of the cross-language mean; the same factors explain within-language variation in response speed in every language — [PubMed](https://pubmed.ncbi.nlm.nih.gov/19553212/)
- Typical gap ~200 ms overall; Danish ~470 ms (slowest), Japanese ~7 ms (fastest) (means) — [National Geographic summary](https://www.nationalgeographic.com/science/article/pregnant-pauses-and-rapid-fire-how-do-different-cultures-take-turns-to-talk)
- Medians from the same paper: 0 ms for English, Japanese, Tzeltal, Yélî-Dnye; +300 ms for Danish, ‡Ākhoe Hai‖om, Lao; cross-linguistic median +100 ms. Portuguese was not in the sample. — [Language Log quoting the PNAS paper](https://languagelog.ldc.upenn.edu/nll/?p=7997)
- Levinson & Torreira 2015 (Frontiers in Psychology 6:731): corpus studies place most turn transitions between ~100 ms of overlap and ~500 ms of gap (a gap of one to three syllables); following Sacks et al. 1974, overlaps are common but brief — [Frontiers](https://www.frontiersin.org/articles/10.3389/fpsyg.2015.00731/full)
- Heldner & Edlund 2010 (Journal of Phonetics 38(4):555–568): turn-taking is generally less precise than conversation-analysis claims; gaps and overlaps are widely spread rather than all near zero. With a 500 ms silence threshold only about half of all gaps were caught (51.1% Swedish, 47.5% HCRC map task) — [UvA copy](https://staff.fnwi.uva.nl/r.fernandezrovira/teaching/cosp/cosp2016/docs/HeldnerEdlund2010.pdf)
- Kendrick & Torreira 2015 (Discourse Processes): only at transitions of **≥700 ms** did dispreferred responses (refusals, disagreements, non-answers) clearly outnumber preferred ones; the most frequent cases of each type did not differ much in timing (195 responses, telephone corpora) — [White Rose eprint](https://eprints.whiterose.ac.uk/116177/)
- Listeners revise their expectations as a response is delayed (a late answer is increasingly heard as a "no") — [Bögels et al., White Rose](https://eprints.whiterose.ac.uk/144258/1/Conversational_expectations_get_revised_as_response_latencies_unfold.pdf)

### Inferences
- [INFERENCE] The current pipeline is not actually slow between lines: measured effective silence is ~0.15 s (EN) and ~0.19 s (PT), already inside the natural 0–200 ms band. What feels "robotic" is more likely (a) **sameness**: every transition is the same length, with no overlaps and no meaningful long gaps; (b) each line is generated in isolation, so prosody resets at every line (each line starts "fresh" in pitch and energy); (c) the per-line emotion tag makes every line open at the same intensity.
- [INFERENCE] Proposed gap table (silence from last voiced frame of line N to first voiced frame of line N+1, measured by energy, not by alignment):
  - Quick-fire answers, agreements, "Go, go, go!", insults that land on top of the last word: **−0.15 to 0.0 s** (overlap/latch). Use on at most ~2–4 transitions per episode (overlaps are "common but brief", Levinson & Torreira).
  - Normal answer or continuation: **0.08–0.20 s** (the conversational mode).
  - Surprised/outraged reply ("You ran four METERS!"): **0.0–0.10 s**. A shock reply comes fast.
  - Reluctant reply, excuse, disagreement, deadpan ("Who made that rule?"): **0.35–0.7 s**. A long gap signals a "no" before it is said (Kendrick & Torreira); that is the joke for Bix's lazy excuses.
  - Beat before a punchline: keep the existing report's 0.4–0.6 s `punch` proposal; this research agrees with it (≥0.5 s is perceived as a marked, meaningful delay).
  - Same speaker continuing (two consecutive Bix lines, as in 0012 lines 4–5): 0.25–0.4 s, since it is a within-turn pause rather than a turn change.
- [INFERENCE] Add ±20–40 ms random jitter, seeded per episode, so no two transitions are identical; keep the episode's median gap ≈0.12–0.18 s so the overall feel stays "almost continuous" as the owner asked (memory note `feedback_keep_studying_continuous_dialogue.md` says dialogue must feel continuous; that note was read from the user's memory index, not opened).
- [INFERENCE] Brazilian Portuguese: no Stivers-type number exists for pt-BR. Treat EN and PT with the same table; do not invent a cultural offset.

### Gaps
- Exact per-language means from Stivers et al. (e.g., English mean) could not be confirmed because the PNAS full text could not be fetched; a "236 ms English" figure circulating online could not be verified.
- The share of transitions that are overlaps in Heldner & Edlund (often quoted as ~40%) could not be verified from accessible text.
- No peer-reviewed study was found on gap timing specifically in scripted or animated comedy; comedy-specific values above are inferences built from conversation-analysis data plus the existing report's comedic-timing sources.

---

## 2. How professional animation/dubbing dialogue editors build conversations

### Takeaway
Most animation records each voice separately (as this pipeline does) and builds overlaps, pace and "conversation" in the edit by sliding tracks; ensemble recording gives better chemistry but less control. The editor's tools are the same ones this pipeline can automate: overlaps, a continuous bed under the dialogue, and deliberate rather than uniform pauses.

### Cited Findings
- Recording voices one at a time is easier to edit, while recording actors together often gives natural overlapping dialogue — [LinkedIn Learning/Lynda course "When to record actors together"](https://www.lynda.com/Video-tutorials/When-record-actors-together/647682/708459-4.html)
- With tracks kept separate, editors "slide them a little later or earlier" in the edit — [StudentFilmmakers on animated audio](https://www.studentfilmmakers.com/news/051809_animatedaudio.shtml)
- Gargoyles (Disney TV animation) production: they could not overlap dialogue in the booth, "so sometimes we'd edit to create that overlapping effect" — [Station Eight Ask Greg Q&A](https://www.s8.org/gargoyles/askgreg/search.php?qid=2735) (practitioner Q&A, not a formal source)
- Ensemble sessions are valued for comedy: e.g., Burt Reynolds and Dom DeLuise recorded together for *All Dogs Go to Heaven* — [TV Tropes "Voices in One Room"](https://TVTropes.org/pmwiki/pmwiki.php/Main/VoicesInOneRoom) (low-authority source); the course above warns that separately recorded reads can sound "boxy… and disconnected"
- Animation is traditionally animated to a pre-recorded dialogue track ("pre-lay"), so the edited voice timing drives the animation — [TV Tropes](https://TVTropes.org/pmwiki/pmwiki.php/Main/VoicesInOneRoom)

### Inferences
- [INFERENCE] The pipeline cuts every lead-in/tail to 50 ms and every inner pause to ≤0.25 s, and mixes lines over pure digital silence. In dialogue editing practice (general knowledge, not verified in this session), gaps are filled with room tone/ambience so cuts are not heard as "drops to zero". Since the music bed is sidechain-ducked under voices (`render3d.py`: `sidechaincompress threshold=0.015 ratio=6 attack=20 release=400`), the music partly hides this. A quiet set-specific ambience bed (gym hum, street) at about −40 to −35 LUFS would remove "dead-air" moments in music-free stretches.
- [INFERENCE] Overlaps in a mono mix need care: when line N+1 starts 100–150 ms before line N ends, duck line N's tail by ~6 dB with a short fade (≈60–100 ms) so the incoming line is intelligible. The captions/viseme code must accept overlapping `start/end` (the current `ln["start"] - 0.05 <= t <= ln["end"] + LINE_GAP` lookup in `render.py` assumes one active line at a time).
- [INFERENCE] "Pre-lap"/J-cut (the next speaker's audio starting just before the camera cuts to them) is a picture-edit choice: the camera/shot planner should cut to the new speaker ~2–4 frames **after** their first syllable, not on it. This makes even non-overlapped dialogue feel like it flows.
- [INFERENCE] Breaths: eleven_v3 may generate audible breaths at line starts; `_tighten` treats them as "voiced" if above −30 dB. Keep them (they make lines sound connected), except before a hard-latched overlap.

### Gaps
- No authoritative published standard (e.g., MPSE guidance) for dialogue gap lengths in animation was found; the sources are practitioner advice.
- Room-tone level recommendations above are general practice, not from a source fetched here.

---

## 3. ElevenLabs as of December 2026: models, Text-to-Dialogue, tags, speed, stitching, cost

### Takeaway
Two major changes since the pipeline was built: (1) **Eleven v4** (released 2026-09-28) is the current flagship, with improvements reported especially for Brazilian Portuguese, and it is served **only through the Text-to-Dialogue API**; (2) Text-to-Dialogue now has an official **with-timestamps** endpoint that returns character alignment plus per-speaker `voice_segments`. Generating the whole conversation in one or a few dialogue requests is the most direct way to get continuous prosody and real reactions, at roughly the same credit cost per character, but with a costlier retake model and some timestamp-accuracy caveats.

### Cited Findings
**Models**
- Eleven v4 and Eleven v4 Turbo released 2026-09-28; 90+ languages (v3 ~70); biggest improvements noted in Japanese, **Brazilian Portuguese**, Mandarin and Cantonese — [TechCrunch 2026-09-28](https://techcrunch.com/2026/09/28/elevenlabs-new-v4-speech-model-supports-more-expression-control-and-90-languages/); model IDs `eleven_v4` (audiobooks/voiceovers) and `eleven_v4_turbo` (real-time) — [eesel.ai](https://www.eesel.ai/blog/eleven-v4) (secondary)
- Official SDK v2.81.0 lists model families `v3_conversational`, `v4`, `v4_turbo`, and a `clone_strength` voice setting that "applies only to professional voice clones fine-tuned for the selected v4 model" — ElevenLabs Python SDK 2.81.0 (`types/tts_model_family.py`, `types/voice_settings.py`, from [PyPI](https://pypi.org/project/elevenlabs/))
- Eleven v4 and v4 Turbo are available only through the Text-to-Dialogue API; the regular TTS websocket rejects them with HTTP 400 — [LiveKit PR #7516](https://github.com/livekit/agents/pull/7516) and [Micdrop](https://micdrop.dev/blog/eleven-v4-turbo-voice-agent) (third-party integrators; consistent with SDK model lists)
- Eleven v3 and v4 do not support SSML `<break>` tags; pauses and pacing are controlled with audio tags, punctuation (ellipses) and text structure — [ElevenLabs best practices](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices)

**Text-to-Dialogue API (verified in official SDK 2.81.0 docstrings, `text_to_dialogue/client.py`)**
- Endpoints: `convert`, `stream`, `convert_with_timestamps`, `stream_with_timestamps` (`POST /v1/text-to-dialogue[/stream][/with-timestamps]`)
- `inputs`: list of `{text, voice_id}`; max **10 unique voice IDs**; "keep the total character count across all `inputs[].text` values at or below **2,000 characters per request**. Longer requests can terminate early in streaming responses or return a validation error."
- `settings`: `stability`, `similarity`, `clone_strength` (no `style`, no `speed` field in dialogue settings)
- `language_code` (ISO 639-1) to force language and normalization; `seed` (best-effort determinism); `apply_text_normalization` auto/on/off; up to 3 pronunciation dictionaries
- Continuity: `previous_text` / `future_text` (**max 100 chars each**, "not supported by every model") and `previous_request_ids` / `next_request_ids` (**max 3 each**), "used to condition the model for continuity when splitting a large task into multiple requests"
- `audio_effects` (new): filter preset, `distance`, reverb `environment_id` + `send_level`, `background_noise_id`, `pan`; "Effects don't change the cost of the request"
- With-timestamps response: `alignment` and `normalized_alignment` (per character) plus `voice_segments[]` with `voice_id`, `start_time_seconds`, `end_time_seconds`, `character_start_index`, `character_end_index`, `dialogue_input_index` (the script line each segment belongs to) — SDK `types/voice_segment.py`; also documented at [ElevenLabs "Create dialogue with timestamps"](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert-with-timestamps)
- Known issues reported by integrators: text-to-dialogue word timestamps off by up to **±200 ms**, sometimes a word ends before it starts — [LiveKit issue #8711](https://github.com/livekit/agents/issues/8711); streaming/websocket alignment is chunk-relative — [LiveKit #7773](https://github.com/livekit/agents/issues/7773), [agents-js #2733](https://github.com/livekit/agents-js/issues/2733). These concern streaming; the non-streaming endpoint was not tested here.
- A third-party blog (≈111 days old) claimed v3 dialogue had no timestamps; the official endpoint and SDK contradict it, so that claim is outdated — [aireiter](https://aireiter.com/blog/elevenlabs-eleven-v3-api-guide) vs SDK

**Turn-taking inside a dialogue generation**
- Official v3 blog lists turn-taking tags **`[interrupting]`, `[overlapping]`, `[cuts in]`** and shows a scripted exchange with an interruption and an overlap — [ElevenLabs blog "Eleven v3 Audio Tags: bringing multi-character dialogue to life"](https://elevenlabs.io/blog/eleven-v3-audio-tags-bringing-multi-character-dialogue-to-life)
- The best-practices page includes an "Overlapping timing" example — [ElevenLabs best practices](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices); a community v4 prompting guide says v4 can produce interruptions and overlap but exact start times cannot be specified — [paperfoot/elevenlabs-cli docs](https://github.com/paperfoot/elevenlabs-cli/blob/main/docs/eleven-v4-prompting.md); contradicted by another (unnamed) guide in the search results saying turns are strictly sequential. **Conflicting; must be tested.**

**Voice settings**
- eleven_v3 stability: Creative / Natural / Robust; for maximum expressiveness with tags use Creative or Natural; Robust reduces responsiveness to tags — [ElevenLabs v3 prompting guide](https://elevenlabs.io/docs/best-practices/prompting/eleven-v3). The code comment that v3 takes only 0.0/0.5/1.0 matches this.
- Official advice: when consistency matters, generate more than once and pick the best take; too many break tags can cause speed-ups, noises or artifacts — same guide (via search summary)
- `speed` (VoiceSettings): 1.0 default, range **0.7–1.2** — [ElevenLabs speed control](https://elevenlabs.io/docs/agents-platform/customization/voice/speed-control), [help center](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/can-i-change-the-pace-of-the-voice.md). **But** the TTS playground docs say speed is not available for Eleven v3, and the (Japanese) agents page says it cannot be adjusted for v3, v4 or v4 Turbo — [playground docs](https://elevenlabs.io/docs/creative-platform/playground/text-to-speech). The dialogue `settings` object in the SDK has no `speed` field, which is consistent with "no speed for v3/v4". Treat API speed as **unavailable** for this pipeline.

**Cost**
- v4, v3 and Multilingual v2: **1 credit per character**; Turbo/Flash/v3 Conversational: 0.5 credit/char (API overage ~$0.08 vs $0.04 per 1k chars) — third-party summaries of the pricing FAQ: [eesel.ai](https://www.eesel.ai/blog/eleven-v4), [versely](https://www.versely.studio/blog/eleven-v4-launch), [felloai](https://felloai.com/elevenlabs-pricing/). Not verified on the official pricing page (blocked).
- Multi-voice dialogue billed like single-voice TTS: 1 credit/char including tags — [aidealspro](https://aidealspro.com/elevenlabs-text-to-speech-multiple-voices/) (low-authority; unverified)
- A launch discount on v4 ended 2026-10-12 — [eesel.ai](https://www.eesel.ai/blog/eleven-v4) (secondary)

### Inferences
- [INFERENCE] Budget math, current per-line method: ~950 chars of script + ~22 tags × ~11 chars ≈ **1,150–1,250 credits per language**, so **≈2,400 credits/day** for EN+PT. 34k credits ≈ **14 days** with zero retakes. Each retake of one line costs only that line (~40–80 credits).
- [INFERENCE] Text-to-Dialogue with the same text costs about the same per first take (whole episode ≈ 1,000–1,250 chars < 2,000 limit, so 1 request per language). Its weakness is retakes: a bad line means regenerating its request. Mitigation: split each episode into **3–4 dialogue chunks of 5–8 lines** (~300–400 chars), chain them with `previous_request_ids`/`next_request_ids` (max 3), and redo only the faulty chunk (~300–400 credits). Expected overhead vs today: +10–25% of credits if ~1 chunk per language needs a retake.
- [INFERENCE] Expected benefit of dialogue mode: the model hears the other character's line, so reply intonation (surprise, annoyance, quick comebacks) is conditioned on it, and turn gaps come from the model instead of a constant. Use the returned `voice_segments` (per `dialogue_input_index`) to slice each line out for visemes, captions and camera cuts, and keep the model's own gaps by default, overriding only with the gap table in section 1.
- [INFERENCE] Cheaper improvement that keeps per-line TTS (zero extra credits): send `previous_text` = the preceding line (≤100 chars; documented for TTS as `previous_text`/`next_text`) and `next_text` = the following line. This gives each line context for its intonation. Note: for TTS, `previous_request_ids` override `previous_text`, and request IDs only help within the same voice's history, so text conditioning is the right choice when the previous line is the other character. Whether eleven_v3 honours `previous_text` is "not supported by every model"; it must be A/B-tested on 2–3 lines (~200 credits).
- [INFERENCE] The per-emotion default tag on *every* line (e.g., `[excited]` on all "happy" lines) costs ~250 credits/episode across both languages and makes every line start at the same intensity. Use tags only where the delivery changes (≈1 line in 3), and add tags that drive turn-taking: `[interrupting]`/`[cuts in]` on latched replies, `[sighs]`, `[laughs]`, `[deadpan]`-style tags on the slow excuses. Saves ~150 credits/episode.
- [INFERENCE] Eleven v4 is worth a controlled trial **for PT first**, given the reported Brazilian Portuguese improvements and the slow João Pedro voice. Cost of the test: one PT episode in dialogue mode ≈1,000–1,200 credits. Check before switching that Will, João Pedro and Deep Lax (library voices) are available and sound alike on v4.

### Gaps
- Official per-character credit price for v4 and Text-to-Dialogue could not be read on elevenlabs.io (blocked); third-party sources agree on 1 credit/char but should be confirmed on the account's usage page after a test request.
- Whether eleven_v3/v4 dialogue actually produces audible overlaps for `[interrupting]` (vs just a faster start) is contradicted between sources and has to be tested.
- Accuracy of non-streaming dialogue timestamps (the ±200 ms issue was reported on streaming) is untested.
- Whether `previous_text`/`next_text` is honoured by eleven_v3 in plain TTS is not documented per model.

---

## 4. Speech rate: target WPM in EN and pt-BR, how to measure and normalise without artifacts

### Takeaway
Speech rate norms are measured inconsistently across languages, so the pipeline should measure each voice's own rate (chars/s of text over voiced time, or syllables/s) and normalise each character to a target band, not to a universal WPM. After the 1.15× tempo change, PT Bix (185 wpm, 16.2 chars/s) already matches EN Bix (179 wpm, 16.3 chars/s); the slowest voice now is PT Brutus (164 wpm, 14.9 chars/s).

### Cited Findings
- Typical English rate is about 4 syllables/second; rates shift with emotional and social context — [Wikipedia "Speech tempo"](https://www.wikipedia.org/wiki/Speech_tempo)
- Cross-language syllable rates are not directly comparable because syllable structure differs; subjective impressions that one language is "faster" are hard to substantiate — same source
- Brazilian Portuguese read speech: 7.5 syll/s (Mineiro) and 6.4 syll/s (Paulista) in one Interspeech 2009 study (one task, two dialects) — [Meireles 2009, ISCA](https://www.isca-archive.org/interspeech_2009/meireles09_interspeech.pdf)
- European Portuguese speakers had a higher rate in words/min than Brazilian Portuguese speakers in a 2014 fluency study — [Sapientia UAlg](https://sapientia.ualg.pt/bitstream/10400.1/14799/1/Fluencyprofile.pdf)
- Portuguese reduces syllables (vowel elision) more than Spanish, giving fewer but longer syllables per second — [Voigt & Schüppert 2013](https://www.let.rug.nl/gooskens/project/pdf/Voigt%20&%20Schueppert%20(2013).pdf)
- ElevenLabs API `speed` covers only 0.7–1.2 and appears unavailable for v3/v4 (see section 3)

### Inferences
- [INFERENCE] Targets (per character, measured as chars of script text per second of voiced audio, which works the same way for EN and PT): Bix 15–17 chars/s (lazy but not slow; let "excuse" lines run at 13–15), Brutus 15–17 chars/s, with shouted lines allowed to be faster. On today's data this means PT Brutus (14.9) is the only voice under target; a `TEMPO["pt"]["brutus"] = 1.06` would bring it to ~15.8.
- [INFERENCE] Normalise per line, not per voice: compute each line's chars/s after generation and apply `atempo = clamp(target/actual, 1.0, 1.15)`, never slowing down. Up to ~1.15× WSOLA-style time-stretch (ffmpeg `atempo`) is generally transparent on speech; beyond ~1.2–1.25× it starts to sound "chipmunk-free but smeared" (phasey transients, shortened vowels). This threshold is practitioner knowledge, not verified here. For larger corrections use `rubberband` (`ffmpeg -af rubberband=tempo=…`, `pitch=1`, formant preserved) or regenerate the line with a shorter text.
- [INFERENCE] Faster delivery also comes from the script: shorter sentences, contractions ("tá", "pra", "cê"), and fewer full stops inside a line, because each full stop produces a pause that `_tighten` then has to cut. That is cheaper than stretching.
- [INFERENCE] WPM in comedic shorts: no reliable study was found. The measured 164–185 wpm is above typical conversational English (~150 wpm, commonly cited) and fits an "energetic" feel; do not push average above ~200 wpm or punchlines lose clarity.

### Gaps
- No peer-reviewed WPM norm for comedic or animated short-form content in EN or pt-BR was found.
- No accessible source gave a measured artifact threshold for `atempo` on speech; the 1.15–1.2 figure is unverified practitioner knowledge.

---

## 5. Audio polish: loudness, ducking, SFX placement, avoiding harsh sounds

### Takeaway
Deliver at about **−14 LUFS integrated, −1 dBTP true peak** (community consensus for YouTube Shorts, TikTok and Reels; no official platform doc found). Keep music ~18–22 dB below dialogue, which the existing sidechain only partly guarantees. The pipeline currently has no loudness normalisation step at all.

### Cited Findings
- YouTube (including Shorts), TikTok and Instagram Reels: −14 LUFS integrated, −1.0 dBTP widely reported; −1 dBTP leaves headroom for AAC encoding — [vloggingpro loudness table](https://vloggingpro.com/tools/audio-loudness/), [MixingGPT 2026](https://mixinggpt.com/blog/mixing-mastering-streaming-loudness-2026), [forasoft 2026](https://www.forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026). No official YouTube/TikTok/Instagram documentation confirming these numbers was found.
- Music under dialogue: about −18 to −22 dB relative, depending on track loudness — [Epidemic Sound](https://epidemicsound.com/blog/how-to-get-the-volume-right-in-your-videos); Premiere Pro auto-ducking suggests starting at −18 dB — [Adobe](https://www.adobe.com/ph_en/learn/premiere-pro/web/automatic-audio-ducking); a sidechain-ducking reference treats −20 dB as typical, −6 to −12 dB as a gentle dip, and 4:1 ratio as a "typical music-under-speech feel" — [Vindral docs](https://composer-docs.vindral.com/operators/operators-sidechain-ducking.html)
- A broadcast speech-clarity study suggested a loudness difference of 16–23 LU between speech and background — [Salford repository](https://salford-repository.worktribe.com/OutputFile/1489990)

### Inferences
- [INFERENCE] Pipeline change: add a final two-pass `loudnorm` (I=−14, TP=−1.5, LRA=11) on the mixed audio in `render3d.py` before AAC encoding. Today the voice is mixed raw (`normalize=0`) and level depends on each ElevenLabs take, so episodes and languages can differ by several dB.
- [INFERENCE] Normalise each voice line to the same loudness before placing it (e.g., −20 LUFS short-term per line, or RMS match), so Brutus' shouting does not jump 6–10 dB over Bix' mumbling; let the `emo` decide a ±2–3 dB offset instead.
- [INFERENCE] Verify ducking depth by measurement: music LUFS measured during speech should sit ≥15–18 LU under the voice. The current `sidechaincompress threshold=0.015 ratio=6` gives an unknown, level-dependent reduction; logging that difference per episode settles it.
- [INFERENCE] SFX placement relative to punchlines (no study found): put the impact SFX on the visual hit, but **never on top of the punchline's key word**. Either land it in the pre-punch beat or 0.1–0.3 s after the last word, where it acts as a "button". Keep SFX peaks ≤ dialogue peaks, and low-pass harsh sounds (e.g., 8–10 kHz shelf/low-pass on `ding`, `sparkle`, `whoosh`). The owner dislikes shrill/whistle SFX and wants anger/"!" emotes silent (memory notes `feedback_no_harsh_sfx.md`, from the user's memory index; not opened in this session). `riser`, `sparkle` and `ding` in `assets/sfx/` are the likeliest offenders to audit by spectral centroid (> ~3 kHz average = flag).

### Gaps
- No official 2026 platform loudness specs (YouTube Help, TikTok, Instagram) could be accessed or found; numbers are consensus from vendor and tutorial sites.
- No source on SFX timing relative to punchlines in animated comedy was found; recommendations are inferences.

---

## 6. Proposed pipeline changes (with credit cost) and automatic success metrics

### Takeaway
Most of the gain is free: variable, typed gaps with a few overlaps, `previous_text`/`next_text` context, fewer tags, per-line loudness and rate normalisation, and final loudnorm. The one paid experiment worth running is Text-to-Dialogue (v3, then v4 for PT) on one episode per language, followed by adopting chunked dialogue generation if it wins a blind A/B listen.

### Cited Findings
- Dialogue API limits, continuity parameters and `voice_segments` — official SDK 2.81.0 docstrings (see section 3) and [ElevenLabs docs](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert-with-timestamps)
- Turn-gap norms (0–200 ms mode; ≥700 ms = dispreferred) — [Stivers et al. 2009](https://pubmed.ncbi.nlm.nih.gov/19553212/), [Kendrick & Torreira 2015](https://eprints.whiterose.ac.uk/116177/)
- Loudness −14 LUFS / −1 dBTP — [vloggingpro](https://vloggingpro.com/tools/audio-loudness/)

### Inferences
Changes, in order of return per effort (all [INFERENCE]):

| # | Change | Where | Extra credits |
|---|---|---|---|
| 1 | Replace `LINE_GAP` with a per-transition gap from a table keyed on a new optional `"turn"` field (`latch`, `overlap`, `normal`, `shock`, `reluctant`, `same`) with defaults inferred from `emo` (shocked/angry → 0.03 s; sad/neutral excuse → 0.4 s; normal → 0.12 s), plus seeded ±30 ms jitter. Allow negative gaps (overlap ≤0.15 s) with a 6 dB duck and 80 ms fade on the outgoing tail. | `render.py build_timeline`, episode JSON | 0 |
| 2 | Measure gaps by energy (VAD on the 10 ms RMS frames `_tighten` already computes), not alignment; store `voiced_start`/`voiced_end` per line. | `tts_eleven.py` | 0 |
| 3 | Pass `previous_text` (previous line, ≤100 chars) and `next_text` (next line) on every per-line TTS call; add to cache key. A/B on 3 lines first. | `tts_eleven.speak` | ~200 for the A/B, then 0 (cache key change forces a regen only for new episodes) |
| 4 | Tags only where delivery changes (~1 in 3 lines); add `[interrupting]`/`[cuts in]` on latched lines, `[sighs]` / `[laughs]` where the script calls for it. | `EMO_TAGS`, episodes | saves ~100–150/episode-language |
| 5 | Per-line rate normalisation to 15–17 chars/s with `atempo` clamp 1.0–1.15 (rubberband above); set PT Brutus ~1.06. | `tts_eleven.py` | 0 |
| 6 | Per-line loudness match, then final `loudnorm I=-14 TP=-1.5 LRA=11` (two-pass); check music sits ≥15 LU under voice. | `render3d.py` | 0 |
| 7 | Ambience bed per set at ~−38 LUFS to remove digital-silence drops. | `render3d.py`, `assets/` | 0 |
| 8 | Experiment: Text-to-Dialogue with-timestamps, `eleven_v3`, one episode in EN and PT in 3–4 chunks chained by request IDs; slice lines via `voice_segments`; blind A/B vs current. Then repeat PT with `eleven_v4`. | new `tts_dialogue.py` | ~2,400 (v3 EN+PT) + ~1,200 (v4 PT) ≈ 3,600 one-off |
| 9 | If #8 wins: switch to chunked dialogue generation; retake only bad chunks. | pipeline | ≈ same as today per first take; +10–25% for retakes |

Automatic success metrics, written to a per-episode `audio_qc.json` and failing the build when out of range (all [INFERENCE]):
- **Gap distribution** (energy-based, between speakers): median 0.08–0.20 s; ≥2 transitions ≤0.03 s (latch/overlap); ≥1 transition 0.4–0.7 s (beat/reluctance); none > 0.8 s unless tagged `punch`; standard deviation ≥ 0.08 s (no "metronome" timing).
- **Overlap**: total overlapped time ≤ 3% of dialogue time; no overlap covers more than the first 0.15 s of the incoming line.
- **Inner pauses**: no silence inside a line > 0.30 s (already enforced by `_tighten`).
- **Rate**: per line chars/s within 13–19; per character median within 15–17; EN vs PT median difference per character ≤ 10%.
- **Applied tempo**: no line stretched above 1.15× with atempo.
- **Loudness**: integrated −14 ±1 LUFS; true peak ≤ −1 dBTP; per-line loudness spread ≤ 4 LU (except tagged shouts); music during speech ≥ 15 LU under voice.
- **SFX**: no SFX onset within ±0.15 s of a punchline key word; flag any SFX with spectral centroid > 3 kHz.
- **Dead air**: no stretch > 0.5 s below −50 LUFS short-term (excluding the end card).
- **Timestamp sanity** (dialogue mode): every word `end ≥ start`; alignment vs VAD onset difference < 0.1 s, otherwise re-derive word timings by forced alignment from the VAD boundaries.

### Gaps
- Whether these changes improve retention cannot be predicted from the literature; the A/B (#8) and the existing learning loop (performance stats per episode) are the only way to know.
- Credit costs assume 1 credit/char for v3/v4 and dialogue, unverified on the official pricing page.
