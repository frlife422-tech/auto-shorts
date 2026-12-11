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
