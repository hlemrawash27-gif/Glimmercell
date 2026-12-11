# Rigged pixel animation

For an eligible [generated-sheet route](generated-sprite-sheets.md), use the anatomy and motion rules below to inspect poses and plan corrections. A flattened sheet is not a rig; do not manufacture joint metadata or split by paint color to pretend otherwise. Build explicit layers and bones when independent control or a correction requires them. The procedural rig workflow below remains available.

Use this for an animated character, creature, vehicle, or object with independently moving pieces. Before generating the concept, list the moving parts, their parent joints, and front/back order so the image prompt keeps attachments clear. After measuring the concept, assign exact native-cell pivots before final sprite pixels. Rebuild its final conversion into named parts.

## Rig map

Write an `asset.brief.md` table with one row per moving part: layer ID, local pivot `(x,y)` in native cells, parent, draw order, material, resting bounds, movement range, and what solid art must continue behind it. Separate pieces by mechanics rather than color. For a cat, useful parts are tail (hip-root pivot), far legs, torso, head/ears, and near legs. For a knight, separate cape (shoulder root), helmet plume (helmet root), helmet/head (neck), torso, far/near legs (hips), sword arm (shoulder), sword (hand), and effects. Shared paint does not make cape and plume one part. A prop must meet its hand at the declared pivot in every pose.

Keep far parts behind the torso and near parts in front. At a crossing, change cel ownership or draw order deliberately. Reconstruct the torso/hip/neck surface normally hidden by moving layers. A rigid transform cannot reveal transparent holes where intact anatomy should be. Check the assembled silhouette and Parts view after every split.

The local pivot is invariant for a rigid part. A flexible part has a fixed root and a traveling tip. Move a cape, tail, plume, flag, or cloth strip with a bent curve or row/column offsets that increase gradually away from the root; moving the whole mask by `(dx,dy)` gives the root a tear. At small sizes, draw a few clean key shapes instead of forcing a distorted transform.

For a continuous wind wave, track multiple points/sections between root and tip. Their phase should progress along the material, rather than every section reaching its extreme simultaneously. Carry fold/shadow shapes with the deformation and check that the root remains painted through the loop seam. [motion-studies.md](motion-studies.md) provides an original editable cape and a distinct walk/run example with real paint bindings; use its construction mechanism without copying its design into unrelated work.

## Motion recipes

These are starting poses, not locked frame counts. Scale the offsets to the native canvas and the subject's weight. Keep movements to whole pixels and review at real playback speed.

| State | Root motion | Secondary motion | Contact rule |
| --- | --- | --- | --- |
| Breathing idle | stable support; try interior-cluster motion first on micro sprites, then authored expansion/lift only when the form needs it | cape or tail tip follows the chosen breath phase; plume follows head and flexes separately | feet/paws stay planted; neck, hips, shoulder, and hand remain connected |
| Biped walk, 6–8 frames | torso rises at push-off and lowers at contact, usually by one cell | opposite legs swing in opposite directions; arms/cloth counter-swing with a delayed tip | one foot bears weight while the other passes; pivot stays at hip, not the boot |
| Quadruped locomotion | body bob follows the selected gait and support phases | study the species and gait: a four-beat walk differs from diagonal-pair trot, pace, bound, or gallop | label each paw and contact phase; do not impose paired diagonal motion on every walk |
| Attack | anticipation 1–2 cells against the strike, fast full extension or a deliberate smear, then recovery | cape, tail, hair and plume lag the body; weapon follows the hand | show one clear contact/impact pose; return to the starting stance for a loop |

For 16×16, a one-cell move is large. Simplify timing and key poses before increasing offsets. At 64×64 or larger, use more joints and secondary delay, while keeping silhouette and material planes readable at 1×. Do not use a numerical recipe when it contradicts the requested movement or the actual anatomy.

## Attachment and repair

Declare a root point for each child layer and a matching parent anchor. Before export, measure their distance and check that the painted shapes actually touch or overlap where anatomy requires. If a transform opens a one-cell gap, bridge only that known joint using its intended underpaint color and draw order, then inspect the entire frame. Never flood-fill arbitrary transparent holes, close all gaps globally, or bridge purposeful negative space between limbs. If a gap is larger or the contour remains wrong, redraw the key pose and in-betweens.

Run `review_animation.py --zoom 8 --grid` after rendering. The grid contact page places an 8× native-cell grid under each clean frame; compare adjacent frames and the last-to-first seam. In the normal and Parts pages, check: root contact, hidden anatomy, foot support, head/gear proportions, cape/plume waves, silhouette holes, stray pixels, clipping, and frame timing. Fix visible errors even when the motion report has no warnings.

## Skeleton to pixels

Build the pose structure from the chosen reference, not a generic humanoid pasted into every design. Label anatomical left/right from the subject's perspective and near/far from the camera. Fore/hind describes an animal's shoulders/hips, not screen position. Keep IDs stable when limbs cross; record any deliberate occlusion change separately. Never infer ownership just from darker paint.

| Subject | Useful chains | Specific checks |
| --- | --- | --- |
| Player / humanoid | pelvis -> chest -> neck -> head; shoulder -> elbow -> wrist -> grip; hip -> knee -> ankle -> toe on each side | Grip follows the intended hand; hips stay connected; shield and sword keep handedness. |
| Quadruped | pelvis -> chest -> neck -> head; separate near/far forelimbs from shoulders and hindlimbs from hips; pelvis -> tail root -> tail tip | Identify all four limbs; a visible raised rear ankle/hock is not automatically a backward knee. Use species reference for joint bends and gait. |
| Flying creature | torso -> wing root -> elbow/wrist -> tip on each side, plus head and legs | Draw wing membrane/feathers between joints as fresh shapes; a rigidly rotated wing crop is rarely enough. Preserve wing attachment through upstroke/downstroke. |
| Boss / unusual anatomy | core plus one chain for each actual appendage, jaw, armor panel, tentacle, or weapon | Inventory actual limbs; do not force human anatomy on invented designs. Separate rigid shells from flexible connectors and effects. |

1. Measure joint landmarks on the native design. Record resting segment lengths, bending direction, allowed shortening for foreshortening, and anchors for clothing/equipment. At 8–16 pixels use only joints that affect readable silhouettes; many bones may share a small number of cel layers.
2. Block key poses with joint points and lines; inspect contact, balance, reach, and negative spaces before painting in-betweens. Keep support-phase feet fixed in **world** space. For in-place cycles, account for virtual root travel; do not erroneously freeze both local feet throughout a walk.
3. Draw pixel clusters around each posed chain, maintaining the reference lock. Reuse a rigid part only when it survives native-scale rotation/translation cleanly. Redraw bends, foreshortening, flexible silhouettes, and exposed underpaint. Round final raster coordinates to native cells and repair contours; never antialias a tiny limb to disguise a bad transform.
4. Preview skeleton over composite and Parts view. Bind joint coordinates to actual layer paint, not a plausible stick figure floating over unrelated cels. Keep the skeleton metadata synchronized when adding, deleting, or rearranging frames; the studio does not update it automatically.
5. Run [skeleton-review.md](skeleton-review.md) and the existing animation review. Inspect joint-local contact, lengths, foot support, and every crossing. A correct skeleton can still have ugly art; repeat the reference-to-sprite comparison after skinning.

This is a local pose-and-cel workflow, not a new runtime or automatic skeletal deformation engine. Godot's [cutout animation documentation](https://docs.godotengine.org/en/stable/tutorials/animation/cutout_animation.html) illustrates hierarchy and mixing cutout with cel animation; no Godot dependency is needed here. For gait distinctions, see the [USDF gait explanation](https://www.usdf.org/EduDocs/The-Horse/HowManyGaitsAreThere_2007_Jan.pdf); inspect the actual species/action before adapting it.
