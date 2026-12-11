# Build a scene from independent artworks

Use this when a request contains several visible things that should be designed, animated, or reused independently. “Layers” at scene scale means **separate artworks first**, then a composite. Giving pieces of a flattened scene different layer names after the fact is insufficient.

## Make the asset list before drawing

For each major element, state its native canvas or bounds, visual job, palette and light relationship, depth order, motion, and whether it needs its own internal parts. Record this asset inventory in `asset.brief.md`, including its construction route, source/prompt location and review status. A native footprint is the size occupied in the final scene, not automatically a full-scene square: plan a narrow tree, broad ground plane or small lamp at the scale where it must actually read. Leave motion/occlusion margins and retain a common scene pixel scale.

Example: a flying-plane scene can have a full-bleed sky artwork, an isolated plane artwork, and distinct near/far cloud artworks. The plane can itself contain fuselage, wings, engines, and lights. A sky can contain color bands and distant haze. A cloud bank can contain lit tops and shaded undersides. Split at both levels where independent design, material, depth, motion, lighting, editing or reuse benefits. A changing wing/flame needs actual part ownership; repainting the whole plane per frame does not provide it.

## Give companion assets the same design attention

For generation-eligible scenes, generate the important supporting artworks independently as well as the focal subject, unless an accepted existing asset or a carefully constructed native design already satisfies that role. Do not use a strong generated house as permission to improvise the rest as flat polygon trees, rock wedges and placeholder props. Native construction remains valid under the route gate; it must survive the same visible-quality comparison. Small ripples, stars, light masks and controlled effect shapes can be authored directly without separate generation calls.

Split **recognizable objects**, not arbitrary color regions or image rectangles. A convenient name such as `forest_environment` must not conceal several unfinished designs. For a layered cottage scene, consider these separately where present:

| Artwork | Useful separation and reason |
| --- | --- |
| Sky / distant landscape | Atmosphere and depth independent of foreground occlusion. |
| Trees / foliage | Separate near and far silhouettes or distinct tree designs where placement, sway or reuse differs; a coherent distant forest band can remain one artwork. |
| Ground / path / rocks / plants | Design the ground plane and path deliberately; substantial rocks, shrubs or flower clumps need their own sources when they require independent shape, placement or foreground overlap. Tiny grass clusters need not each be generated. |
| House | Keep a coherent static building together; split doors, shutters, signs or other parts when their motion/editing needs it. Do not request unrelated roof and wall styles. |
| Lantern | Design the casing/stand as an actual prop; separate flame/core and scene-light behavior. Keep emitter anchors tied to the prop. |
| Smoke / fireflies / other effects | Separate timelines and masks so effects cannot erase the scenery behind them. |

This is a decomposition example, not a mandatory object list or layer quota. A simple scene may need few assets; a rich scene needs enough independently developed art to cover its actual visible contents. More image calls alone do not improve design. A combined ground-plus-tree-plus-path generation is insufficient when those elements need independent placement, material revision or animation. Split that group **before generation**, not by pretending a flattened backdrop is editable afterward.

For a creature or character, retain one coherent accepted design and generate/refine useful part studies from that identity when the route permits it (for example wings, equipment or cloth). Match proportions, attachment boundaries, camera and palette; do not assemble unrelated limb designs from independent unreferenced prompts. Keep the rig/key-pose workflow for actual animation.

## Keep independent generation coherent

Save an enhanced prompt for each asset selected for generation. Include its intended native bounds/ratio, scene camera and scale, light direction, material-specific subset of the locked palette, silhouette/attachment landmarks and necessary negative space. State what adjacent assets must be absent. Use an accepted design as a reference when needed to maintain style; inspect it before requesting edits. A supplied plane reference covers the plane's identity, not an unrelated sky or cloud: decide reference/generation coverage per asset.

Inspect the untouched output and native conversion honestly under [generated-image-pipeline.md](generated-image-pipeline.md). Do not confuse a generated reference with an exact native bitmap or rely on downscaling to repair missing structure. Compare companions together on a native-size staging board before animation: cluster scale, detail density, material contrast and light direction should agree. If one object reads as a placeholder beside the others, revise that object's design rather than hiding it with glow, particles or more decorative layers.

An accepted existing asset may supply one element. If a previous scene contains a good plane, extract and clean **the plane alone** into its own editable asset; build the sky and clouds separately. A scene concept may guide composition, but do not make all finished elements by cutting regions from one flattened image. Generate a static reference for an element when it helps, with that element's own logical grid and ratio. Simple backgrounds or effects may be authored directly on the native grid.

## Finish and inspect each asset

Keep each major element's own editable source or reproducible source recipe and its standalone PNG, sheet, or cels in the project. For generated assets retain prompt, raw output and normalized native version separately. Design its silhouette, color clusters, lighting, and material response without relying on adjacent scene art to hide defects. Paint hidden surfaces beneath moving/overlapping objects. Animate moving assets on their own timeline; inspect all standalone frames at native size and integer zoom for holes, clipping, disconnected parts, timing, and loop seams. Keep an isolated preview of each asset. Internal parts must remain editable when they move or overlap differently.

Before assembly, reconcile the asset inventory with real files and reviews. Every important visible artwork must have an accepted source or a recorded unresolved issue. A named layer, color mask, rectangular crop or flattened concept is not evidence of an independently designed asset. Existing palette/dimension/animation scripts verify files; they cannot infer whether a forest should have been split or whether its art matches the house. Make that visual judgment explicitly.

## Assemble on one scene timeline

Only after the major assets pass their own review, place them into the scene at a shared native pixel scale. Set position, draw order, occlusion, common light direction, and parallax deliberately. Reconcile loop periods and frame durations so each element returns smoothly at the scene seam; do not reset one cloud or actor early while the rest continues. Export the composed scene, then inspect it again for overlaps, palette mismatch, cutoffs, motion continuity, and first-to-last timing. Keep the individual asset sources alongside the composed Glimmercell project. The gallery receives only the finished requested scene GIF or still PNG unless the user asks for separate deliverables.

Respect the current studio limits (128×128, 64 colors, 32 layers, 120 frames; verify the actual schema). If necessary, precompose fixed non-interacting assets **after** their independent design/review, retaining their original sources and placements. Do not flatten independently moving parts to fit or lose source editability. Neither render-layer count nor generation-call count measures asset quality.
