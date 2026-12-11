# Generate, cut and refine sprite-sheet animation

Use this route only after the SKILL.md route gate allows generation: eligible larger art, multi-pose exploration, or an explicit generated-sheet request. Micro sprites through32×32 and clean animated characters through64×64 default to code-first layered construction/key poses, not generated final frames. Generated sheets can inform those designs without bypassing the required native construction route. Respect code-only requests and existing editable art. A user-supplied reference supplies the identity; do not generate a replacement concept. Use it as the reference for the sheet only when the task authorizes generation. Study construction/motion references as needed under [reference-study.md](reference-study.md). Keep static concept construction and manual rigging available when they fit better.

## Plan and enhance the prompt

Use [brief-design.md](brief-design.md) before this layout step: understand the requested design and action, save the enhanced visual/motion brief, and preserve its must-keep requirements. Include the actual approved hex list from [palette-craft.md](palette-craft.md) in the final prompt. A grid of ten frames is not ten separately usable animations.

Choose native frame width/height, body footprint, common origin/ground baseline, camera/facing, identity landmarks, palette roles, named moving parts, and each action's key poses. Decide loop versus one-shot. Save the enhanced prompt and the planned cut manifest before generation. Explicit size refers to every full action cell, including weapon, wings, trails and jump clearance; do not auto-crop each pose to its subject.

Specify sheet dimensions as `columns × cellWidth` by `rows × cellHeight`. State both sheet and cell dimensions, exact row/column count, row-major order, and no gutters, labels or grid paint. Require all extremities/effects to stay inside their own cell with clear margins. Ask for **actual alpha-zero transparency**, no white paper, gray shadow, backdrop or painted checkerboard. Set the tool's transparent-background option. Pale crests, blades and effects remain foreground. Pixel style and 2D game construction follow [game-character-design.md](game-character-design.md); no exterior stroke unless requested.

Generate coherent poses together, rather than unrelated image calls for every frame. An established master/reference locks the design. For a small set, one row per action is convenient. If packing many actions into one sheet causes omissions or identity drift, split into smaller action sheets using the same accepted identity reference; do not insist on forty poses at once. Reuse the user's reference without inventing an extra concept step. Keep all raw attempts.

Example layout block (replace the values and beats for the actual request):

> Output an actual 512×320 PNG, eight columns and five rows of 64×64 native pixel cells, aspect ratio 8:5. One art pixel is one image pixel. Do not enlarge. No gutters, labels or grid. The same compact right-facing 2D samurai in all forty cells, fixed game camera, proportions, palette, equipment and scale. Common local origin [27,59]. Leave room for the whole katana and strike arc. Transparent alpha-zero background from generation, no paper texture, ground shadow or white matte. Row 1: eight idle breathing poses, feet planted. Row 2: eight walk contact/down/passing/up poses for both sides. Row 3: eight distinct run contact/push-off/airborne poses for both sides. Row 4: ready/crouch/push-off/rise/apex/fall/landing/ready, one jump. Row 5: ready/anticipation/preparation/slash/contact/follow-through/recovery/ready, one attack. Maintain limb identity and hand-to-weapon contact. Preserve character landmarks and clean pixel clusters across every pose.

Add the subject's distinctive design and simplified material/shading decisions to that block; it is a layout contract, not a complete generic prompt. Exact native dimensions must be validated on the untouched generator output. If unsupported or wrong, strict generation failed. Do not silently resize and claim success. A user-accepted larger-sheet test stays a draft at its actual cut size; it does not establish native pixel quality.

## Alpha and cuts before playback

Inspect the untouched sheet's encoded dimensions, real alpha values, actual cell layout and all poses. A PNG can still contain opaque white; RGBA can still contain a translucent white matte. Inspect alpha-zero margins and gaps, and composite on light and dark backgrounds. If background fails, request a focused image-tool edit preserving the layout and pale foreground art; remeasure layout afterwards. Never color-key white blindly. If a repair still fails, keep it a rejected draft rather than repeatedly generating or shipping damaged blades.

Use `scripts/import_sprite_sheet.py` with an explicit JSON manifest. For a regular native sheet:

```json
{
  "cellSize": [64,64], "columns": 8, "rows": 5,
  "animations": [
    {"name":"idle", "row":0, "frames":[0,1,2,3,4,5,6,7], "durations":[140,140,140,140,140,140,140,140], "loop":true}
  ]
}
```

Rows/columns are zero-based. List all required actions. Frame entries are column indices. Timing belongs to the action, not a fixed sheet-wide delay. Use slower anticipation/recovery and a brief strike when appropriate.

```bash
python skills/glimmercell-pixel-art/scripts/import_sprite_sheet.py sheet.png --manifest cuts.json --output-dir imported
```

By default the raw sheet must match the native grid exactly. For an explicitly accepted non-native experiment, `--allow-non-native-draft` permits different sizes; an irregular layout additionally needs `rects`, one explicit `[left,top,right,bottom]` per sheet cell in row-major order. These are measured boundaries, not guessed semantic segmentation. The helper never resizes or repositions art. Unequal raw cuts are padded to one common canvas, with coordinates preserved, and recorded as non-native. Overlapping/out-of-range rectangles fail. A rounded crop is not automatically a correct crop: inspect it for lost limbs and neighbor bleed.

PNG cuts and animated PNG exports preserve full source alpha and color. Optional Glimmercell imports use a shared palette and binary cells only when within studio limits; partial alpha requires an explicit `--alpha-threshold 128` (or another measured threshold) on a derived copy. Inspect thresholded edges separately. The original source and PNG cuts retain full alpha. If palette/canvas exceed the studio format, the report explains why no project was written. No automatic quantization, white removal or resizing hides a failure.

## Preserve design while making it editable

A sheet import is a set of flattened pose cels, **not** an anatomical layer rig. Label it honestly. Keep raw sheet, prompt, cut manifest, lossless cuts, timing and editable cel project when supported. Never invent body-part masks by shared color or crop rectangles. When a sword, cloth, effect, lighting mask or limb needs independent editing, split the selected poses by actual ownership and reconstruct hidden surfaces under [motion-rig.md](motion-rig.md). Keep the accepted silhouette and clusters while repairing joints; a full procedural redraw can destroy the visual gain.

Use bone guides to understand support, limb identity and attachment in key poses; only record a machine-readable skeleton after mapping it to the actual artwork. Native edits take precedence over a plausible stick figure. Scene assets are still built independently under [scene-assembly.md](scene-assembly.md); a sprite sheet does not authorize generating a whole flattened scene.

When placing sheet poses in a game, register measured anatomical roots and virtual standing baselines before layering on world physics. Turn around those roots; do not mirror around an off-center frame rectangle. Normalize authored jump travel separately from its leg/cloth deformation. See the game-integration guidance in [animation-craft.md](animation-craft.md). A cut-and-play preview alone does not verify runtime anchoring.

## Review and repair

Inspect every cut at native size and integer zoom. Check changing helmet/face shapes, costume drift, body/head scale, handedness, missing limbs, detached equipment, empty/cross-contaminated frames, and clipped effects. Compare against the supplied reference or accepted sheet master. A dramatic pose change may alter bounds; bounds alone cannot prove scale drift.

Choose timing, then watch actual playback on light and dark backgrounds. Idle/walk/run need continuity through last-to-first; jump/attack normally play once. Check foot support, head bounce, weight transfer, actual contact, sword path, secondary motion and recovery. Render contact/Parts pages with existing reviewers when a valid project exists. APNG preserves alpha; GIF has binary transparency and requires a checked export. Never bulk-align frames by bounding box: that can erase intentional jumps, leans and reach. Repair root/baseline drift using measured landmarks, with offsets recorded in the source recipe.

Fix a few defective pixels/cels locally; use focused image edits for design-wide failures and recheck all affected frames. If many frames drift, regenerate a smaller action sheet from the identity reference. If that remains poor, return to the master/key-pose workflow rather than accumulating retries. Zero automated warnings does not approve the art. Native size, transparency, layout and visual/playback acceptance are separate checks. Unreviewed or failed output stays a draft and out of the finished gallery.
