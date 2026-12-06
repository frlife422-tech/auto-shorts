# Short-form retention and editing techniques for 60–90 s animated comedy shorts (Bix & Brutus), 2025–2026

Research date: 2026-12-06. Evidence tags used throughout:
- **[OFFICIAL]** = platform help page, blog, newsroom, or a named platform executive.
- **[VENDOR]** = data or claims from a tool or analytics company that sells to creators (OpusClip, vidIQ, Socialinsider, caption-tool blogs). These are not peer reviewed, and the method is often undisclosed.
- **[CREATOR]** = a named creator or strategist's opinion or own-channel data.
- **[ANECDOTE]** = a single-channel test or an unnamed claim.

Method note: the web fetch tool was blocked for vidiq.com, opus.pro, outlierkit.com, blog.youtube and newsroom.tiktok.com (the hosts are outside this session's allowed network). Most findings therefore come from search-result summaries of those pages, not full-page reads. Where a claim relies on a page I could not open, it is marked "(not opened)".

Constraint from the user's memory notes (not from the web): the user dislikes shrill or whistle SFX, and the anger and "!" emotes are deliberately silent. Any SFX recommendation below should respect that.

---

## 1. Hooks: what works in the first 1–3 s, and the data on swipe-away rates

### Takeaway
The only hard, platform-defined hook metric is YouTube's "viewed vs. swiped away" (VVSA). YouTube publishes no threshold for it. The most-cited benchmark comes from Paddy Galloway's 2023 study of 3.3B views: Shorts under ~60% VVSA rarely performed well. Every "first 3 seconds" percentage beyond that is vendor or creator data. There is no published A/B evidence comparing visual, spoken and text hooks for animated comedy. Creator consensus is to do all three at once in the first second.

### Cited Findings
- [OFFICIAL] YouTube Studio's Shorts metric "Viewed vs. swiped away" is the percentage of times viewers chose to view the Short versus swipe past it in the feed. YouTube does not publish thresholds. — [YouTube Help: content performance](https://support.google.com/youtube/answer/12220281?hl=en); summarised by [Metricool](https://metricool.com/youtube-shorts-algorithm) and [1of10](https://1of10.com/blog/youtube-shorts-analytics/)
- [OFFICIAL, 2023] Todd Sherman (YouTube Shorts product lead) explained that Shorts are tested on audiences and that ranking follows what viewers choose to watch and skip. — [TechCrunch, 2023-08-25](https://techcrunch.com/2023/08/25/youtube-demystifies-the-shorts-algorithm-views-and-answers-other-creator-questions/); [Search Engine Journal](https://searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953)
- [CREATOR, 2023, large sample] Paddy Galloway's team analysed 3.3 billion Shorts views and found "shorts with under 60% VVSA rarely performed well". He advised making the first second punchy. — [Paddy Galloway thread](https://threadreaderapp.com/thread/1646898356419981315.html); secondary summary with caveats at [nowbam](https://nowbam.com/decoding-the-youtube-shorts-algorithm/)
- [CREATOR] Jenny Hoyos (about 10M views per Short on average) says the best hooks are "concise, visually compelling, and tell the gist of the story within seconds". She reportedly writes the hook and the last line first. Her reported average "viewed" (scroll-through) rate is about 85%. — [Leaderonomics summary](https://www.leaderonomics.com/videos/box-of-chocolates/how-to-make-great-youtube-shorts-lessons-from-jenny-hoyos); [vidIQ profile (not opened)](https://vidiq.com/blog/post/how-jenny-hoyos-gets-10m-views-per-youtube-short); primary interview at [Creator Science podcast ep. 167](https://podcast.creatorscience.com/jenny-hoyos/)
- [VENDOR] OpusClip claims "50–60% of viewers who drop off do so within the first three seconds" and that the algorithm makes an early decision "around 1.5 seconds". Neither claim has a disclosed source. — [OpusClip: Shorts hook formulas (not opened)](https://www.opus.pro/blog/youtube-shorts-hook-formulas); [OpusClip: 13.5M clips (not opened)](https://www.opus.pro/blog/video-editing-tips)
- [ANECDOTE] One creator's 120-video test reports a 0.84 correlation between 3-second retention and overall performance. — [dev.to "Hook Engineering"](https://dev.to/bulkdl/hook-engineering-the-science-of-the-first-3-seconds-in-short-form-video-2026-2jp9)
- [ANECDOTE] A hook rewrite moved 2-second retention from 62% to 84% on one channel. — [HookConfessions (Telegram)](https://t.me/s/HookConfessions/11)
- [VENDOR] Reported "viewed vs swiped" ranges: about 50–60% typical, and about 85% associated with viral Shorts. — [gofaceless](https://www.gofaceless.ai/en/blog/youtube-shorts-retention-rate-benchmarks); [vidpal](https://www.vidpal.ai/blog/good-retention-rate-for-youtube-shorts-benchmarks-2026)

### Inferences
- For Bix & Brutus, a 3-second **hook banner** is a text-only hook. Creator consensus (Hoyos, Galloway) favours a hook where **the visual already shows the conflict in frame 1**: Brutus mid-action, a prop already breaking. The spoken line should state the premise, with the banner restating it. Starting on an establishing shot or a slow camera move wastes the window where VVSA is decided.
- Begin the first line of dialogue at about 0.0–0.3 s, not after a beat. Avoid a whoosh-before-content intro: the whoosh should accompany the first cut, not precede the first word.
- Since VVSA is decided at the first frame, the **first frame should double as the cover**: both characters, high contrast, the situation readable without sound.
- Track VVSA per episode in YouTube Studio and treat <60% as a "hook failed" flag. This is the one benchmark with a large-sample basis.

### Gaps
- No public A/B data comparing visual, spoken and text hooks for scripted or animated comedy specifically.
- No official TikTok or Instagram equivalent of VVSA thresholds. TikTok Studio shows a retention curve, but I found no published benchmark.
- Galloway's study is from 2023, before the March 2025 view-count change. I found no 2025–2026 replication.

---

## 2. Retention for 60–90 s shorts: past 30 s, re-hooks, open loops, punchline timing, endings

### Takeaway
Hard data on retention by length is weak and vendor-sourced. The widely repeated Shorts APV benchmark is about 73%, but definitions vary and one dataset puts the median at 45%. Longer Shorts are expected to have a lower APV (60–75% suggested for >60 s). Creator consensus on structure: write the ending first, open a curiosity loop early, re-escalate every ~10–15 s, save the biggest payoff for the last seconds, and end abruptly or with a loop rather than a "goodbye". YouTube's March 2025 change makes every replay count as a view, so loops inflate public views. Monetisation still uses "engaged views".

### Cited Findings
- [OFFICIAL] Since 2025-03-31, Shorts views count each start or replay with no minimum watch time. The previous metric remains as "engaged views" in Analytics, and YPP eligibility and revenue share still use engaged views. — [TechCrunch, 2025-03-26](https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted); [YouTube Help: engagement metrics](https://support.google.com/youtube/answer/2991785?hl=en); [eMarketer](https://emarketer.com/content/youtube-shorts-changes-view-count-rules-match-tiktok--instagram)
- [OFFICIAL, needs verification] A YouTube blog post dated 2026-08-19 reportedly extends first-frame view counting across YouTube from 2026-08-24, calling the earlier definition "engaged view". This comes from a search summary only. — [YouTube blog "engaged views explained" (not opened)](https://blog.youtube/inside-youtube/engaged-views-youtube-explained/)
- [OFFICIAL, 2020, not re-opened this session] TikTok's newsroom explanation of the For You feed says a strong indicator such as whether a user finishes watching a longer video from beginning to end gets greater weight than weak indicators. — [TikTok Newsroom, 2020-06-18](https://newsroom.tiktok.com/how-tiktok-recommends-videos-for-you?lang=en)
- [VENDOR] Average Shorts APV is reported at ~73% (Socialinsider, Nov 2025; vidIQ ~73.6%, June 2026), and viral Shorts (1M+) at ~76% (AffiliateBooster 2025). — [vidpal summary](https://www.vidpal.ai/blog/good-retention-rate-for-youtube-shorts-benchmarks-2026); [Thunderbit](https://thunderbit.com/blog/youtube-shorts-statistics-engagement-metrics); contradicted by [quso.ai](https://quso.ai/research/video-retention-benchmarks), which reports a median ~45% average view-through and top-10% ~91% (different sample definition)
- [VENDOR] Suggested healthy APV: ~80–90% for Shorts under 35 s, ~60–75% for Shorts over a minute. — [gofaceless](https://www.gofaceless.ai/en/blog/youtube-shorts-retention-rate-benchmarks); [lenostube](https://www.lenostube.com/en/youtube-audience-retention-average-good-and-best-benchmarks/)
- [CREATOR] Jenny Hoyos's structure: write the hook and the last line first, then fill the middle. People remember their favourite part and the ending (peak-end), so the ending should be strong. She has also said "retention doesn't matter as much as people think", which conflicts with summaries attributing a "90% retention needed" rule to her. — [Leaderonomics](https://www.leaderonomics.com/videos/box-of-chocolates/how-to-make-great-youtube-shorts-lessons-from-jenny-hoyos); [knowt summary](https://knowt.com/note/e40546ff-6565-4b65-acd6-6d3d2717dabe/Meet-the-YouTuber-Who-Solved-Shorts-Jen); [Creator Science podcast](https://podcast.creatorscience.com/jenny-hoyos/)
- [CREATOR] Curiosity loops: raise a question early and withhold the answer until late. A loop ending "flows seamlessly into the beginning" encourages rewatches. — [Social Media Examiner: Shorts hooks and curiosity loops](https://www.socialmediaexaminer.com/youtube-shorts-hooks-and-curiosity-loops-that-explode-your-views/)
- [CREATOR] Hoyos example: ending a video with a line that sends viewers to a related video. — [Demand Curve newsletter #187](https://www.demandcurve.com/newsletters/growth-newsletter-187)
- [VENDOR] Loops and rewatches can push APV above 100% on short Shorts. — [ytgrowth](https://ytgrowth.io/blog/youtube-shorts-algorithm); [gofaceless](https://www.gofaceless.ai/en/blog/youtube-shorts-retention-rate-benchmarks)
- [OFFICIAL] TikTok Creator Rewards rewards videos over 1 minute, scored on "originality, play duration, search value and audience engagement". — [TikTok Newsroom, 2024-03-18](https://newsroom.tiktok.com/introducing-the-new-creator-rewards-program?lang=en)

### Inferences
- At 62–90 s, Bix & Brutus is in the length band where APV naturally falls. The cheapest lever is often **trimming toward 61–65 s** on TikTok (the monetisation floor) instead of running to 90 s, unless the story earns it.
- Structure for a ~65 s comedy episode, synthesised from the creator advice above: 0–2 s conflict plus premise line; ~3 s open question ("why is Brutus holding the ATM?"); a new escalation or mini-gag every ~8–12 s; a **re-hook at ~25–35 s** (a reversal, a new stake, or "but then…"); the main punchline in the **last 3–5 s**; and a **hard cut to black or a loop** immediately after the punchline, with no lingering reaction shot longer than ~1 s.
- The current end card ("PART 3? FOLLOW!") adds seconds after the payoff, and those seconds are where viewers swipe, which lowers completion rate. Consider putting the CTA *over* the final punchline shot, or moving the follow ask into the spoken last line. Alternatively, make the last line set up the next part, a cliffhanger that doubles as a loop.
- A **seamless loop** (last frame matches first frame, last line flows into the first line) plays well with YouTube's March 2025 view counting and TikTok's completion signal. It is the cleanest ending for standalone gags. Cliffhangers suit multi-part arcs.

### Gaps
- No public data comparing loop endings, cliffhanger endings and CTA end cards on follows or rewatches.
- No 2025–2026 study isolating "mid-video re-hook" effects. The advice is creator opinion.
- No official TikTok or Instagram statement on how replays count in 2025–2026 ranking.

---

## 3. Pacing: cut frequency, dialogue density, silence, speech rate

### Takeaway
I found no rigorous or official data on optimal cut frequency, words per minute, or silence for Shorts. Everything available is vendor or creator rule-of-thumb. The current setup (cuts every ~2–3 s, dialogue gaps of 0.06 s) is already at the fast end of common advice. The risk now is that comedy timing suffers, because no beats are left for jokes to land, rather than that pacing is too slow.

### Cited Findings
- [VENDOR] OpusClip's "50 editing tips" post claims to be based on 13.5M clips and gives editing-pattern recommendations: cutting dead air, frequent visual changes, and captions. I could not open it to extract exact cut-frequency numbers. — [OpusClip (not opened)](https://www.opus.pro/blog/video-editing-tips)
- [CREATOR] Hoyos is widely reported to script tightly and remove every unnecessary word, with fast delivery. — [Leaderonomics](https://www.leaderonomics.com/videos/box-of-chocolates/how-to-make-great-youtube-shorts-lessons-from-jenny-hoyos); [recapio digest](https://recapio.com/digest/how-she-makes-every-video-go-viral-jenny-hoyos-interview-by-amplify-views)
- [VENDOR] General Shorts retention guides recommend removing pauses and dead air and changing the visual every few seconds. — [virvid.ai](https://virvid.ai/blog/ai-shorts-increase-retention-watch-time); [plannthat](https://www.plannthat.com/5-tips-editing-youtube-shorts)

### Inferences
- **Dead air vs. comedic beats:** "Remove dead air" advice is aimed at talking-head clips. In scripted comedy, a deliberate **0.3–0.6 s pause before a punchline** (and a short reaction-shot hold of about 0.5–1 s) is timing, not dead air. With 0.06 s between all lines, punchlines may be stepping on the setup. Suggestion: keep the 0.06 s gaps for setup and exposition lines, and insert a scripted "beat" of about 0.4 s before each punchline, filled with a visual (a reaction close-up, an emote pop, or a freeze-frame).
- **Cuts:** every 2–3 s is fine, but cuts should be **motivated** (a new speaker, a reaction, a reveal) rather than purely timer-driven. Timer cuts in the middle of a gesture can feel random. Let the speaker change drive the cut, and use the sub-cut or punch-in only when a line runs longer than ~3 s.
- **Speech rate:** the TTS (ElevenLabs) can be set to a brisk but clear rate. Because captions run word by word, very fast speech makes captions flicker. Keep captions readable: at least ~0.2 s per word on screen, grouped as 1–3 words.

### Gaps
- No published words-per-minute or cut-frequency benchmark tied to retention, either official or from a disclosed dataset.
- No data on the effect of silence specifically in animated comedy.

---

## 4. Captions: styles, position, safe zones

### Takeaway
Captions on short-form are near-universal among top performers, and word-by-word or chunked animated captions are the dominant style. The evidence is vendor-only: a widely repeated, unverifiable "78.6% of top clips used animated captions vs 1.6% static" (OpusClip 13.5M clips) and single-creator A/B tests. No platform publishes organic caption guidance or pixel safe zones. Third-party estimates put the usable area at about 900×1490 px centred on a 1080×1920 canvas, with ~320–480 px reserved at the bottom and ~120–140 px on the right.

### Cited Findings
- [VENDOR] "78.6% of top-performing videos used animated captions versus 1.6% static", attributed to an analysis of 13.5M short-form clips (OpusClip). The figure is repeated across blogs with no primary link. — [clipspeed.ai](https://www.clipspeed.ai/blog/ai-captions-increase-views.html); [kreateflo](https://kreateflo.com/blog/which-caption-styles-increase-watch-time-on-social-platforms); [zellahq](https://zellahq.com/blog/do-captions-get-more-views/)
- [VENDOR] Animated captions are claimed to raise retention by 18–28%, versus 8–12% for static subtitles. — [emax.studio](https://emax.studio/blog/word-by-word-ai-captions-vs-static-subtitles)
- [ANECDOTE] A 40-Short, two-month single-creator test reported average percentage watched rising from 48% to 79% with word-by-word captions. — [vidno.ai](https://vidno.ai/blog/word-by-word-caption-generator-shorts)
- [VENDOR] Consensus style guidance: 1–4 word chunks on short-form, full sentences for long-form and accessibility, and upload a clean .srt/.vtt for YouTube alongside burned-in captions. — [clipmesh](https://clipmesh.ai/blog/auto-captions-that-boost-retention); [kreateflo word-by-word](https://kreateflo.com/blog/can-word-by-word-caption-animation-keep-viewers-hooked); [ascynd on "Hormozi captions"](https://ascynd.io/en/blog/why-hormozi-captions-get-more-views)
- [VENDOR] Safe zones: TikTok's central safe area is ~900×1492 px (900×1442 for ads). One guide reserves ~320 px at the bottom, 120 px on the right and 108 px at the top; Revid reserves 480 px at the bottom and 140 px on the right, and notes that Reels and Shorts cover more of the bottom than TikTok. — [adaptlypost](https://adaptlypost.com/en/blog/social-media-safe-zones-2026-complete-guide); [revid.ai](https://www.revid.ai/tiktok-safe-zone); [syllaby](https://syllaby.io/blog/aspect-ratios-safe-zones-shorts-reels-tiktok/)
- [VENDOR] TikTok does not publish organic pixel margins, and platforms mainly publish safe zones for ads. UI overlays also change when viewers pause or open comments. — [RightBlogger](https://rightblogger.com/blog/tiktok-safe-zone-template); [reap.video](https://reap.video/blog/short-form-video-safe-zones)
- [VENDOR] TikTok reportedly indexes on-screen text via OCR, and transcribes speech, for search. — [Hootsuite TikTok SEO](https://blog.hootsuite.com/tiktok-seo/); [CapCut](https://www.capcut.com/create/tiktok-caption-keywords-search-seo)

### Inferences
- The current style (white text, black outline, active word yellow, centred) matches the dominant pattern. The main improvements are positional and safety-related:
  - Place captions at about **y = 55–65% of frame height**, not in the bottom third. That keeps them above the TikTok caption/username block and the Reels/Shorts bottom UI, and out of the right-side button rail (keep x within ~90–990 px).
  - Make sure captions **never cover the characters' faces or the gag prop**. Since the 3D camera is procedural, the caption band could be computed to avoid the projected bounding boxes of the heads.
- Speaker colour-coding (for example, a Bix tint vs. a Brutus tint on the active word, or a small speaker icon) helps viewers follow near-continuous dialogue between two voices. This is an inference; no study was found.
- Emoji in captions: no evidence found either way. At most, use them sparingly on punchline words, since the emotes (!, ?, anger vein) already do this job in-scene.
- Keep the **hook banner** inside the top safe area (below ~108–250 px from the top, where the TikTok "Following/For You" tabs and the Shorts search bar sit).

### Gaps
- No peer-reviewed or platform-published study on caption style vs. retention found for 2025–2026.
- The OpusClip 78.6% figure could not be verified at its primary source (host blocked).

---

## 5. Sound: SFX density, meme sounds, music volume, trending sounds, audio originality

### Takeaway
Official platform material says little about SFX density or music levels. What is clear: (a) TikTok's Creator Rewards explicitly scores **originality**, and TikTok's For You feed avoids showing consecutive videos with the same sound; (b) on TikTok you **cannot swap audio on a published video** except to restore a muted one, so trending sounds must be added at upload; (c) business or commercial accounts are restricted to the Commercial Music Library. SFX "density" guidance is creator opinion only.

### Cited Findings
- [OFFICIAL] TikTok's For You feed "generally won't show two videos in a row made with the same sound or by the same creator" and excludes duplicated content. — [TikTok support: For You](https://support.tiktok.com/en/getting-started/for-you/t); [TikTok Transparency: recommendation system](https://www.tiktok.com/transparency/recommendation-system/?lang=hi)
- [OFFICIAL] Creator Rewards scoring includes "originality". — [TikTok Newsroom, 2024-03-18](https://newsroom.tiktok.com/introducing-the-new-creator-rewards-program?lang=en)
- [VENDOR] Once a TikTok video is published, you cannot change or replace its audio; the only way is to delete and repost. The exception is a muted video, where a "Change sound" option appears. — [tikhype](https://tikhype.com/blog/how-to-add-sound-to-tiktok); [mubert, Nov 2026](https://mubert.com/blog/how-to-add-music-to-tiktok-videos-without-getting-muted-2026-guide)
- [VENDOR] Business accounts are limited to the Commercial Music Library (more than 1M pre-cleared tracks). TikTok Music Terms say commercial users should not use another user's "Original Sound". — [eksis.io](https://eksis.io/blog/tiktok-sounds-for-business-accounts); [Soundstripe CML explainer](https://www.soundstripe.com/blogs/tiktok-music-library-explained); [nbksocial](https://www.nbksocial.com/journal/what-the-tiktok-commercial-music-library-lets-brands-do/)
- [VENDOR] Posting creates an "Original sound" that others can reuse, and it can be renamed soon after publishing. — [trendingtiktoksongs](https://trendingtiktoksongs.com/blog/how-to-make-an-original-sound-on-tiktok)
- [OFFICIAL] Instagram's ranking favours original content over reposts and aggregators. From 2026 this applies platform-wide and is judged across an account's monthly output. — [Instagram Creators: recommendations and originality](https://creators.instagram.com/blog/recommendations-and-originality); [PetaPixel, 2026-04-30](https://petapixel.com/2026/04/30/new-instagram-policies-target-reposted-content/)

### Inferences
- Since posting is manual from the phone, a **trending sound can be added in the TikTok app at upload time** at low volume (TikTok lets you mix the original audio and an added sound). It cannot be added afterwards. Because the voices carry the comedy, keep any trending track very low, around −25 to −30 dB under the dialogue, or skip it. Rewards and the feed favour originality, and a distinctive "Bix & Brutus" sound (a theme sting) can itself become a reusable original sound.
- If the TikTok account is a **business account**, only CML tracks are allowed. Check the account type before planning trending-sound use.
- SFX: keep SFX tied to physical gags (impacts, falls, prop breaks) and comedic reactions. Avoid stacking SFX on every cut. Per the user's stated preference (from memory), avoid shrill or whistle sounds and keep the anger and "!" emotes silent. Prefer low or mid "thud", "boing" and "pop" sounds, plus a short music-drop (record-scratch-style silence) right before a punchline, which also creates the comedic beat suggested in section 3.
- Music ducking under voices is standard. A brief **music cut-out at the punchline**, followed by music returning on the reaction, is a common comedy-editing device (creator practice, no data found).

### Gaps
- No data on SFX count per minute vs. retention.
- No official statement on whether trending sounds boost reach in 2025–2026 (TikTok's anti-repetition rule suggests trending sounds alone are not a guaranteed boost).
- No official answer found on YouTube Shorts audio originality beyond YouTube's general "reused content" policy (not researched this session).

---

## 6. Visual pattern interrupts: zoom punches, shakes, freeze frames, speed ramps, overlays

### Takeaway
I found no controlled data. Pattern interrupts are universal in creator editing advice, typically "something changes every few seconds". The current zoom punches on shouted words plus 2–3 s cuts already meet that bar. The main risk is monotony: the same punch-in repeated becomes invisible. Mixing the type of interrupt matters more than adding more of them.

### Cited Findings
- [VENDOR] OpusClip's editing-tips analysis lists zooms, B-roll and visual changes as features of high performers (exact figures not extracted; page blocked). — [OpusClip (not opened)](https://www.opus.pro/blog/video-editing-tips)
- [VENDOR] Retention guides recommend a visual change every few seconds (zoom, cut, text pop) to reset attention. — [virvid.ai](https://virvid.ai/blog/ai-shorts-increase-retention-watch-time); [fluxnote](https://fluxnote.io/guides/increase-audience-retention-youtube-shorts)

### Inferences
- A suggested "interrupt budget" for a 65 s episode (inference, no data): punch-ins only on 3–5 genuinely shouted or punchline words; **1 camera shake** on the single biggest impact; **1 freeze frame** (with a text label or "record scratch") at the setup-reveal moment; and an optional **speed ramp** (slow-motion) on one physical gag. Spread them so no two of the same type fall within ~10 s.
- Because the animation is procedural Three.js, there are cheap, distinctive interrupts that live-action editors lack: a quick **whip-pan** between characters instead of a hard cut, a **snap dolly-zoom** on shock, and a **top-down or wide reveal** for the punchline.

### Gaps
- No public data quantifying "too many" zooms or shakes, or their effect on swipe-away.

---

## 7. Series and "Part 2" strategy

### Takeaway
Both YouTube and TikTok have shipped official episodic features (TikTok "Series" in 2023; YouTube "Shorts Series" announced at Made on YouTube for YPP creators, with seasons, episodes and dedicated playback). They signal that platforms want serial short-form. I found no public data quantifying how much "Part 2" posts raise follows or binge rates.

### Cited Findings
- [OFFICIAL via press] YouTube's "Shorts Series" lets YPP creators organise Shorts into TV-style seasons and episodes with custom thumbnails and dedicated playback, across web, mobile and TV. It builds on the earlier "Creator Shows" tools and is framed as a response to microdrama apps. — [Yahoo Tech: YouTube rolls out episodic feature](https://tech.yahoo.com/social-media/articles/youtube-rolls-feature-encourage-episodic-195319281.html); [daily.dev](https://daily.dev/posts/youtube-s-new-short-series-feature-brings-episodic-viewing-to-shorts-3mpihiaii); [Vocal](https://vocal.media/01/youtube-bets-big-on-serial-storytelling-with-shorts-series-feature)
- [OFFICIAL via press] TikTok launched "Series" in 2023, later a Minis Center and a standalone microdrama app, "PineDrama" (US and Brazil). Sources disagree on the date (2025 vs. January 2026). — [Yahoo Tech](https://tech.yahoo.com/social-media/articles/youtube-rolls-feature-encourage-episodic-195319281.html); [Vocal](https://vocal.media/01/youtube-bets-big-on-serial-storytelling-with-shorts-series-feature)
- [OFFICIAL] YouTube's April 2025 Shorts creation update added new editing tools (template and timeline features). — [TechCrunch, 2025-04-03](https://techcrunch.com/2025/04/03/youtube-shorts-takes-on-tiktok-with-new-creation-tools/)
- [CREATOR] Hoyos ends with a line that sends viewers to a related video. — [Demand Curve #187](https://www.demandcurve.com/newsletters/growth-newsletter-187)

### Inferences
- Use **YouTube's "related video" link** on each Short (a standard Shorts upload option in the YouTube app/Studio) to point Part N to Part N+1, or Part 1 for newcomers. Put "Part 1 ↓" or similar in the description. When eligible (YPP), group arcs into a **Shorts Series** season.
- On TikTok, use **Playlists** on the profile per arc (and "Series" if eligible, though that is paid content, not needed here). Label covers "PART 2" in the same spot every time so the profile grid reads as a series.
- Each part must **stand alone** (its own hook and payoff) because most viewers arrive mid-series from the feed. Use a 1–2 s "previously" only if it doubles as the hook. Otherwise viewers who never saw Part 1 swipe away.
- The end card "PART 3? FOLLOW!" asks a question the viewer can't act on right away. A stronger version is **"Part 3 tomorrow, follow so you don't miss it"**, spoken in a character's voice over the last shot, or a cliffhanger line, since the user posts the next part day by day (from memory notes).

### Gaps
- No public data on follow conversion or binge rate from "Part 2" Shorts, playlists or Shorts Series.
- Exact eligibility and rollout dates for YouTube Shorts Series were not confirmed from an official YouTube page (blog.youtube was blocked).

---

## 8. Thumbnails and covers for Shorts, Reels and TikTok

### Takeaway
On Shorts, covers matter mainly outside the feed: channel grid, search, Shorts shelf, and series. The feed autoplays, so the **first frame** is the real "thumbnail" for VVSA. YouTube's frame picker has long been app-only. A 2026 report says YPP creators can now upload custom Shorts thumbnails in Studio, though YouTube's own help pages disagree with each other. On TikTok and Instagram the cover drives profile-grid and search clicks.

### Cited Findings
- [OFFICIAL via secondary] YouTube's "Create Shorts" help says you can choose a frame from your Short as the thumbnail, editable only in the YouTube app, not Studio. A July 2026 report says YPP creators can now upload custom Shorts thumbnails in Studio, and the custom-thumbnail help page now lists Studio steps for Shorts, which conflicts with the Create Shorts page. — [1of10](https://1of10.com/blog/how-to-change-thumbnail-on-youtube-shorts/); [wbcomdesigns](https://wbcomdesigns.com/do-youtube-shorts-thumbnails-really-matter/); [postify](https://postify.tech/blog/youtube-shorts-custom-thumbnails); [vidIQ (not opened)](https://vidiq.com/blog/post/youtube-shorts-custom-thumbnails/)
- [VENDOR] Workaround: place a designed 1080×1920 cover as a very short first or last frame and select it with the frame picker. — [snappa](https://snappa.com/blog/how-to-change-thumbnails-on-youtube-shorts/); [aithumbnailcreator](https://aithumbnailcreator.com/blog/how-to-edit-thumbnail-on-youtube-shorts)
- [OFFICIAL via press] YouTube Shorts Series supports custom thumbnails per episode. — [Yahoo Tech](https://tech.yahoo.com/social-media/articles/youtube-rolls-feature-encourage-episodic-195319281.html)

### Inferences
- Since the pipeline already generates a cover: on YouTube, try the Studio custom-thumbnail upload for Shorts (if the channel is eligible). Otherwise append the cover as the **final frame** (~0.1 s, after the loop point) and pick it in the app. Prefer the final frame to the first, so the first frame stays a live hook.
- Cover content: both characters with exaggerated expressions, 2–4 words of large text in the centre-top safe area (the profile grid crops to about 3:4 on TikTok/IG), and a consistent "PART N" badge position for series.

### Gaps
- No quantitative data on cover impact for Shorts, TikTok or Reels CTR from search or profile.
- Current eligibility rules for custom Shorts thumbnails not confirmed at YouTube Help (could not open).

---

## 9. Titles, captions and hashtags for search (TikTok search, YouTube Shorts search)

### Takeaway
TikTok search is a monetisation input ("search value" in Creator Rewards) and indexes captions, **spoken words** (auto-transcription) and **on-screen text** (OCR), per most SEO sources (vendor-level evidence). Keywords should appear early in speech, on-screen text and the first line of the caption, without stuffing. I found no fresh official guidance on YouTube Shorts title search.

### Cited Findings
- [OFFICIAL] TikTok Creator Rewards explicitly scores "search value". Search-sourced views are reported to count under conditions that vary by source: Metricool says 5 s of watch, others say 30 s. — [TikTok Newsroom, 2024-03-18](https://newsroom.tiktok.com/introducing-the-new-creator-rewards-program?lang=en); [Metricool](https://metricool.com/tiktok-creator-next/); [Buffer](https://buffer.com/resources/tiktok-creativity-program/)
- [VENDOR] TikTok transcribes speech and reads on-screen text, so saying the keyword aloud and showing it early helps. Put the keyword in the first part of the caption, and avoid stuffing. — [Hootsuite](https://blog.hootsuite.com/tiktok-seo/); [Buffer](https://buffer.com/resources/tiktok-seo/); [CapCut](https://www.capcut.com/create/tiktok-caption-keywords-search-seo); [Semrush](https://www.semrush.com/blog/tiktok-seo/)
- [VENDOR] One unverified claim says native TikTok text may be weighted more than text burned in by CapCut or Canva. — [CapCut keywords discoverability](https://www.capcut.com/create/tiktok-caption-keywords-discoverability)

### Inferences
- Burned-in word-by-word captions likely help TikTok OCR and search, and the TTS speech is transcribed. So **the premise keyword should be spoken in the first line** (e.g., "Brutus tries the **gym** for the first time"). Put the same phrase in the hook banner and the first line of the post caption.
- Use 3–5 hashtags: 1–2 broad (#animation, #comedy), 1–2 niche (#3danimation, #funnyanimation) and 1 series tag (#bixandbrutus). Hashtag efficacy is not officially quantified (gap).
- YouTube Shorts: write a short searchable title (≤ ~40 characters visible) stating the situation, not a vague tease. This is inference, with no 2025–2026 official data found.

### Gaps
- No official TikTok document found confirming OCR or speech indexing weights.
- No official YouTube 2025–2026 guidance found on Shorts titles, hashtags or search ranking.

---

## 10. Official ranking-signal statements (YouTube, TikTok, Instagram), 2025–2026

### Takeaway
- **YouTube**: viewer choice (viewed vs. swiped) and watch behaviour; views count from first play since March 2025, with engaged views for monetisation.
- **TikTok**: the official explanation is still the 2020/2023 newsroom set of factors (interactions, completion weighted heavily, not follower count), plus the anti-repetition rule on sounds and creators. Creator Rewards scores originality, play duration, search value and engagement.
- **Instagram**: Mosseri's January 2025 statement names the top three signals as **watch time, likes per reach and sends per reach**. Sends weigh relatively more for reaching non-followers, and originality enforcement expanded in 2026.

### Cited Findings
- [OFFICIAL] Mosseri (Jan 2025): the most important ranking signals are watch time, likes and sends. Creators should watch average watch time, likes per reach and sends per reach. Likes matter more for followers and sends more for non-followers. — [Social Media Today](https://www.socialmediatoday.com/news/instagram-shares-algorithm-2025/738034/); [Socialsamosa](https://www.socialsamosa.com/news-2/instagram-reveals-key-factors-for-boosting-reach-8646916); [Buffer](https://buffer.com/resources//instagram-algorithms/)
- [OFFICIAL] Mosseri: sends per reach "is one of the most important signals we use in ranking". — [Search Engine Journal](https://www.searchenginejournal.com/instagram-algorithm-shift-why-sends-matter-more-than-ever/521389/); [Influencer Marketing Hub](https://influencermarketinghub.com/instagram-sends-per-reach-playbook/)
- [UNVERIFIED] Claims that a send is worth 3–5× a like have no Mosseri source. — noted in [Maps of India](https://www.mapsofindia.com/my-india/social-media/how-does-instagram-decide-what-appears-in-your-feed) and [dev.to](https://dev.to/stklen/instagram-reels-algorithm-2026-the-3-official-ranking-factors-mme)
- [OFFICIAL] Instagram replaces reposts with originals in recommendations, labels reposts, and removes aggregators from recommendations. In 2026 this was extended beyond Reels and judged on monthly account output. — [Instagram Creators blog](https://creators.instagram.com/blog/recommendations-and-originality); [PetaPixel 2026-04-30](https://petapixel.com/2026/04/30/new-instagram-policies-target-reposted-content/); [exchange4media](https://www.exchange4media.com/influence-zone-news/push-for-original-content-signals-bigger-reset-in-creator-economy-154828.html)
- [VENDOR, unverified] Trial Reels reportedly opened to all public accounts with 1,000+ followers in July 2025, and 3-minute Reels became eligible for recommendations in Feb 2025. — [SocialPilot](https://www.socialpilot.co/de/blog/instagram-reels-algorithm)
- [OFFICIAL] TikTok: the For You feed avoids back-to-back same sound or same creator and excludes duplicates and spam. Users can tap "Why this post". In June 2025 TikTok added topic-level feed controls. — [TikTok support](https://support.tiktok.com/en/getting-started/for-you/t); [TikTok newsroom, 2025-06-04](https://newsroom.tiktok.com/ssa-for-your-feed-announcement?lang=en-ZA); [TikTok newsroom 2023](https://newsroom.tiktok.com/how-tik-tok-recommends-video-for-you?lang=en-MY)
- [VENDOR] Third-party consensus on TikTok: watch time and completion first, then shares and saves, then likes. Follower count is not directly used. — [Buffer](https://buffer.com/resources//tiktok-algorithm/); [Hootsuite](https://blog.hootsuite.com/tiktok-algorithm/); [SocialPilot](https://www.socialpilot.co/?p=702295)
- [OFFICIAL] YouTube: views since 2025-03-31 count from play or replay, and engaged views drive YPP. — [TechCrunch](https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted); [YouTube Help](https://support.google.com/youtube/answer/2991785?hl=en)
- [OFFICIAL, 2023] YouTube (Sherman): the algorithm follows audience choice. Todd Beaupré at VidCon encouraged creators to "replace 'algorithm' with 'audience'". — [TechCrunch 2023](https://techcrunch.com/2023/08/25/youtube-demystifies-the-shorts-algorithm-views-and-answers-other-creator-questions/); [vidIQ summary (not opened)](https://vidiq.com/blog/post/youtube-shorts-algorithm/)

### Inferences
- For Instagram, the signal to design for is **sends** (DM shares). Relatable "this is you and your gym buddy" premises and an occasional "send this to your Brutus" line in the caption fit the officially named signal.
- For TikTok, **completion** is the key factor. This argues for keeping episodes close to the 61 s minimum and ending on the punchline.
- For YouTube, **VVSA plus engaged views**: hook quality dominates.
- The planned cross-posting of the same video to all three platforms is fine (it is the creator's own original content). Avoid visible watermarks from other apps, because Instagram's originality systems target reposts and aggregators.

### Gaps
- No 2025–2026 Creator Insider transcript was retrieved (YouTube hosts blocked from fetch). YouTube statements here are 2023 or policy-level.
- TikTok Creator Academy pages were not reachable or found. The current qualified-view watch threshold (5 s vs. 30 s for search) is unresolved.
- Mosseri's 2026 statements beyond originality enforcement were not found.

---

## Priority improvement list for Bix & Brutus (synthesis; evidence grade in brackets)
1. **The first frame is the hook**: conflict visible at 0.0 s, premise line spoken at ≤0.3 s, banner restates it. Track VVSA and flag <60%. [CREATOR, large sample + OFFICIAL metric]
2. **End on the punchline**: remove post-payoff end-card time, or overlay the CTA on the final shot, and use loops for standalone gags and spoken cliffhangers for arcs. [CREATOR + OFFICIAL completion signal]
3. **Aim for ~61–70 s** unless the story needs 90 s (TikTok minimum is >60 s, and APV falls with length). [OFFICIAL rule + VENDOR benchmarks]
4. **Re-hook at ~25–35 s** (reversal or new stake) and escalate every ~10 s. [CREATOR]
5. **Restore comedic beats**: ~0.4 s pause before punchlines, filled with a reaction close-up, emote or freeze, while keeping tight gaps elsewhere. [inference]
6. **Captions**: move to ~55–65% height, inside x 90–990 px; consider speaker-tinted active words; keep 1–3 words per chunk. [VENDOR]
7. **Vary interrupts**: budget punch-ins, add one shake, one freeze and one whip-pan per episode, and avoid repeating the same interrupt type within 10 s. [inference]
8. **Series plumbing**: YouTube "related video" link to the next or first part, Shorts Series when eligible, TikTok playlists per arc, consistent "PART N" cover badge, and each part standalone. [OFFICIAL features]
9. **Search**: speak the keyword in line 1, show it in the banner, and lead the caption with it; 3–5 hashtags. [VENDOR + OFFICIAL "search value"]
10. **Sound**: original signature sting; trending sound added only at upload, at very low volume, and only if not a business account; non-shrill SFX tied to physical gags; music drop before punchlines. [OFFICIAL anti-repetition and originality + user preference from memory]
