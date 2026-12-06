# Town and set design for a persistent blocky-3D town (Bix & Brutus)

Research date: 2026-12-06. Scope: how blocky/low-poly shows, channels and games build recurring sets that read well, turned into guidance for one procedural Three.js town in 9:16.

**Method note (read first).** Web search worked, but this session could not open full pages: 80.lv, gamedeveloper.com, en.wikipedia.org, atlasobscura.com and goodsniff.substack.com all failed DNS (outside the session's allowed network). So the cited findings below come from search-result summaries of those pages, not full reads. Treat them as "summary-level" evidence. Most items have only one source; I flag the ones with two or more. I found **no** primary behind-the-scenes material on how Mashles, Clutchmaker, GH'S, MemeBlock, Maizen or Kamui/Dangoheart build their sets. That part rests on inference and is marked as such.

---

## 1. How top blocky/low-poly productions build recurring sets (landmarks, palettes, density, depth, backdrops)

### Takeaway
The productions that look "rich" don't use more complex shapes. They put detail where the story or gameplay needs it, give every location a readable silhouette or palette, and add surface imperfection (wear, smudges, irregularity) to simple shapes. Lighting and post-processing (colour grade, fog, bloom) carry much of the look. None of the Roblox or Minecraft channels have published breakdowns I could find.

### Cited Findings
- **Animal Crossing: New Horizons (CEDEC 2020 talk, 2020).** Art director Kouji Takahashi kept the series' simple style in its first HD game. The team gave detail to objects and scenery according to their role in the game, and left an "imaginary gap" for the player to fill in. — [GoNintendo summary](https://gonintendo.com/stories/368281-animal-crossing-new-horizons-dev-team-talks-about-series-innovat); [Siliconera](https://www.siliconera.com/nintendo-on-how-animal-crossing-new-horizons-lovable-villagers-were-created/) (two outlets covering the same talk)
- **Animal Crossing villagers** were designed from a distinctive silhouette per species so they read at a distance, and texture and detail came after. — [Siliconera](https://www.siliconera.com/nintendo-on-how-animal-crossing-new-horizons-lovable-villagers-were-created/); [Nintendo Soup](https://nintendosoup.com/nintendo-shares-how-they-designed-animal-crossing-new-horizons-villagers/amp/)
- **Animal Crossing palette and lighting.** Fans call it more "pastel" than earlier games, and one critic says the look is "carried by its lighting" with great attention to detail. These are opinions, not developer statements. — [Bell Tree Forums](https://belltreeforums.com/threads/comparing-animal-crossing-new-horizons-graphics-to-previous-titles-in-the-series.469331/page-2); [Nintendo Everything](https://nintendoeverything.com/nintendo-needs-to-make-animal-crossing-weird-again/)
- **The LEGO Movie (Animal Logic, 2014).** Every scene was built digitally brick by brick instead of using seamless CG backgrounds. The filmmakers made sure the sets *could* physically be built from real bricks. — [Animal Logic project page](https://animallogic.com/portfolio/projects/tlm/); [LEGO.com article](https://www.lego.com/categories/adults-welcome/article/was-the-lego-movie-stop-motion) (2 sources)
- **The LEGO Movie surface wear.** About 2,000 individual brick types were given scratches, fingerprints and imperfections. Co-director Phil Lord described R&D just for fingerprint smudges. Outdoor bricks got dust, dirt and oxidation, based on macro photos of real bricks. — [Creative Bloq](https://www.creativebloq.com/3d/legomoviefeature); [Animation Magazine](https://animationmagazine.net/?p=180487); [3D World via PressReader](https://www.pressreader.com/australia/3d-world/20140520/281724087577080) (several sources agree)
- **Crossy Road (Hipster Whale, 2014).** Voxel art made in Qubicle by artist Ben Weatherall. Settling on a style that worked with the core gameplay was hard during prototyping. — [PocketGamer.biz "Making of Crossy Road"](https://www.pocketgamer.biz/making-of-crossy-road/) (single source). The "pastel cars" and "voxel jiggle" description is from a fan piece. — [Laughing Squid](https://laughingsquid.com/crossy-road-an-endless-hopper-video-game-featuring-voxel-artwork/). I found no GDC postmortem with palette details.
- **Townscaper / Bad North (Oskar Stålberg).** Townscaper builds on an *irregular* quad grid, which gives an "organic look" instead of a strict square grid. — [Sylves Townscaper grid tutorial (Boris the Brave)](https://boristhebrave.com/docs/sylves/1/articles/tutorials/townscaper.html); [irregular grid demo](https://sketchpunklabs.github.io/irregular_grid). Bad North uses Wave Function Collapse to put island dioramas together from handmade tilesets. — [80.lv WFC dioramas (summary only)](https://80.lv/articles/using-wave-function-collapse-algorithm-for-dioramas). A podcast describes Stålberg on "the vital emotional difference between encountering randomness and embracing wonk". — [ETAO podcast #94, 2020-10-13](https://etao.blog/2020/10/13/podcast-94/). His talk "Organic Towns from Square Tiles" (IndieCade Europe 2019) is the main primary source, but I could not watch it.
- **Bluey (Ludo Studio).** Backgrounds are based on real Brisbane places (Southbank, the Brisbane River, the skyline, the Planetarium, the Powerhouse, the New Farm Park toilet block), so the world reads as one authentic place. — [ACMag "The Art and Cinematography of Bluey" (2021-09-01)](https://acmag.com.au/2021/09/01/bluey/); [NFSA "Bluey's Brisbane backdrop"](https://www.nfsa.gov.au/collection/curated/blueys-brisbane-backdrop); [Brisbane City Council](https://www.brisbane.qld.gov.au/about-council/your-brisbane/things-to-do-and-see/family-friendly/see-brisbane-through-blueys-eyes) (several sources agree)
- **Bluey's Heeler house** was designed from scratch, room by room, by lead art director Catriona Drummond at the start of series 1, from Brisbane reference photos. This is the core reused set. — [It's Nice That excerpt (2025)](https://www.itsnicethat.com/features/how-we-built-bluey-s-world-cartoon-background-scenery-art-director-catriona-drummond-animation-090725); [Drummond's Substack, Ch.1](https://goodsniff.substack.com/p/creating-bluey-tales-from-the-art)
- **SpongeBob.** The sky "flowers" act like clouds and were meant to evoke a flower-print Hawaiian shirt. Because of the Tiki influence, background painters use a lot of pattern, giving a recurring backdrop motif. — [Wikipedia (via search summary)](https://www.wikipedia.org/wiki/SpongeBob); [SpongeBob BingePants podcast with Kenny Pittenger, 2021](https://omny.fm/shows/spongebob-bingepants/building-bikini-bottom-with-kenny-pittenger)
- **Roblox city builders' community advice.** Vary building heights and make each building unique. Fill sidewalks with benches, fire hydrants, street lamps, stop signs and manholes, because an "empty sidewalk" is the most common critique. Colour correction (contrast and saturation), atmosphere, bloom, fog, sun rays and clock time often matter more than the build itself. These are informal DevForum opinions. — [DevForum: Building and Showcase Tips](https://devforum.roblox.com/t/building-and-showcase-tips-update/639045); [DevForum: How do I make my street feel more alive?](https://devforum.roblox.com/t/how-do-i-make-my-street-feel-more-alive/536544); [DevForum: How can we add more detail to a city?](https://devforum.roblox.com/t/how-can-we-add-more-detail-to-a-city/1095244)
- **Low-poly kits on 80.lv.** Low-poly assets still get bevels/chamfers on edges. Some artists use big bevels so silhouettes read from a distance. Focal areas are set up with contrast and similarity, and small random variation in objects breaks uniformity. — [80.lv low-poly model kit](https://80.lv/articles/001agt-002mrs-crafting-a-low-poly-model-kit); [80.lv stylized look in environment design](https://80.lv/articles/stylized-look-in-environment-design); [80.lv creating visual interest in low-poly artworks](https://80.lv/articles/creating-visual-interest-in-low-poly-artworks) (summary-level only; pages blocked)

### Inferences
- **Common pattern.** Simple primitives plus (a) one landmark silhouette per place, (b) a palette per place, (c) dense small props along the edges where characters walk, (d) surface imperfection, and (e) strong lighting and grade. This fits a code-built Three.js town: every item is a box, a cylinder or a canvas texture.
- **Landmark per location**, based on the Animal Crossing silhouette rule (my design proposal, not sourced):
  - Pizzeria: giant pizza-slice sign on the roof plus a striped awning.
  - Gym: giant dumbbell on the roof plus a big "GYM" sign.
  - Bank: columns plus a gold coin or "$" sign.
  - Supermarket: wide glass front, shopping-cart corral and a tall pylon sign.
  - Bix's apartment building: tallest block, with a crooked TV antenna and laundry on the balcony.
  - Park: one big round tree, a fountain or a statue (possibly a Brutus statue as a running gag).
- **Palette per location:**
  - Pizzeria: red, cream and green (Italian flag).
  - Gym: dark grey with yellow and black hazard accents.
  - Bank: navy, white and gold.
  - Supermarket: white with green or orange.
  - Bix's building: faded teal or peach with peeling patches, to show he's broke.
  - Park: greens with warm wood.
  
  The shared town base stays desaturated (asphalt grey, concrete beige), so each façade colour pops.
- **Applying the LEGO "buildable + worn" lesson in code:**
  - Keep the whole town on a block grid (1 unit = 1 block) so it feels coherent.
  - Add "wear" through per-face vertex-colour jitter (±3–6% lightness), canvas-texture grime at the bottom 20% of walls, stains under AC units, cracks on the sidewalk, and a few missing or odd-coloured blocks.
- **Applying Stålberg's "embrace wonk" in code:** small deterministic offsets (seeded random) in roof heights, window sizes, sign tilt (±2–4°), and awning colours. Never perfectly repeat a façade within one frame.
- **Roblox/Minecraft channels (no sources found).** The best evidence is the DevForum consensus. Their look most likely relies on engine lighting (Roblox "Future" lighting, atmosphere, bloom) and ready-made props. The equivalent here is a good hemisphere plus directional light, fog, ACES tone mapping, AO and bloom on emissive signs.

### Gaps
- No creator breakdowns found for Mashles, Clutchmaker, GH'S, MemeBlock, Maizen or Kamui/Dangoheart. Search results were mostly SEO/aggregator spam about Maizen episodes. Watching sample videos frame by frame (e.g. with the `watch` skill) would be the way to close this.
- No numeric "props per square metre" figure exists in any source I found. Treat density as a judgement call checked on test renders.
- No Crossy Road GDC palette talk found. Townscaper talk content was not reachable.
- Full 80.lv / Game Developer / Substack articles were not readable in this session (network allowlist). Their key points are summary-level only.

---

## 2. Making a town read in a vertical 9:16 frame

### Takeaway
Compose for vertical from the start. Keep faces and key action in the middle band, away from the platform UI on the right side and bottom. Keep the area directly behind heads calm, and put detail above and below it. Use tall elements (buildings, lamp posts, signs, trees) to fill the height. Sources here are creator and vendor guides, so take them as rules of thumb.

### Cited Findings
- **Safe area.** Platform overlays sit on the right edge (YouTube Shorts' engagement-button column) and at the bottom (channel name, title, sound). Keep critical text, faces and logos in the central area. Meta, Google and TikTok safe-zone specs are mainly for ads, so preview every upload. — [reap.video safe zones guide](https://reap.video/blog/short-form-video-safe-zones); [Tella social safe zones](https://www.tella.com/docs/help/editing/social-safe-zones) (2 sources on overlays)
- **Three horizontal bands.** One creator guide splits 9:16 into upper (0–30%), middle (30–70%) and lower (70–100%) bands and puts the main subject in the middle. This is a single creator's suggestion, not a standard. — [DEV Community: vertical video composition for drama](https://dev.to/cartney/vertical-video-composition-for-drama-4-rules-they-dont-teach-c0l)
- **Faces and backgrounds.** In vertical video, faces often sit higher in the frame to leave room below for hands and props, but too much headroom makes the face feel distant. Busy backgrounds compete with the subject, and negative space should be used on purpose. Close-ups keep action readable on small screens. — [Cursa: mobile composition & safe-zone design](https://cursa.app/en/page/mobile-composition-framing-and-safe-zone-design); [TechSmith: position in vertical video](https://www.techsmith.com/blog/position-vertical-video/)
- **Compose natively.** Cropping a 16:9 shot to vertical cuts off hands, props and context and makes headroom awkward. Plan for vertical from the start. — [Cursa: vertical-first thinking](https://cursa.app/en/page/vertical-first-thinking-for-mobile-audiences); [Adweek](https://www.adweek.com/sponsored/the-worlds-most-creative-people-show-you-how-to-master-vertical-video/)
- **Silhouette readability.** Animal Crossing's rule that characters must be identifiable by silhouette at a distance supports keeping the background behind a character low-contrast. — [Siliconera](https://www.siliconera.com/nintendo-on-how-animal-crossing-new-horizons-lovable-villagers-were-created/)

### Inferences (practical spec for 1080×1920)
- **Bands** (combines the band and safe-zone guidance; my numbers):
  - Top 0–15%: sky, roofline and landmark sign. Good for an establishing "where are we" cue. Burned-in captions should not go here if the platform's top UI overlaps.
  - 15–70%: faces and action. Keep heads at roughly 35–50% of frame height in two-shots.
  - 70–100%: ground props, feet and burned-in captions (around 65–75%, above the bottom UI). Avoid the right ~12% of the frame for anything important.
- **"Clean plate behind heads".**
  - Place plain wall surfaces, the sky or a soft-focus (fogged) far background directly behind head height.
  - Put busy signage and windows above heads or off to the side.
  - In Three.js, push contrast down for background objects: exponential fog plus desaturation by distance. Characters' saturated outfits (Bix vs Brutus colours) should not match the wall behind them. Avoid a red wall behind a red shirt.
- **Vertical fillers.** Street lamps, tall pylon signs, traffic lights, palm or round trees, multi-storey façades, balconies and fire escapes. In 9:16, a single-storey building leaves an empty sky band, so most street-facing buildings should be 3–6 storeys, or framed with a lower camera looking slightly up.
- **Sign legibility** (ties to the user's earlier complaint about a half-cut gym sign):
  - Sign text should be at least ~6% of frame width in cap height at the main camera distance.
  - Use 1–3 words, bold sans-serif, light-on-dark or dark-on-light with an outline.
  - Keep the whole sign inside the safe area. Check automatically by projecting the sign's bounding box to screen space before render.
- **Depth layers** in every shot:
  - Foreground: an out-of-focus lamp post, hydrant, bin or foliage at a frame edge, partly cropped on purpose.
  - Midground: characters plus their props.
  - Background: façades, then a skyline silhouette (simple boxes in a fogged, desaturated blue-grey), then a sky gradient.
  
  These three layers give depth even with simple shapes.

### Gaps
- No official, current (Dec 2026) pixel spec for organic Shorts, Reels or TikTok overlays. Guides say to preview uploads.
- No study found that measures sign-text size against legibility on phones. The ~6% figure above is a heuristic, not sourced.

---

## 3. Town layout for a sitcom: main street, hub, establishing shots, consistent geography

### Takeaway
Long-running animated sitcoms anchor the world with a small set of recurring, recognisable locations and real-world reference. The Simpsons openly lets geography flex for gags. Bluey grounds locations in a real city. For a 60-second Short, a small, fixed, consistent map is the better choice. It makes chases and "around the block" gags readable and lets sets be reused cheaply.

### Cited Findings
- **The Simpsons.** Springfield's geography, surroundings and layout are flexible and often change to suit an episode's plot. The writers adapt the geography to the gags, and the series is intentionally contradictory. — [Wikipedia: Springfield (The Simpsons)](https://en.wikipedia.org/wiki/Springfield_(The_Simpsons)); [Atlas Obscura: Everything we know about Springfield, mapped](https://www.atlasobscura.com/articles/everything-we-know-about-springfield-mapped) (2 sources; summary-level)
- **Springfield maps.** A Simpsons Movie map has Springfield bordering Ohio, Kentucky, Maine and Nevada, which is impossible on purpose. Groening borrowed place names and geography from his Oregon hometown. — [Wikipedia](https://en.wikipedia.org/wiki/Springfield_(The_Simpsons)); [Slashfilm](https://www.slashfilm.com/1546702/the-simpsons-where-is-springfield-accidental-mystery)
- **Virtual Springfield.** The fan game was in a sense the first "real map" of Springfield, letting people see how locations fit together. The Universal Studios Springfield area was later built as a physical layout. — [PC Gamer: The story of Virtual Springfield](https://pcgamer.com/the-story-of-virtual-springfield-the-simpsons-walking-simulator-that-spawned-a-tourist-attraction/)
- **Bluey.** Series creator Joe Brumm decides which specific locations are included, and art direction then sets the look, especially for new locations. Real Brisbane landmarks recur. — [ACMag (2021)](https://acmag.com.au/2021/09/01/bluey/); [NFSA](https://www.nfsa.gov.au/collection/curated/blueys-brisbane-backdrop)
- **SpongeBob.** Background designer Kenny Pittenger helped design the core recurring buildings (SpongeBob's house, the Krusty Krab, the Chum Bucket). These are a small set of hero locations that anchor Bikini Bottom. — [SpongeBob BingePants podcast (2021)](https://omny.fm/shows/spongebob-bingepants/building-bikini-bottom-with-kenny-pittenger)
- **Rival-shops gag.** The Krusty Krab and the Chum Bucket sit across the street from each other, which drives many plots (well known; sourced here only through the Pittenger podcast listing). — [Pittenger podcast](https://omny.fm/shows/spongebob-bingepants/building-bikini-bottom-with-kenny-pittenger)

### Inferences (proposed town map; design, not sourced)
- **One "T" or "L" main street plus one side street that loops around a block**, so "around the block" chases come back to the start. Suggested layout:
  - **Main Street (hub).**
    - North side, west to east: pizzeria (with interior), bank/ATM, supermarket.
    - South side: Bix's apartment building directly across from the pizzeria (gag: his window looks at the pizza sign; he's broke and the ATM is next door), then the gym diagonally across.
    - A crosswalk with a traffic light in the middle is the default two-shot spot.
  - **East end:** the park (open sky, a break from the street palette), with a fountain or statue as its landmark.
  - **Back alley** behind the pizzeria and bank, joining Main Street at both ends. This is the chase loop: bins, crates, a fire escape, graffiti.
  - **Skyline** of 6–10 tall, simple, fogged boxes beyond the street on all sides. It is never reachable, only seen.
- **Consistency rules:**
  - Store the town as one data file (grid coordinates, façade, colours, signs) that every episode loads.
  - Each set is a camera preset inside the same world, not a separate scene.
  - Keep screen direction consistent: e.g. the gym is always screen-right of the apartment in wides. Chases then read correctly, and "Brutus runs left to the gym" means the same thing every episode.
- **Establishing shots.**
  - A reusable 1–1.5 s drone or crane shot of the hub (top-down 3/4 view, slow push-in), plus one short exterior "sign shot" per location before cutting inside. For example, a close-up of the pizzeria sign, then the interior.
  - This copies the sitcom exterior-then-interior pattern cheaply and teaches viewers the map over episodes.
- **Room to grow.** Leave 1–2 empty lots or "under construction" fences on the map for future places (a barber, a burger rival across the street, like the Krusty Krab vs Chum Bucket).

### Gaps
- No primary source (art bible or production interview) found on how Simpsons layout artists keep a location model sheet. The claim about David Silverman calling the geography "flexible" came only from a low-quality fan page and was dropped.
- Bluey's art-director Substack (which likely covers reuse and geography in detail) could not be opened.

---

## 4. Time of day, weather and seasonal variants on one set

### Takeaway
The standard method is to keep the set and change the light: colour temperature, sun angle, sky colour, fog, emissive windows and signs, and the colour grade. A colour script plans these per episode or beat. Holiday dressing (lights, snow, decorations) is an extra set-dressing layer on top of the same geometry.

### Cited Findings
- **One setup, two times of day.** A cinematographer shot a morning scene and a moonlit night scene with one lighting setup, changing only white balance and colour grade. The article notes larger productions use the same idea. — [No Film School](https://nofilmschool.com/Shoot-Day-and-Night-Scenes) (single source)
- **Light character by time of day.** Day is even and neutral, sunset soft and warm, night hard and blue. As sunset nears, the light angle drops and colours get more saturated. — [Envato Tuts+: how lighting in animation creates mood](https://photography.tutsplus.com/tutorials/how-lighting-in-an-animation-creates-mood-ambience-and-immerses-the-viewer--cms-41429); [Rosco: sunrise & sunset palettes (2017)](https://spectrum.rosco.com/index.php/2017/07/establish-sunrise-sunset-onstage-with-these-unbelievably-gorgeous-color-palettes) (2 sources)
- **Colour scripts.** A colour script is a sequential outline of colour, lighting and emotional beats, used to keep the look consistent. — [Blender Studio blog: colour scripting](https://studio.blender.org/blog/color-scripting/)
- **Engine time-of-day tools.** Roblox and Fortnite (UEFN) document lighting and colour controls (clock time, atmosphere, colour correction) for building cinematic moods from one map. — [Roblox Creator Docs: Lighting](https://create.roblox.com/docs/en-us/environment/lighting.md); [Epic: lighting and colour in UEFN cinematics](https://dev.epicgames.com/documentation/en-us/fortnite/making-cinematics-2-lighting-and-color-in-unreal-editor-for-fortnite)
- **Townscaper lighting update.** Townscaper added lighting options (time-of-day/lighting presets) to the same procedural towns. — [80.lv: Townscaper adds lighting options](https://80.lv/articles/townscaper-adds-lighting-options-flying-towns) (headline-level only)

### Inferences (lighting presets for Three.js; my values, to be tuned on test renders)
- **Preset object per time of day:** sun colour and intensity, sun elevation, hemisphere sky/ground colours, fog colour and density, sky gradient (top/bottom), exposure, and emissive multiplier for windows, signs and street lamps.
  - **Day:** sun around 45° elevation, warm white light, light-blue sky, low fog.
  - **Golden hour:** sun around 10°, orange; long shadows; a pink/peach sky gradient; signs start to glow.
  - **Night:** a dim blue moonlight key; warm windows; sign and street-lamp emissives at full with bloom; skyline windows lit as random emissive pixels on a canvas texture.
  - **Overcast/rain:** grey sky, flat light, denser fog, wet-street sheen (lower roughness on the road), and a particle rain layer.
- **Windows at night.** Canvas-texture windows with about 30–60% lit at random (seeded). Lit window colours vary between warm and cool. This is the cheapest way to make a skyline feel alive at night. Canvas-generated window textures in Three.js are a known pattern — [procedural city gist](https://gist.github.com/rodydavis/704d3218fa802670dceb17f4737fe1db); [Shamus Young, Procedural City part 2: building textures](https://shamusyoung.com/twentysidedtale/?p=2954).
- **Seasonal layer.** A toggleable "dressing" group per season, using the same anchor points on every building:
  - Winter/Christmas: string lights along awnings (emissive spheres), snow caps (white boxes on roofs and ledges), a wreath on doors, a decorated tree in the park.
  - Halloween: pumpkins and orange light.
  - Summer: umbrellas and an ice-cream cart.
  
  Today is 2026-12-06, so a Christmas variant is timely.
- **Comedy use of lighting.** Golden hour for "emotional" fake-out beats, night for "Bix sneaking pizza" episodes, rain for a sad or broke Bix. The colour script can be one line per episode in the episode JSON.

### Gaps
- No animation-industry source found that spells out how a TV series rotates time-of-day variants of the same set. The guidance is drawn from film and stage lighting and engine docs.
- No sourced numbers for "how often to vary" (e.g. what share of episodes should be night).

---

## 5. Why stylized 3D sets look cheap or simple, and the fixes

### Takeaway
The most common causes are flat lighting (ambient-only or uniform light), no contact shadows or AO, uniform flat colours, razor-sharp unbevelled edges, empty sidewalks or floors, repeated identical assets, and no scale cues. The fixes artists cite are directional key light plus sky/ground fill, soft AO, bevels or edge highlights, per-object colour and value variation, wear, clustered props, varied heights, and a colour grade with fog and bloom.

### Cited Findings
- **Flat lighting.** Ambient-only light has no direction, so surfaces read flat. The fix is a directional light plus sky light from above and ground bounce from below (hemisphere-style). — [Leadwerks forum: why is ambient light flat](https://www.leadwerks.com/community/topic/11170-why-is-ambient-light-flat); [BeamNG docs: ambient lighting](https://documentation.beamng.com/modding/lighting/ambientlighting/) (2 sources)
- **AO alone is not enough.** Used as the only light, AO gives muted, flat results "like an overcast day". As a supplement, soft AO helps define and separate objects. Too large an AO radius looks dirty. — [Blender manual: Ambient Occlusion](https://docs.blender.org/manual/pt/2.79/render/blender_render/world/ambient_occlusion.html); [Pluralsight: understanding AO](https://www.pluralsight.com/blog/film-games/understanding-ambient-occlusion); [Galacean docs: AO](https://galacean.antgroup.com/engine/en/docs/graphics/light/ambientOcclusion/) (3 sources)
- **Washed-out or too-dark looks.** Over-bright albedo makes ambient light look washed out. Too-strong AO, low exposure or wrong roughness/albedo cause flat or overly black shadows. Slightly desaturating base colours makes light colour read better. — [BeamNG docs: ambient lighting](https://documentation.beamng.com/modding/lighting/ambientlighting/)
- **Tinted ambient.** Blender's manual suggests a warm-tinted ambient for outdoor midday, RGB (0.9, 0.9, 0.8), not neutral grey. — [Blender manual](https://docs.blender.org/manual/pt/2.79/render/blender_render/world/ambient_occlusion.html)
- **Bevels.** Even low-poly kits bevel or chamfer edges. Larger bevels make silhouettes read from far away. — [80.lv low-poly model kit](https://80.lv/articles/001agt-002mrs-crafting-a-low-poly-model-kit); [80.lv stylized look](https://80.lv/articles/stylized-look-in-environment-design) (summary-level)
- **Variation and focal points.** Add small randomness to objects to break uniformity, and build focal areas with contrast. — [80.lv creating visual interest in low-poly artworks](https://80.lv/articles/creating-visual-interest-in-low-poly-artworks) (summary-level)
- **Wear and imperfection** (scratches, fingerprints, dust, oxidation) made LEGO's simple bricks look real and rich. — [Creative Bloq](https://www.creativebloq.com/3d/legomoviefeature); [Animal Logic](https://animallogic.com/portfolio/projects/tlm/)
- **Empty sidewalks** are the most-cited critique in Roblox city builds. The fixes are benches, hydrants, lamps, signs, manholes, and varied building heights with unique façades. Grade, fog and bloom "make or break" a showcase. — [DevForum: street feel more alive](https://devforum.roblox.com/t/how-do-i-make-my-street-feel-more-alive/536544); [DevForum: Building and Showcase Tips](https://devforum.roblox.com/t/building-and-showcase-tips-update/639045); [DevForum: City street suggestions](https://devforum.roblox.com/t/city-street-suggestions/2318495)
- **Baked lighting in Three.js.** A Codrops low-poly Three.js project mixed realistic lighting with low-poly models and baked lighting and shadows into textures for performance. — [Codrops (tympanus.net)](https://tympanus.net/codrops/?p=63363) (summary-level). Three.js ships a city/skyscraper generator example. — [three@0.186.1 SkyscraperGenerator.js](https://app.unpkg.com/three@0.186.1/files/examples/jsm/generators/city/SkyscraperGenerator.js)

### Inferences: procedural Three.js checklist (my synthesis; general Three.js knowledge, not verified against docs this session)
1. **Lighting rig.** A HemisphereLight (sky blue over warm ground) plus one DirectionalLight with soft shadows (PCFSoft, a shadow map of at least 2048 aimed tight at the camera area). Tone mapping is ACES Filmic with exposure tuned per time-of-day preset. Never ambient-only.
2. **AO.** A screen-space AO pass (SAO/SSAO, or the N8AO add-on) at a small radius. Also fake contact shadows: dark, soft, transparent quads under props and characters, and darkened vertex colours at wall bases and corners (cheap baked AO).
3. **Bevels.** Use RoundedBoxGeometry (three/examples) with a small radius for buildings, props and characters, or add a 1-pixel lighter edge line on canvas textures. Bevels catch the key light as highlights, which is the biggest single fix for the "cheap box" look.
4. **Colour variation.**
   - Per-instance jitter: ±4% hue, ±6% lightness on repeated items (bricks, windows, awnings).
   - A vertical gradient on walls: darker at the bottom, lighter at the top.
   - Two or three tones per material instead of one flat colour.
5. **Canvas textures.** Generate brick or panel patterns, window grids with frames and curtains (random curtain colours), grime at the bottom, posters and graffiti, and a sidewalk-tile grid with cracks. Use NearestFilter on pixel-art textures and keep texel density consistent across the town.
6. **Prop clustering.**
   - Group props in 3–5 item clusters, not evenly spaced singles. Examples: hydrant + bin + newspaper box; bench + lamp + planter; café tables under the pizzeria awning.
   - Put clusters where characters stand (doorways, the ATM, the crosswalk) and leave walking lanes clear (this also helps the existing collision/pathing engine).
7. **Signage everywhere.** Shop signs, a blade sign sticking out from the wall (it reads in vertical frames), A-frame menu boards ("PIZZA $1"), posters, a gym schedule, an "OPEN" neon sign, street-name signs, and a parking sign. Text is a cheap, high-signal detail and a joke vehicle (background gags).
8. **Scale cues.** Doors are about 2 character-heights tall, steps, kerbs, railings, parked cars, mailboxes and traffic lights, all sized to the characters. This responds to the user's earlier complaint about a barbell smaller than Brutus. Keep a single scale table (door, counter, bench and car heights relative to character height) and check it in QA.
9. **Life and motion.**
   - Idle animation in the set: a flickering neon letter, a spinning sign, steam from the pizzeria, birds, a rolling can, swaying trees, a blinking crosswalk light, and background NPC cars or pedestrians passing in wides.
   - Static sets look dead. Small motion makes the world feel alive (inferred from the DevForum "feel alive" thread).
10. **Depth and atmosphere.** Exponential fog matched to the sky gradient, a skyline layer, bloom only on emissives, a slight vignette, and a light colour grade (raise saturation a little, lift shadows toward blue or purple).
11. **Variety without repetition.** A seeded random generator per building for floors, window style, awning colour, roof props (AC units, water tanks, antennas) and balcony items. Never show two identical façades side by side.
12. **QA hook** (matches the user's stored preference to verify renders):
    - Automatically project every sign's bounds to screen space to confirm it is fully in frame and inside the safe area.
    - Run the existing overlap check on props versus characters.
    - Make a 1-fps contact sheet of each episode to review prop scale and empty areas before render.

### Gaps
- Could not read the full 80.lv "stylized production tips" or "creating visual interest" articles. Their concrete recipes (e.g. exact bevel sizes, gradient methods) are not captured.
- No sourced benchmark for how many props per frame or per square metre separates "rich" from "cluttered". This needs A/B test renders judged on a phone.
- I did not verify current Three.js API names (e.g. RoundedBoxGeometry, the N8AO package) against the docs this session. Check them against the installed Three.js version before building.
