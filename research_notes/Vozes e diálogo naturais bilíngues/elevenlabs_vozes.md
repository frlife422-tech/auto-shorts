# ElevenLabs voices for natural PT-BR and EN characters (Bix & Brutus), as of December 2026

> **How this was researched (read first).** From this cloud session, page fetches to elevenlabs.io, techcrunch.com and eesel.ai were blocked by the network allowlist (DNS failure). So every finding below comes from **web-search result snippets and summaries** of those pages, not from reading the full pages. The URLs are the pages the search engine pulled the text from. Treat exact numbers as "check against the live doc" items. Research date: 2026-12-07.
>
> **Biggest finding:** ElevenLabs released **Eleven v4 and Eleven v4 Turbo on 2026-09-28**. v4 is documented to give a voice a **native accent when it speaks a language other than its own**, and coverage names **Brazilian Portuguese as one of the biggest gains**. That bears directly on "Brutus = Deep Lax (an English voice) speaking Portuguese". Our pipeline is still on `eleven_v3`.

---

## 1. Best model for PT-BR expressiveness and accent (v3 vs multilingual_v2 vs flash/turbo vs v4); "pt" vs "pt-BR"; known issues

### Takeaway
Since September 2026 the newest and best-rated model is **Eleven v4** (`eleven_v4`, plus `eleven_v4_turbo`). It is the only one documented to swap in a native accent when the voice speaks another language, and coverage says Brazilian Portuguese improved the most. v3 has only a single Portuguese code (`pt`) and no Brazil-versus-Portugal switch. With v3, the accent comes from the voice you choose. The first step is an A/B test: v3 vs v4 on the same PT lines.

### Cited Findings
- Eleven v4 and a low-latency Eleven v4 Turbo launched on **September 28, 2026**, with 90+ languages (v3 has about 70) — [TechCrunch (via search)](https://techcrunch.com/2026/09/28/elevenlabs-new-v4-speech-model-supports-more-expression-control-and-90-languages/); [Versely](https://www.versely.studio/blog/eleven-v4-launch)
- Sources disagree on the exact language count: 91 on the models page per one summary, ~87 in a v4 FAQ per another, "toward 99" per a third. Check the official list — [eesel](https://www.eesel.ai/blog/eleven-v4); [Miraflow](https://miraflow.ai/blog/elevenlabs-eleven-v4-architecture-benchmarks-explained-2026)
- **Accent across languages, v4:** "When the target language differs from the reference voice's language, the model produces fluent speech in the target language instead of carrying over the original accent. Matching languages still preserve the accent." The docs advise testing this before migrating — [ElevenLabs docs, Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4)
- The v4 product page says a voice recorded in one language can speak another "adopting the accent of a native speaker while retaining the identity of the original", and names Portuguese among its examples — [ElevenLabs v4 page](https://elevenlabs.io/v4); [ElevenLabs blog, Eleven v4](https://elevenlabs.io/blog/eleven-v4)
- Launch coverage says the "biggest gains" were in **Japanese, Mandarin and Brazilian Portuguese** (Turbo: Japanese, Brazilian Portuguese, Mandarin, Cantonese) — [Novoads](https://novoads.ai/en/blog/eleven-v4); [CXOToday](https://cxotoday.com/media-coverage/elevenlabs-launches-eleven-v4-its-fastest-and-most-emotive-voice-model-yet/) (secondary coverage, not verified against the official blog text)
- Switching to v4 is a model_id change: `eleven_v4`, or `eleven_v4_turbo` for real time — [ElevenLabs v4 page](https://elevenlabs.io/v4); [eesel](https://www.eesel.ai/blog/eleven-v4)
- v4 follows audio tags more reliably than v3, per the official page as summarised by search — [ElevenLabs v4 page](https://elevenlabs.io/v4)
- In v4 the **Style and Speed sliders are removed**, and SSML (break/phoneme tags) is not supported. Pauses come from punctuation or tags like `[short pause]` — [eesel](https://www.eesel.ai/blog/eleven-v4); [GitHub PR, rust-tts-wrapper #47](https://github.com/AACTools/rust-tts-wrapper/pull/47); [ElevenLabs blog, pronunciation dictionary guide](https://elevenlabs.io/blog/pronunciation-dictionary-guide)
- One third-party wrapper PR says `language_code` is now "gated to eleven_v4-family models". I could not confirm this officially, and our pipeline sends `language_code` to v3 — [GitHub PR #47](https://github.com/AACTools/rust-tts-wrapper/pull/47)
- Per-request limit: 10,000 characters for v4 (v3: 5,000). A November 23 update reportedly raised the v4/v4 Turbo limit to 100,000. API list price: $0.08 per 1K characters for v4, $0.04 for v4 Turbo — [eesel](https://www.eesel.ai/blog/eleven-v4); [Feisworld Nov–Dec 2026 updates](https://www.feisworld.com/blog/elevenlabs-updates-november-december-2026); [glbgpt](https://www.glbgpt.com/hub/eleven-v4-pricing/)
- In the UI, v4 reportedly costs the same credits as v3 (1 credit per character on the top-quality models). Starter-plan figures conflict between sources — [eesel pricing](https://www.eesel.ai/blog/en/eleven-v4-pricing.md); [glbgpt](https://www.glbgpt.com/hub/eleven-v4-pricing/); [gravity.fast](https://gravity.fast/blog/elevenlabs-pricing-explained/)
- **pt vs pt-BR on v3:** The v3 page lists Portuguese once (ISO 639-3 `por`). A third-party template says v3's `pt` code "covers both Brazilian Portuguese and European Portuguese". I found no official v3 `pt-BR` code — [ElevenLabs blog, Eleven v3](https://elevenlabs.io/blog/eleven-v3); [Segmind template](https://www.segmind.com/pixelflows/elevenlabs-portuguese-tts-api)
- The help center says `language_code` takes ISO 639-1 two-letter codes and lists "Portuguese (Brazil, Portugal)" as supported. Variants are listed, but there is no separate code for each — [ElevenLabs help: What languages do you support?](https://elevenlabs.io/docs/help-center/other/what-languages-do-you-support)
- **Known issue, accent drift between pt-PT and pt-BR:** A developer building a European Portuguese product reported that there is no pt-PT option, only "Portuguese", and that multilingual models "slip into Brazilian pronunciation mid-dialogue" even with voices labelled pt-European. ElevenLabs acknowledged the drift. This is the mirror image of our risk: the accent follows the voice and the training data, not a setting — [App Store review + developer response](https://apps.apple.com/pt/app/elevenlabs-ai-voice-generator/id6743162587?l=en-GB&see-all=reviews&platform=iphone); [Vapi support thread](https://support.vapi.ai/t/29188411/portuguese-accent-from-portugal)
- A blogger found that a cloned voice trained on Brazilian audio keeps a "thick accent" in other languages, and that the accent-override tag is weak on a voice trained in another language — [Akita On Rails, 2026-04-09](https://akitaonrails.com/en/2026/04/09/how-elevenlabs-was-not-killed-by-qwen3-tts/)

### Inferences
- The current PT setup has two separate problems: (1) Brutus is an **English voice on v3**, which keeps its native accent (see section 2), so he sounds like an American speaking Portuguese; (2) Bix's "João Pedro" drawls. v4's cross-lingual native-accent behavior may fix (1) **without changing Brutus's voice**, keeping his identity across EN and PT. That is the cheapest fix to test first.
- Test protocol (~500–800 characters): generate the same 5–6 PT lines from a real episode with (a) v3 + current voices, (b) v4 + current voices, (c) v4 + a native Brazilian voice for Bix. Ask a Brazilian listener to rank them blind.
- If we move to v4, three pipeline changes follow: `voice_settings.speed` and `style` may be ignored or rejected; v3-only tag behavior should be re-checked; and request stitching becomes available (section 6). Keep EN on v3 until v4 EN is A/B tested too. Voices that sound great on v3 are not guaranteed to sound the same on v4.
- `eleven_multilingual_v2` and flash/turbo v2.5 are older and less expressive, with weak or no audio tags. I found no 2026 source recommending them over v3/v4 for expressive comedy.

### Gaps
- Could not read the official models page (blocked), so the exact v4 language list, whether `pt-BR` is accepted by v4, and whether `language_code` still works on v3 are unverified.
- No independent PT-BR listening test of v3 vs v4 was found.
- Whether v4 supports `/with-timestamps` (which we need for captions and lip sync) was not confirmed. The stitching docs' examples use `eleven_v4`, which suggests the regular TTS endpoints accept it, but a v4 with-timestamps call should be tested.

---

## 2. Does an English-native voice speaking Portuguese keep its accent? Native BR voices, Voice Design, Remix, PVC, keeping identity across languages

### Takeaway
Yes, on v3 and older models. The official help center says any voice can speak any supported language "but it will retain its original accent". v4 changes this by design. The other robust fixes are a native Brazilian voice from the Voice Library (filter Portuguese → Brazil), a remix of a voice, or a voice cloned from a Brazilian speaker.

### Cited Findings
- Official help center: a voice not native to the target language "may keep its native accent or drift between accents"; "While any voice can technically speak any language, it will retain its original accent." It recommends a voice trained on the target language, from the Voice Library filtered by language/accent or a clone recorded in that language — [ElevenLabs help: Why does my voice change accent or language?](https://elevenlabs.io/docs/help-center/troubleshooting/why-does-my-voice-change-accent-or-language)
- The Multilingual v2 announcement said a speaker's characteristics, including their original accent, carry across languages — [ElevenLabs blog, Multilingual v2](https://elevenlabs.io/blog/multilingualv2)
- Deepgram's analysis reports that default voices carry English pronunciation into other languages, citing a GitHub issue about strong English accents in Dutch (secondhand) — [Deepgram blog](https://deepgram.com/blog/elevenlabs-languages-vs-accents-support)
- v4 adopts the native accent of the target language while keeping the voice's identity (see section 1) — [ElevenLabs docs, Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4)
- **Voice Library filter:** filter by Portuguese, then "Portuguese (Brazil)". Gender, age, accent and style filters are also available — [Insight Marketing Digital tutorial](https://insightmarketingdigital.com.br/elevenlabs-tutorial-portugues-prompts/); [IA Para Brasileiros](https://iaparabrasileiros.com.br/ferramentas/audio/elevenlabs/)
- **Voice Remixing:** changes accent, gender, speaking style, pacing and audio quality. It works on voices you own or Voice Library voices with an infinite notice period. The "High" prompt strength "may significantly change the tonality of the original voice". The remix creates a new variant and leaves the original unchanged. The API quickstart remixes with a plain-text description, using "a Boston accent" as its example — [ElevenLabs docs: Voice remixing](https://elevenlabs.io/docs/overview/capabilities/voice-remixing); [Remix a voice quickstart](https://elevenlabs.io/docs/eleven-api/guides/how-to/voices/remix-a-voice)
- **Voice Design prompt wording:** use concrete accent descriptions ("a thick French accent", "a slight Southern drawl") and avoid vague terms like "foreign" or "exotic" — [ElevenLabs docs: Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design)
- The help center has an article titled "Can I use the same cloned/designed voice across languages?" (could not read the body) — [ElevenLabs help](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/can-i-use-the-same-cloned-designed-voice-across-languages/llms.txt)

### Inferences
- **For Brutus (same voice in both languages):** in order of effort: (1) try v4 with Deep Lax; (2) remix Deep Lax with a prompt such as "same voice, native Brazilian Portuguese speaker from São Paulo, loud and energetic" at Medium strength. Remix needs the library voice to have an infinite notice period, so check that on Deep Lax's card; (3) use a native Brazilian "loud coach" voice that matches Deep Lax's timbre: deep, raspy, middle-aged, high energy.
- **For Bix:** João Pedro is already native Brazilian, so his accent isn't the problem; his pacing is. Options: pick a different young pt-BR male voice whose sample is naturally faster and relaxed, or remix João Pedro with "faster pacing, casual, relaxed young guy" (remixing changes "pacing"). Either beats a 1.15x atempo.
- To keep identity across languages, match age, pitch, energy and texture rather than exact timbre. Viewers of the PT channel will not hear the EN version side by side (memory: PT is a separate YouTube channel).

### Gaps
- No official ElevenLabs example of a Brazilian-accent Voice Design or Remix prompt was found. The prompts above are untested.
- Whether "Deep Lax" allows remixing (notice period) was not checked.

---

## 3. Popular native Brazilian male voices in the Voice Library for (a) a lazy young guy and (b) a loud gym coach

### Takeaway
I found no reliable public ranking of pt-BR male voices, and could not open the Voice Library (blocked). The names in the sources are generic and conflict. Use the library's filter and audition voices yourself.

### Cited Findings
- One tutorial suggests trying "Daniel" or "Mateus" for male pt-BR voices — [Insight Marketing Digital](https://insightmarketingdigital.com.br/elevenlabs-tutorial-portugues-prompts/)
- A third-party catalog lists "Diego" as a "Confident Announcer", middle-aged with a deep voice, suited to trailers and epic narration. That could be a candidate for Brutus — [json2video: Portuguese (Brazil) voices](https://json2video.com/ai-voices/languages/portuguese/brazil/)
- json2video indexes ~240 Brazilian Portuguese voices and 232 ElevenLabs Portuguese voices, with descriptions you can browse outside the app — [json2video Brazil](https://json2video.com/ai-voices/languages/portuguese/brazil/); [json2video ElevenLabs Portuguese](https://json2video.com/ai-voices/elevenlabs/languages/portuguese/)
- There is a community voice named "Alpha Male" on the PT library page (could not verify its accent or language) — [ElevenLabs PT voice library: Alpha Male](https://elevenlabs.io/pt/voice-library/alpha-male)
- Sources say the accent comes from the voice you pick, so listen to the samples — [IA Para Brasileiros](https://iaparabrasileiros.com.br/ferramentas/audio/elevenlabs/)

### Inferences
- Audition approach: Voice Library → Language: Portuguese → Accent: Brazil → Gender: Male. For Bix use Age: Young plus keywords "casual", "conversational", "chill", "relaxed". For Brutus use Age: Middle-aged plus "energetic", "deep", "announcer", "intense", "coach". Sort by most used or trending. Paste the same two test lines into each preview.
- Starter plan: check the voice limit and whether the voice has a notice period (a voice that gets removed would break the series).

### Gaps
- Voice IDs, popularity ranks and current names could not be verified (Voice Library blocked).

---

## 4. Speed control: the `speed` voice setting vs ffmpeg atempo

### Takeaway
The docs disagree on whether `speed` (0.7–1.2) works on v3, and v4 removes the speed slider. The quality-safe fix for the drawl is a faster voice or a remix with "faster pacing", plus tighter text. Keep atempo ≤ ~1.1 as a fallback.

### Cited Findings
- The TTS playground page says Speed is not available for Eleven v3 — [ElevenLabs docs: Text to Speech playground](https://elevenlabs.io/docs/creative-platform/playground/text-to-speech)
- The Japanese agents page says v3, v4 and v4 Turbo cannot adjust speed, and recommends Flash v2/v2.5 when speed control is needed — [ElevenLabs docs JA: speed control](https://elevenlabs.io/docs/ja/eleven-agents/customization/voice/speed-control)
- Contradiction: the best-practices page describes speed with default 1.0 and minimum 0.7, and the help center says speed is available "for all voices and all models" — [ElevenLabs best practices](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices); [Help: Can I change the pace?](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/can-i-change-the-pace-of-the-voice.md)
- Range for agents: 0.7 to 1.2, default 1.0 — [ElevenLabs docs: Agents speed control](https://elevenlabs.io/docs/agents-platform/customization/voice/speed-control)
- v4 drops the Style and Speed sliders, and one wrapper no longer sends `speed` for eleven_v4*. A Runway page still lists `speed` 0.7–1.2 for v4 (conflict) — [GitHub PR #47](https://github.com/AACTools/rust-tts-wrapper/pull/47); [Runway: Eleven v4 API](https://dev.runway.com/learn/eleven-v4-api)
- Remixing can change "pacing" — [ElevenLabs docs: Voice remixing](https://elevenlabs.io/docs/overview/capabilities/voice-remixing)

### Inferences
- A quick test settles it: send one v3 line with `speed: 1.15` and compare the duration to the same line at 1.0. If it's unchanged or the API returns an error, v3 ignores speed.
- Atempo (WSOLA time-stretch) keeps pitch but adds a slight "phasey" smear as the factor grows. 1.15 is usually tolerable on speech, but stacked with cutting pauses over 0.22 s it can make lines sound clipped. The bigger issue is that a drawling voice also has drawled vowels and intonation, which atempo cannot fix. Picking a faster voice fixes the cause.
- Cheap text levers that speed up delivery: shorter sentences, fewer commas and ellipses, `!` endings for Brutus. Keep ellipses only where Bix should trail off.

### Gaps
- The `voice_settings.speed` API reference entry for v3/v4 could not be read.

---

## 5. Text normalization for PT: numbers, R$, abbreviations, gym loanwords, interjections, punctuation/caps, audio tags in Portuguese

### Takeaway
Normalize in the script yourself (spell out numbers and money, respell loanwords as Brazilians say them) instead of relying on `apply_text_normalization`. Use pronunciation-dictionary **alias** rules for recurring words. Audio tags are free-form English cues in brackets. I found nothing official saying they must be in English, but every documented example is English.

### Cited Findings
- There is a help article on numbers, dates, symbols and acronyms "not properly pronounced or spoken in the correct language" — [ElevenLabs help](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/why-are-numbers-dates-symbols-and-acronyms-not-properly-pronounced-or-spoken-in-the-correct-language.md)
- `apply_text_normalization` has three modes: `on`, `off`, `auto`. It spells out numbers and dates and adds latency — [ElevenLabs best practices: normalization](https://elevenlabs.io/docs/best-practices/prompting/normalization)
- A third-party bug report: the parameter must sit at the **root of the request body**, not inside `voice_settings`, or it silently does nothing — [Drupal.org issue 3557496](https://www.drupal.org/i/3557496)
- Pronunciation dictionaries: **alias** rules replace a piece of text with another before speaking (any model). **Phoneme** rules work only on eleven_v4, eleven_flash_v2 and eleven_v3 (pages vary). Up to 3 dictionaries per request. v3 supports alias, phoneme and inline IPA, but not SSML phoneme tags — [ElevenLabs docs: pronunciation dictionary](https://elevenlabs.io/docs/eleven-agents/customization/voice/pronunciation-dictionary); [ElevenLabs blog: pronunciation dictionary guide](https://elevenlabs.io/blog/pronunciation-dictionary-guide)
- The v4 wrapper PR adds "inline IPA" support for v4 — [GitHub PR #47](https://github.com/AACTools/rust-tts-wrapper/pull/47)
- Audio tags are free-text cues in brackets (e.g. [whisper], [angry], [laughs]). v3 handles 70+ languages "with precise expressive control using inline audio tags". The guide's non-English section was truncated in search — [Runware: directing with audio tags](https://runware.ai/docs/models/elevenlabs-v3/guides/directing-with-audio-tags); [ElevenLabs v3 page](https://elevenlabs.io/v3)
- v3 stability modes: **Creative** is the most expressive "but prone to hallucinations"; **Natural** is closest to the original recording; **Robust** is highly stable but "less responsive to directional prompts". For audio tags use Creative or Natural — [ElevenLabs prompting v3](https://cdntest.elevenlabs.io/docs/best-practices/prompting); [ElevenLabs blog: v3 audio tags](https://elevenlabs.io/blog/v3-audiotags)
- Accent tags such as "[Italian accent]" exist on v3 (English examples) — [ElevenLabs blog: v3 audio tags emulating accents](https://elevenlabs.io/blog/eleven-v3-audio-tags-emulating-accents-with-precision); [DEV guide](https://dev.to/yigit-konur/the-complete-guide-to-elevenlabs-v3-master-interactive-voice-experiences-with-audio-tags-3bn2)

### Inferences (practical rules for our PT scripts; not from a source, so validate by ear)
- **Money and numbers:** write "cinquenta reais", not "R$ 50"; "três séries de dez", not "3x10". This avoids English or European readings and makes caption words match the audio, which matters because captions come from the timestamps.
- **Gym loanwords:** Brazilian gym slang pronounces these English-ish. If a voice reads them with English phonology or garbles them, use alias rules (a dictionary loaded once and referenced per request) or respell them in the TTS text while showing the normal spelling in captions. Example respellings to test: whey → "uêi", shape → "xêipe", burpee → "bârpi", leg day → "légui dêi", cardio → leave as is (native Portuguese word "cárdio"). Since captions come from TTS timestamps, a respelling changes the caption text, so map it back in the caption step.
- **Interjections:** "huss", "hmm" and similar may be read inconsistently. Prefer Portuguese interjections ("ufa", "aff", "hum", "ah, mano") or a tag (`[sighs]`, `[groans]`).
- **Tags:** keep tags in English inside PT text (`[sighs] Ah, mano... hoje não.`). That is the documented style, and English tag words are what the model was shown. Test whether a tag gets spoken aloud in PT; if it does, drop or change it.
- **Stability 0.5 = "Natural"** on v3, a reasonable default. For Brutus's big outbursts, try **Creative (~0.3)** with 2–3 takes, since tags respond more. Keep Bix on Natural. Avoid Robust, which mutes tags.
- **Caps and punctuation:** CAPS on one or two words plus "!" give Brutus emphasis. Ellipses give hesitation and pauses: good for Bix's laziness, bad for pace, so use them sparingly.

### Gaps
- No official statement on whether tags written in Portuguese work, or whether v3's normalization handles "R$" correctly in PT.
- Not verified: the alias-rule character cost, and whether alias rules affect the `/with-timestamps` alignment text.

---

## 6. Text to Dialogue API; stability/takes; request stitching (previous_text/next_text, previous_request_ids)

### Takeaway
Text to Dialogue (default model `eleven_v3`) has a `/with-timestamps` endpoint that returns character-level timing, so it can feed captions and lip sync. It generates the whole exchange in one pass, which is what gives natural turn-taking. Request stitching is **not available on eleven_v3**, but the docs' examples use `eleven_v4`.

### Cited Findings
- `POST /v1/text-to-dialogue/with-timestamps` generates dialogue "with character-level timing information". A streaming variant, `/stream/with-timestamps`, returns JSON chunks with base64 audio plus timestamps — [ElevenLabs API: Create dialogue with timestamps](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert-with-timestamps); [Stream with timestamps](https://elevenlabs.io/docs/api-reference/text-to-dialogue/stream-with-timestamps)
- `model_id` defaults to `eleven_v3`, up to **10 unique voice IDs** per request, default output mp3_44100_128 — [ElevenLabs API: dialogue with timestamps](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert-with-timestamps)
- The Japanese docs advise keeping total text under **2,000 characters per request**, or the stream may end early or fail validation (not seen in the English snippet) — [ElevenLabs API JA](https://elevenlabs.io/docs/ja/api-reference/text-to-dialogue/convert-with-timestamps)
- A Portuguese-localized page of the endpoint exists ("Texto para diálogo com timestamps"); that is the docs UI language, not proof of PT audio quality — [ElevenLabs API PT](https://elevenlabs.io/docs/pt/api-reference/text-to-dialogue/convert-with-timestamps)
- **Request stitching:** "Request stitching is not available for the `eleven_v3` model." Stitching uses `previous_request_ids` (max 3, each under 2 hours old; streamed audio must be fully read first). Current examples use `eleven_v4` — [ElevenLabs docs: Stitching multiple requests](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/request-stitching); [ElevenLabs blog: request stitching](https://elevenlabs.io/blog/request-stitching-for-text-to-speech-api)
- Seeds: only a third-party (Runware) page documents a `seed` for v3 "for reproducible generation". I found no ElevenLabs statement that v3 output is deterministic — [Runware v3](https://runware.ai/docs/models/elevenlabs-v3)

### Inferences
- **For conversational flow:** one dialogue call per scene (EN ≈ 300–700 characters, under the 2K guidance) should give more natural reactions and timing between Bix and Brutus than isolated per-line calls. The cost: you lose per-line retakes. Regenerating one bad line means regenerating the whole scene, or patching that line with a single TTS call. Splitting the output per line needs the input's per-line boundaries mapped onto the character timestamps (the response may include per-voice segments; I could not verify that field).
- **Hybrid that fits the current pipeline:** keep per-line TTS (easy retakes, per-line atempo/trim), but on v4 pass `previous_request_ids` of the last 1–3 lines **of the same voice** for consistent prosody. Stitching is per voice.
- **Picking the best take:** generate 2–3 takes for key Brutus lines (shouts, punchlines) and score them automatically: duration within a target range, no clipped words (compare STT transcript with the text), loudness peak. Costs scale with credits, and memory says ~34k credits ≈ 2–3 weeks at the current pace, so reserve retakes for punchlines.
- `previous_text`/`next_text` are older stitching fields. I found no 2026 doc confirming them for v3/v4. Check whether our code sends them to v3, where they may be ignored.

### Gaps
- Not confirmed: whether Text to Dialogue accepts `eleven_v4`, whether it takes `language_code`, and the exact response field that maps audio to speakers.
- No user reports of Text to Dialogue quality in PT-BR were found.

---

## 7. ElevenLabs PT-BR vs alternatives (2026)

### Takeaway
Artificial Analysis now runs multilingual arenas that include Portuguese. **Cartesia Sonic 3.5 led Portuguese** in that snapshot. ElevenLabs' Portuguese placement wasn't visible in what I found, and overall, Eleven v4 reportedly retook #1 in November 2026. For expressive comedy with tags and an established pipeline, staying on ElevenLabs and testing v4 is lower risk than switching. A Cartesia PT A/B test is optional.

### Cited Findings
- Artificial Analysis announced Multilingual TTS Arena leaderboards in 9 non-English languages including Portuguese — [Artificial Analysis on X](https://x.com/ArtificialAnlys/status/2102490340678856997)
- Cartesia Sonic leads 8 of 9 new language boards; in Portuguese, **Sonic 3.5 = 1,324** ahead of Sonic 3.6 = 1,291. "Eleven v3 family places in top 3 across 7 of 9 languages" (which seven is not stated) — [AlphaSignal](https://alphasignal.ai/news/cartesia-s-sonic-3-6-dominates-eight-of-nine-global-voice-ai-leaderboards)
- November 2026: Eleven v4 reportedly took back #1 on the Artificial Analysis TTS arena, with v4 Turbo close behind (secondary) — [TeamDay, Nov 2026](https://www.teamday.ai/blog/best-ai-voice-models-2026); [RuntimeWire](https://runtimewire.com/article/elevenlabs-eleven-v4-turbo-launch)
- September 2026 provider-voice snapshot: Cartesia Sonic 3.6 = 1282, Eleven v3 = 1178, MiniMax Speech 2.8 HD = 1169. A later page lists Fish Audio S3 Pro at Elo 1340 (snapshot date unknown) — [Artificial Analysis leaderboard](https://artificialanalysis.ai/text-to-speech/leaderboard/provider-voice); [Benchmarklist](https://benchmarklist.com/arenas/artificial_analysis_provider_voice/)

### Inferences
- Arena Elo scores neutral read-aloud clips, not shouted comedy with tags. Our use case (tags, character acting, word timestamps) favors ElevenLabs v3/v4. If PT stays weak after testing v4, Cartesia is the best-evidenced PT alternative to try.

### Gaps
- No well-sourced PT-BR head-to-head covering Azure, Google, OpenAI TTS or MiniMax was found. The Portuguese board's full ranking could not be opened.

---

## Recommended action list (synthesis; not a separate source)
1. **A/B test v4 on PT first** (cheap): same lines, `eleven_v4` vs `eleven_v3`, current voices. If v4 Deep Lax sounds Brazilian, keep him for brand consistency. Confirm the v4 `/with-timestamps` and `language_code` behavior in the same run.
2. **Fix Bix's drawl at the source:** audition 3–5 young pt-BR male voices (Voice Library, Portuguese → Brazil), or remix João Pedro for faster pacing. Reduce atempo to ≤1.1, or drop it if the new voice is naturally brisk.
3. **Pre-normalize PT text:** spell out numbers and money, respell loanwords if mispronounced, keep tags in English, use Portuguese interjections.
4. **On v4:** drop `speed`/`style`, add `previous_request_ids` per voice. **On v3:** stability 0.5 ("Natural"), or ~0.3 for Brutus shouts with 2–3 takes.
5. **Optional:** Text to Dialogue with timestamps per scene, for more natural turn-taking.
