# Constructing small sprites on the native grid

Read this before drawing an 8×8, 16×16, 24×24, or 32×32 sprite. The generated concept can suggest identity, proportions, and colors; its pixels are not a construction plan. Work on the exact output grid. Judge each pass at 1× against the background in which the sprite will appear, then inspect at integer zoom to edit cells.

## Spend cells on recognition first

For a new design whose silhouette is still uncertain, block two or three small alternatives at the actual target size before shading: vary a major mass, stance or signature feature while preserving the brief. Compare them against the intended game background; select the version that best preserves the recognition cues and key gap. Do not generate extra alternatives for an accepted design receiving a local repair. Use [worked-micro-craft.md](worked-micro-craft.md) for original broken/repaired examples and a reproducible native-grid study script.

1. Write three recognition cues from the brief, in priority order: for example, `side-facing knight`, `raised sword`, `red cape`. Name the action's most important negative space, such as the gap between weapon and head. If these cannot fit, enlarge the action cell while retaining the character scale, or simplify the design with the user-specified dimensions intact.
2. Mark a ground row, head center, shoulder/hip line, limb contacts, and the extreme reach of gear or motion. Allocate rough regions on the grid. These are guides, not rectangles to fill verbatim.
3. Draw a one-color silhouette of the most informative pose. Deliberately keep the key gap open. At 1×, ask whether the subject, facing, and action are distinguishable. If not, move or remove whole shapes before adding color.
4. Split the silhouette into the few forms that establish anatomy and depth. Put the far limb behind, torso next, then near limb/held item. Repaint the body beneath parts that will move. For animation, make decisive silhouettes for contact and extreme poses before any in-betweens.
5. Allocate color by job: base material, shadow, light, and a small identity accent. Share a useful ramp across related parts; do not add a color merely because a generated reference contains it. Place broad connected clusters following the chosen light direction. Spend a one-cell accent only when it improves recognition at 1×.
6. Audit every remaining cell. Remove cells that create accidental bumps, close a useful gap, or make a line's step rhythm uneven. A pixel is justified by shape, material, light, or motion. If it has no job, delete it.

Apply the canvas-specific palette budgets in SKILL.md. Choose proportions from the camera, occupied bounds and recognition cues; fixed head/body pixel allocations can consume the entire canvas before margins or gear are considered. A large head can help a compact character, while another style may need a smaller head and stronger stance. The table below describes construction focus and failure checks; it does not replace those budgets:

| Canvas | Construction focus | Common failure to catch at 1× |
| --- | --- | --- |
| 8×8 | One symbol-like silhouette, one directional cue, a few contrasting value groups. Let shape carry identity; a face may be one cell or absent. | Adding a full body, face, gear, and shading when there are only 64 cells. |
| 16×16 | Clear head/torso/limb masses, one signature item or feature, deliberate limb gaps. One-cell moves are large pose changes. | A border or tiny costume marks consuming the anatomy. |
| 24×24 | Distinct near/far parts, a readable pose, selective material planes, a small focal detail. | Too many scattered shades that fragment the body. |
| 32×32 | More precise joints, gear and fabric separation, controlled highlights and a few secondary details. | Filling the extra area with texture before fixing proportions. |

The canvas is a fixed cell budget, not a mandate to occupy it all. Record approximate occupied bounds, key gaps, head-to-body ratio, and palette roles in `asset.brief.md`. Keep the same landmarks and ground anchor across views and frames.

## Build the subject's defining structure

- **Human:** Choose head-to-body proportion for the requested style. At tiny sizes, favor distinct head, torso and planted feet over individual fingers or facial features. Show facing by nose/visor placement, shoulder line, near/far limb value, and weapon side. Avoid a straight torso-to-legs column when the action needs a stance.
- **Fantasy creature or monster:** Preserve one unusual silhouette motif (horns, jaw, wings, shell, or tail) and one movement mechanism. Decide which appendages attach to which body mass before layering. Repeated spikes and markings should follow form, not appear as noise.
- **Animal:** Identify head, back/haunch, chest, tail root, and near/far legs. Quadrupeds need a weight-bearing line and distinct paw roles. A bending tail keeps its root attached while the tip travels farther.
- **Weapon and equipment:** Establish the long axis, grip, attachment to the hand, and material contrast first. At 8×8 or 16×16, a weapon may need an action cell larger than the body cell. Keep blade, handle, and hand connected in every pose.
- **Environmental object:** Identify its stable mass, base/contact plane, and characteristic protrusion or opening. Repeated objects should share a perspective, edge rhythm, light direction, and palette logic. Separate moving elements such as leaves, flame, water, or doors when they animate.

## Shape and color checks

Use 4-connected color clusters to judge solid planes; a diagonal-only connection is visually fragile. A lone contrasting cell can be an eye or glint, so inspect its role instead of deleting it automatically. Avoid parallel one-cell bands that merely trace each other and flatten the form. On a tiny sprite, prefer a clean value break over dithering or manual anti-aliasing; at 24×24 or 32×32, add a small intermediate cluster only if it improves the native-size contour. Dither a surface only when the texture or fade is meant to read, never to hide an undecided boundary.

Follow the project's no-exterior-outline default at 16×16 and below. Dark internal cells may still describe eyes, joints, folds, or occlusion. If the user requests an outline, apply it to the completed composite and check that it does not collapse the defining gaps.

After the first render, compare it with the brief and any specific construction reference. Name the largest discrepancy in silhouette, anatomy, or palette, correct that first, then rerun the native-size check. Do not use a warning-free automated report as proof of readability.

## Study a reference without copying its design

First inspect a relevant pixel-art example under [reference-study.md](reference-study.md). At native size and integer zoom, record its logical canvas, occupied bounds, major silhouette masses, negative spaces, proportion landmarks, palette roles, 4-connected shade clusters, and where the artist chose a single-cell accent instead of another broad shape. For animation, identify planted contacts, extreme poses, holds, and the seam. Then close the example and make a different silhouette and cluster layout for the user's brief. Record the URL, author, license when known, and the one construction principle learned in `asset.brief.md`; do not trace, recolor, or reuse the source pixels. Saint11's lessons on [cluster sketching](https://saint11.art/pixel_art_articles/article2/), [shading](https://saint11.art/pixel_art_articles/article4/), and [manual anti-aliasing and banding](https://saint11.art/pixel_art_articles/article5/) are separate technique tutorials, not sprite assets to copy.
