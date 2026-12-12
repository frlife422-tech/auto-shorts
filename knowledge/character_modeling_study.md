# Character modeling study (2026-12-11)

User verdict on prototype v1: "muito básico", and the bodies were bad, Brutus's worst of all. v1 built them with a Skin modifier over a joint skeleton, which gives tubes and balls with no anatomy. Fixing that is the priority before anything else.

## What studios do (and what we can do in code)
- Blender Studio's stylized character workflow starts with a full-body sculpt from primitives, then stylizes proportions and surfaces, then retopologizes. Source: studio.blender.org/training/stylized-character-workflow.
- **Shape language** sets the personality:
  - Brutus = inverted triangle: huge chest, delts and traps, narrow waist, small cranium, big square jaw.
  - Bix = circle/pear: big round head, soft belly, sloped shoulders, short limbs, oversized hoodie.
- Silhouette must read from every angle. Outlines help readability (80.lv).
- Cartoon eyes are either a flat or painted iris on a curved surface, or modeled balls with a separate iris/pupil and lids. Lids carry most of the attitude.

## Our technique v2: SDF sculpting in code (`tools/blender/sdf/`)
- `sdf.py`: ellipsoids, tapered capsules and rounded boxes, blended with a **smooth minimum**. This is the code equivalent of blocking a sculpt from primitives: muscles melt into each other instead of meeting at seams. Meshing uses marching cubes (scikit-image).
- **Clothes** are offset shells of the body (dilated SDF) clipped to regions. That gives them real thickness, hems, armholes and a tucked waist instead of painted regions. Cloth is built from a *smoother* union than the skin, so it bridges between the pecs like fabric.
- **Head built at design size, then scaled** (`Scaled`) so faces read on a phone. Hands are 1.3–1.35× oversized (cartoon convention).
- **Eyes:** separate white ball, iris and pupil, plus an eyelid shell. The lid height is the main acting control (Bix lazy at 0.42, Brutus alert at 0.24).
- `sheet.py` renders a model sheet (front / 3/4 / side / face close-up) with Cycles in ~1.5–2 min on 4 CPU cores.

## Open items
- Rig and pose from the SDF mesh (auto weights), then export GLB. Decide whether the final render runs in Blender (better shading) or three.js (faster).
- Mouth: shape keys / visemes for lip sync. Brow shapes per emotion.
- Bix: softer hair clumps (the current cones are too spiky), a visible hood, fabric folds at the elbows and waist.
- Brutus: temple hair artifacts under the headband, a less stiff neck/trap transition.

## References studied 2026-12-12 (user links)
- **Reel "Claude can build 3D worlds" (five free tools):** MapAnything (photos → 3D scene), Blender MCP (Claude drives the Blender UI), Hunyuan3D (photo → 3D model), UniRig (AI auto-rig), Poly Haven (CC0 HDRIs, textures, models). For us:
  - We already script Blender headless with bpy, which is what Blender MCP gives you without the UI.
  - We build our own skeleton because we know every joint, so UniRig isn't needed.
  - Hunyuan3D and MapAnything need a GPU or paid credits. They might be useful later for props, with permission.
  - **Poly Haven is the immediate win:** it is CC0 and now allowed in the environment. `sheet.py` takes `HDRI=` (studio_small_09 for model sheets). Next, its textures go into the sets (wood floors, plaster, fabric).
- **Carousel "15 Blender add-ons":** BlenderKit, HardOps/BoxCutter, Quick Fur, DecalMachine, UVPackmaster, MESHmachine, Curvy 3D, MACHIN3tools, Node Wrangler, KIT OPS, Lighter, Simply Cloth, Spring Bones, Disarray, Animax. Most target interactive hard-surface/game work, and several are paid add-ons despite the "free" title. What transfers to code:
  - **Spring bones:** secondary motion (Bix's hair and hood strings, Brutus's pecs) as a spring filter on bones.
  - **Quick Fur / curve hair:** a possible upgrade for Bix's hair.
  - **Cloth simulation:** the built-in cloth sim could drape the hoodie per pose.
  - **Scatter (geometry nodes):** set dressing.
