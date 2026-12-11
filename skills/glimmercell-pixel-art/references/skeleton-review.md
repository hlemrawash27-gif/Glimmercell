# Declared skeleton review

Use this after the pose and ownership planning in [motion-rig.md](motion-rig.md). The helper uses Pillow already required by the skill. It reads `rig.skeleton` metadata, checks declared geometry against the actual cels, and renders skeleton-over-sprite contact pages. It never changes art or generates poses. The studio preserves this metadata but does not edit or animate bones; update it in the asset's drawing script when poses or frame counts change.

Add this inside an existing project's `rig` object. This example describes two joints and two poses; adapt coordinates, layer IDs, and pose count to the actual art:

```json
"skeleton": {
  "joints": [
    {"id": "hip_near", "parent": null, "rest": [8, 8], "side": "near", "layers": ["torso", "leg_near"], "radius": 1},
    {"id": "ankle_near", "parent": "hip_near", "rest": [8, 13], "side": "near", "layers": ["leg_near"], "minLength": 4, "maxLength": 6}
  ],
  "poses": [
    {"hip_near": [8, 8], "ankle_near": [8, 13]},
    {"hip_near": [8, 9], "ankle_near": [8, 13]}
  ],
  "contacts": [{"joint": "ankle_near", "frames": [1, 2], "space": "canvas", "tolerance": 0}]
}
```

- All joint coordinates are absolute native-canvas integer cells, x right/y down. Parent links describe bone topology, **not** inherited coordinate transforms. Emit exactly one complete pose per cel frame, including held frames. Hidden joints retain their anatomical positions.
- Rest poses define expected projected bone lengths. The default range is rest length ±1 cell (minimum zero), allowing rounding. Set explicit `minLength`/`maxLength` for intended squash, stretch, or foreshortening; do not widen ranges simply to silence an error. No runtime IK is implied.
- `layers` binds a joint to specific cel paint. Every listed layer must have an opaque cell within the joint's Chebyshev `radius` (0–2, default 1). At the wrist, bind hand and weapon grip layers to check the intended region. This is stronger than checking that whole layers touch somewhere, but does not prove continuity or anatomical correctness. Use `rig.attachments` and Parts review as well. Omit bindings for intentionally unpainted hidden guides; document why.
- Side colors: near orange, far blue, center pink. Stable IDs and explicit chains establish ownership; colors alone cannot infer anatomy. Sheet lines are review marks, never exported artwork.
- `contacts` declares one support interval per entry, with 1-based frame numbers. Canvas-space pins suit idle or an already traveling sprite. For an in-place walk, use `space: "world"` plus `worldOffsets: [[x,y], ...]` for virtual root travel, one entry per frame. The checker adds that offset before comparing foot positions. Do not pin the local foot for its whole cycle. Separate stance intervals so different footsteps are not falsely tied together. A seam-spanning interval may list `[lastFrame, 1, 2]`; offsets must represent a continuous virtual timeline for that check.

```bash
python skills/glimmercell-pixel-art/scripts/review_rig.py asset.glimmercell.json --output-dir rig-review --zoom 8
python skills/glimmercell-pixel-art/scripts/review_animation.py asset.glimmercell.json --output-dir pixel-review --zoom 8 --grid
```

Run from the Glimmercell repo root, or use the installed skill's script paths. Existing outputs are protected unless `--force` is passed. `rig-report.json` reports out-of-canvas joints, unexpected bone lengths, missing bound-layer paint near joints, and support drift; malformed/incomplete skeletons fail rather than silently using a rest pose. Findings are review candidates, not automatic repairs or proof that the drawing is bad. Watch final playback and compare against the reference lock; these measurements cannot judge style, weight, silhouette quality, or whether an arm belongs in front.
