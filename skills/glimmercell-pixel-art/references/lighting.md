# Lighting stills and animation

Use light to reveal an already readable sprite or scene. Draw material highlights and shadow planes in Source first; the studio's With light pass changes visible pixel colors without editing their palette indices. The light affects opaque pixels only. It does not calculate cast shadows, wall occlusion, or true 3D surface normals, so author those in separate source layers when needed.

## Choose the shape

| Studio shape | Use it for | How it falls off |
| --- | --- | --- |
| `radial` | Torch, flame, orb, local glow | Brightest at the marker; fades with distance in every direction. |
| `cone` | Searchlight, streetlamp, projector, angled window beam | Travels from the marker along **Direction**; fades with distance and near the cone's sides. **Cone width** sets its opening angle. |
| `linear` | Sunset wash, side light, horizon, cave ambience | Changes along **Direction** without a circular boundary. The marker places the start of the wash; **Radius** sets its reach. |
| `form` | Lit side of a character or prop, shape-masked rim accent | A directional wash affects the opaque form; **Rim edge** adds extra light on contour pixels facing the source. No circular pool is drawn. |

All shapes use **Strength** for the light's lift and **Ambient** for the base level. At ambient `1`, distant pixels retain their source value; below `1`, they darken. **Radius** sets spatial reach for radial, cone, linear, and form wash. Direction is measured clockwise in canvas space: `0°` points right and `90°` points down. For cone and form, the marker is the source; the direction points from it toward the lit object. Drag the marker in With light and adjust the shape in the toolbox. The cone guide and direction line are editor indicators, not exported pixels.

**Color mapping** determines the shades. New projects use **Approved palette ramps**: author one dark-to-light palette-index list per material under **Material ramps**, then click **Apply ramps**. For example, `0, 1, 2, 3` for steel and `4, 5, 6` on the next line for cloth. Each index belongs to at most one ramp; unassigned colors stay unchanged. The light chooses discrete entries within that material and preserves the original color at neutral intensity. No RGB shade is invented, including in baked PNGs/sheets. Single-entry ramps remain fixed. Existing projects without `paletteLighting` retain **Legacy warm / cool**, which derives its original additional shades; switch explicitly and author ramps when converting an old project to palette-bound light.

**Soft pixel fade** uses ordered single-cell dithering between light levels and preserves hard edges; in Approved palette ramps it still selects only approved shades. New projects start with it off. Switch it off when it makes a tiny sprite speckled. Form/rim estimates contour direction from neighboring opaque cells, so tiny holes and noisy alpha edges can produce unwanted glints; clean the silhouette before increasing Rim edge. This is an artistic contour response, not a physical normal map. The linear and form modes can light multiple disconnected objects in the same direction; use separate authored layers for walls, floors, or objects that should block one another.

## Still and animated light

| Situation | Setting | Check |
| --- | --- | --- |
| One-frame still or fixed emitter | `light.keyframed: false` | Tune one light, then compare Source and With light at native size. |
| Moving beam, torch, or changing rim direction | `light.keyframed: true` | Set keys on decisive poses; unkeyed frames interpolate by frame duration. |

**Set key** and **Remove key** manage explicit keys. Dragging the marker or changing a lighting control while keyframing is enabled creates a key on the current frame. A scripted `frame.light` key should contain `x`, `y`, `radius`, `strength`, `ambient`, `dither`, `type`, `angle`, `spread`, and `rim`. Type and dither switch halfway between keys; numeric values interpolate, and direction takes the shorter angular path. Legacy projects missing new shape fields load as radial lights. See [project-format.md](project-format.md).

For a torch, keep the flame separate and tie the marker to its bright core. For a spotlight, key both its marker and direction as the beam sweeps. For a linear sunset, adjust angle and ambient more than marker position. For a form light, inspect the head, hands, gear, and silhouette separately so the rim follows the intended planes. Light keys hold at the ends and do **not** wrap automatically across the loop seam; compare the last and first frames in both Source and With light.

## Export review

Keep Source colors locked under [palette-craft.md](palette-craft.md). Use **Approved palette ramps** for palette-bound final art, save the approved lock and run `scripts/check_palette.py --palette palette.json baked.png` (and the final sheet/GIF). If a deliberately chosen Legacy render is needed, approve a finite lit palette and explicitly remap the derived export before accepting it under the same lock rules. Review the actual result for contrast and flicker. Keep the unlit source and its lock. Existing light shapes, animation controls and position interpolation remain available in both color modes.

Inspect every lit frame at native size and integer zoom. Check transparent edges, dither, cone side boundaries, contour glints, frame timing, and loop seam. Enable **Bake light into PNG** for a lit frame PNG or sprite sheet, then compare the exported file against With light. Keep the editable project and an unlit source export. Isolated layer exports remain unlit.
