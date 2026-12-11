# Deliberate color ramps

Read before drawing new art or recoloring. Washed-out, chalky, pastel or muddy defaults are forbidden unless the user explicitly asks for a muted/pastel mood. Preserve requested identity colors. A low color count alone does not make a good palette.

## Lock before painting

In `asset.brief.md`, name each material/effect ramp, list its ordered hex codes, and explain shadow, midtone and highlight/core roles. Record the intended background and test against it at native size. Keep a readable deep shade, a bold saturated midtone and a bright contrasting highlight where the pixel budget allows. Use hue shifts and connected clusters rather than extra near-duplicate shades. Share shades between materials where useful; keep the skill's micro-canvas budgets.

Save the unique combined list as `palette.json`, either a JSON array of `#RRGGBB` strings or `{"palette": ["#142c4c", "#1f78c8", "#4de2ff", "#e6ffff"]}`. Scripts should load this lock or an identical explicit constant before drawing and select entries by material role/index. Keep the lock separate from a mutable project or exporter palette so checking is independent. Revise it deliberately before painting a new color; don't derive a fresh 'approved' list from the finished export.

## Punchy examples, not mandatory presets

Choose or adapt a ramp to the brief; these are alternatives, not one combined palette. Do not recolor every material like an emissive effect. Saturated mids provide identity; deep shadows provide structure; pale highlight endpoints can be correct without making the whole sprite pastel.

| Role | Shadow → midtone → bright → highlight/core |
| --- | --- |
| Verdant / Venom | `#13331e`, `#227a34`, `#4ce043`, `#d8ff75` |
| Amber / Volcanic | `#3b120c`, `#b82916`, `#ff6a1a`, `#ffd94a` |
| Frost / Blade | `#142c4c`, `#1f78c8`, `#4de2ff`, `#e6ffff` |
| Arcane / Void | `#241142`, `#6e27c5`, `#c84bff`, `#f7dcff` |
| Bone / Sand / Gold | `#4a3219`, `#b57c2a`, `#f0be46`, `#fff4b8` |

## Painting, conversion and generation

- Never RGB-average or lerp painted colors to fabricate intermediate shades. Choose discrete approved entries; no blur, soft edge blending or arbitrary off-ramp additions. Manual pixel AA, if appropriate to the brief, must also use approved entries. Motion/geometry interpolation is unaffected.
- For eligible generation, include the locked hex list and material roles in the enhanced prompt along with the existing exact-size, pixel-grid and transparency contract. Verify output; an image model does not enforce a hex list reliably.
- Automatic quantization/conversion is a draft operation. Inspect its proposed colors against the chosen ramps, then explicitly remap/repaint to the lock. Do not automatically approve every extracted shade or substitute the converter's palette for the pre-drawing lock.
- For lighting, keep the Source palette locked. The studio's **Approved palette ramps** mode selects only existing material-ramp entries for preview and baked export; author its zero-based index groups explicitly (see [lighting.md](lighting.md)). Use **Save palette lock**, then check final files against that lock. Legacy previews can still derive colors; explicitly remap an approved Legacy bake before acceptance. Keep the editable unlit source. The checker diagnoses drift; it does not recolor, clamp or change alpha for you.

## Exact membership gate

From the Glimmercell repo root (replace asset paths):

```bash
python skills/glimmercell-pixel-art/scripts/check_palette.py --palette palette.json final.glimmercell.json frame.png sheet.png animation.gif --report palette-report.json
```

Use the equivalent script path from an installed skill. It checks all frames in PNG/APNG/GIF images, RGB of every pixel with alpha greater than zero, and every declared palette color plus cel index in Glimmercell JSON, including hidden layers. Fully transparent RGB values are ignored. No color-distance tolerance; hex case is irrelevant. Reports include off-palette colors, counts and bounded coordinate samples. Exit 0 means exact membership passed; exit 1 means drift; exit 2 means invalid input. It never modifies art. It reports partial-alpha counts separately; use the existing native validator for the hard-alpha/dimension contract.

Check after every pixel modification and final encoding, including enlarged gallery GIFs. Exclude review contact pages, text labels, grids, diagnostic Parts colors and composited preview backgrounds. A passing membership check proves only adherence to the lock: inspect value separation, saturation, material identity and native readability on the actual intended background and light/dark review backgrounds. Do not 'fix' palette drift by silently extending the lock, or claim this check measures artistic quality.
