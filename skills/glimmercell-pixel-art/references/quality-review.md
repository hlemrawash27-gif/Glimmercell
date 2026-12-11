# Pixel quality review

Run `scripts/check_palette.py --palette palette.json` on the editable project and all final production PNG/GIF/sheet exports using the pre-drawing lock from [palette-craft.md](palette-craft.md). A nonzero result blocks acceptance until drift or invalid input is corrected. Do not generate the lock from the files being checked. Membership is an exact deterministic check; readable contrast, saturated midtones, and intentional material ramps still require native-size visual review. Exclude diagnostic pages and Parts overlays.

Before delivery, compare the native master and key poses against the design reference using [game-character-design.md](game-character-design.md). Assess silhouette, camera, proportions, material shapes, preserved landmarks, and action readability. Watch actual timed playback at native and enlarged size. If that review cannot be performed, mark the animation as a draft with playback review pending; a source sheet or passing report does not fulfill it. Do not put visually rejected or unreviewed work in a finished-art gallery.

A public showcase is a curated selection, not an export directory. Preserve the user's removals and explicit rejections. Keep new candidates separate from that selection and keep technical status distinct from visual acceptance. When packaging a curated gallery, use explicit filenames; a missing selected file must not trigger recovery from an older draft, backup or project output. Instructional fixtures may remain in the skill as clearly labeled teaching examples without being advertised as finished artwork.

Run `scripts/review_animation.py` on an editable project after the first native-grid pass and again after repairs. It preserves the existing Source and Parts sheets, GIFs, and `motion-report.json`. For sprites up to 32×32, it also writes `silhouette-native-*.png` and enlarged `silhouette-*.png` pages. Check the native silhouettes against the requested subject, facing, and action before reading magnified details.

`motion-report.json.pixel_quality` gives coordinates in native cells:

- `isolated_opaque`: a painted cell with no opaque neighbor in any of eight directions. Often a mistake in a character; sometimes an intentional spark, star, or eye separated from the body.
- `diagonal_only_contacts`: a painted cell touching the art diagonally but not through an edge. Inspect thin limbs, straps, tails, and one-cell bridges; a diagonal connection may be intentional.
- `single_color_cells`: a cell with no same-color neighbor in eight directions. Inspect it as a possible stray shade. Eyes, glints, buckles, and material accents may be correct.
- `palette.unused_indices`, `duplicate_used_indices`, and `near_used_indices`: palette housekeeping candidates. Near means every RGB channel differs by at most 10; it is a prompt to compare roles, not an instruction to merge colors.
- `transitions`: changed alpha cells between adjacent frames and, for a loop, across the last-to-first seam, including counts for each layer. A large count is a location cue for closer playback inspection, not automatically a broken frame.
- `attachments`: optional, declared layer contacts that became empty or opened a gap. This tests proximity anywhere on the layers, not contact at a particular joint. For intended joint locations, use the additional [skeleton review](skeleton-review.md) and inspect Parts view.
- `outline`: present only when `rig.outlineColor` is declared. It reports how many exposed edge cells use that color in each frame. Compare coverage alongside the silhouette; a changing ratio alone does not prove a bad outline.

Small-sprite cell diagnostics are limited to canvases no larger than 32×32 in either dimension. Larger scenes retain the existing review and palette/transition reports without a costly per-cell findings list. A warning-free report does not establish readable anatomy or good motion.

## Layer changes and exposure timing

For a difficult motion defect, use the additive, read-only helper (Pillow only):

```bash
python skills/glimmercell-pixel-art/scripts/review_changes.py asset.glimmercell.json --output-dir review-changes --layers near_leg far_leg cape --components --zoom 8
```

Run from the Glimmercell repo root, or use the installed skill's script path. Replace example IDs with actual layer IDs or unambiguous exact names. Omit `--layers` for all layers, including hidden ones. `--components` is optional and can be slower on large projects; select the relevant parts first. Choose a dedicated output subfolder; an existing nonempty directory is protected unless `--force` is given. The input project is never changed.

The output contains `layer-*-changes-*.png`, `timing.png` and `change-report.json`:

- **Green:** newly painted cells; **red:** removed cells; **cyan:** changed RGB on a still-painted cell; **gold:** changed palette index with identical RGB. Gray is unchanged painted context. These colors are diagnostic markers, not production art. Each page identifies source/target frames and the loop seam.
- The JSON reports exact counts and at most 24 coordinate samples per category/transition. Frames are 1-based; coordinates are native cells. A one-shot omits last-to-first; a still has no fabricated transition. A zero-change part can be intentional support, a held pose or an animation omission—decide from the brief.
- Color summaries give same-RGB 4-connected and 8-connected component counts, area histograms, per-color statistics and bounded singleton samples for each selected layer/frame. Duplicate hex entries share a color for this measurement. A 4/8 difference identifies diagonal links; it does not establish a tear. Eyes, glints, sparks and purposeful negative space still require inspection.
- `timing.png` shows exposure widths proportional to actual duration; the report gives exact start/end milliseconds. It does not invent strike/contact events. Use the authored motion plan to determine whether timing and contact agree.

Layer-local reports include paint hidden by other layers. Compare them with the composite and Parts pages before diagnosing visible noise. A lower cluster count does not imply better art; these measurements do not detect anatomy, certify silhouette readability, reliably classify all banding, or authorize automatic cleanup.

## Optional review metadata

For effects with an authored phase plan, use `scripts/review_effects.py` under [effects-craft.md](effects-craft.md) to compare actual layer lifetimes/contact paint/endings with that plan. It supplements the existing dimension, palette, source/Parts and playback checks. For workflow upgrades, keep technical results separate from visual acceptance using [acceptance-trials.md](acceptance-trials.md); a user-rejected design remains a visual revision task.

The existing `glimmercell/v1` format accepts a root `rig` object. These fields guide review without altering the studio's pixels or layer behavior:

```json
"rig": {
  "loop": true,
  "groundY": 14,
  "attachments": [
    {"parent": "torso", "child": "head", "maxGap": 0},
    {"parent": "hand", "child": "sword", "maxGap": 0}
  ],
  "outlineColor": "#241a32"
}
```

`maxGap: 0` allows the two layers to overlap or touch through an edge or corner. Set a larger value, up to 3, only when the design intentionally leaves blank cells between those parts. Omit an attachment when there is no continuous contact, such as a projectile after release. Set `loop: false` for a one-shot; the reviewer then skips the seam comparison and writes a non-looping inspection GIF. Omit `outlineColor` for artwork without an enclosing contour. Existing `rig.fullBleed` remains supported.

Inspect the actual cells reported, then decide whether to redraw, keep, or document the exception in `asset.brief.md`. Do not bulk-delete isolated cells or auto-join all gaps: those operations can erase eyes, effects, and deliberate negative space. Re-run the reviewer after corrections and watch the full animation at game size and real timing.
