# Glimmercell project format

`scripts/import_sprite_sheet.py` can import compatible sheet frames as one `Imported flattened pose` layer per animation project. It preserves PNG/APNG source cuts separately and reports when studio dimensions, colors or alpha prevent project creation. This is a cel-editing source, not an anatomical rig; separate semantic parts when needed under [generated-sprite-sheets.md](generated-sprite-sheets.md). No project-format change is required.

The current browser studio accepts canvases from 1×1 through 128×128, up to 64 palette colors, 32 layers, and 120 frames. The Python reviewer may inspect a larger scripted scene, but that does not mean the browser editor can import it. Keep scene assets within the studio limits when they need direct editing, and describe larger composites as scripted sources unless they pass `validateProject` in `src/project.mjs`.

The studio imports and exports `glimmercell/v1` JSON. `src/project.mjs` at the Glimmercell repo root is the executable source of truth. Run `npm test` in that directory after changing the format.

```json
{
  "format": "glimmercell/v1",
  "name": "Original sprite",
  "width": 16,
  "height": 16,
  "palette": ["#142c4c", "#1f78c8", "#4de2ff", "#e6ffff"],
  "paletteLighting": { "mode": "locked", "ramps": [[0, 1, 2, 3]] },
  "layers": [
    { "id": "body", "name": "Body", "visible": true, "partColor": "#e8655b" },
    { "id": "sword", "name": "Sword", "visible": true, "partColor": "#6fb8c3" }
  ],
  "frames": [
    { "duration": 120, "cels": { "body": [], "sword": [] }, "light": { "x": 0.25, "y": 0.15, "radius": 0.9, "strength": 0.9, "ambient": 0.55, "dither": true, "type": "cone", "angle": 45, "spread": 70, "rim": 0.65 } }
  ],
  "light": { "x": 0.25, "y": 0.15, "radius": 0.9, "strength": 0.9, "ambient": 0.55, "dither": true, "keyframed": true, "type": "cone", "angle": 45, "spread": 70, "rim": 0.65 }
}
```

Each cel array must contain exactly `width × height` integers in row-major order. `-1` is transparent; `0` and above index `palette`. The short empty arrays above show structure only and are not valid cels. The layer order is back to front; each frame has one cel for every layer. Frame duration is milliseconds. Light coordinates are normalized to the canvas, so `(0,0)` is its top left.

`paletteLighting` is optional root metadata. `mode: "locked"` selects existing palette entries along explicitly authored material ramps; `mode: "legacy"`, or missing metadata, retains the original warm/cool RGB-derived lighting. Each `ramps` entry is a nonempty list of zero-based palette indices ordered dark to light, with no index repeated within/across ramps. Unlisted colors keep their source shade. Neutral light preserves the original index; darker/brighter levels move toward the material ramp's ends. It works with all light shapes and frame keys, and never alters cel indices. A single-entry ramp stays fixed. No global brightness sorting or implicit material inference is performed.

For scripted construction, call `createProject(width, height, { palette: approvedHexList, ramps: [[0,1,2], [3,4,5]] })`. Supply your actual material groups; a custom palette without `ramps` starts locked with an empty mapping, so light cannot silently recolor it. The built-in fresh default is a four-color Frost ramp, and the studio's New dialog offers five authored ramp starting points, current colors or custom hex input. Imported projects retain their saved palette. **Save palette lock** exports the current approved hex list plus ramp metadata for the existing Python checker. If you replace a palette or reorder its indices programmatically, update material ramps and affected cels deliberately before validation.

`partColor` is an optional layer inspection marker, not a replacement for palette colors. `light.type` is `radial`, `cone`, `linear`, or `form`; `angle` is clockwise degrees from right in `[0,360)`, `spread` is a cone opening in `[10,170]`, and `rim` is contour strength in `[0,1]`. The four new fields are optional on import for legacy projects and default to radial, `45°`, `70°`, and `0.65`; new projects write them explicitly. `light.keyframed` is optional and defaults to static behavior for older projects. With keyframing enabled, an optional `frame.light` holds a complete light key; unkeyed frames interpolate by frame duration between neighboring keys and hold the nearest key at either end. Type and dither switch halfway; angle follows the shorter path. Sprite-sheet exports can bake the evaluated light for each frame.

Light keys do not interpolate across the last-to-first animation seam. For a looping moving light, make the terminal and opening light states visually compatible, then inspect the baked loop. A project with `light.keyframed: false` uses the root light on every frame, including a one-frame still. See [lighting.md](lighting.md) for torch and other emitter workflows.

For a scene intended to cover the full canvas, set `rig.fullBleed` to `true`. The animation reviewer then treats canvas-edge coverage as intentional while still checking frame continuity. Inspect the actual edge pixels and loop visually.

The reviewer also accepts optional `rig.loop`, `rig.attachments`, and `rig.outlineColor` metadata for one-shot endings, declared part contact, and outline inspection. These fields do not change studio rendering. See [quality-review.md](quality-review.md) for their shape and meaning.

Optional `rig.skeleton` holds a manually authored joint hierarchy, per-frame absolute native-cell poses, paint bindings, and support intervals for `scripts/review_rig.py`. See [skeleton-review.md](skeleton-review.md). It is review metadata, not studio bone controls or automatic skinning. Existing projects need no migration; keep it synchronized in the asset script when editing frames.

Optional `rig.effectTimeline` holds authored track activity, named events/contact paint and the intended empty/residue/loop ending for `scripts/review_effects.py`. See [effects-craft.md](effects-craft.md). It is additional review metadata, not a studio event editor or automatic effect simulation. Existing projects do not need it; an external `--plan` JSON can be used without changing their source. New conversion/import drafts use `paletteLighting: {"mode":"locked","ramps":[]}` so newly imported pixels retain their source shades until explicit material ramps are assigned.

For scripted drawing, import `createProject`, `addLayer`, `addFrame` and `validateProject` from the repo's `src/project.mjs`; set individual cel entries with `cel[y * width + x] = paletteIndex`. Validate and write the project JSON, then open it in the studio. Keep important body parts and props on named layers rather than drawing everything into a final PNG.
