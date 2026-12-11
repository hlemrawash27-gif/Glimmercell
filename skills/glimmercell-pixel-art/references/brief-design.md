# Understand the design before making the art

Apply this to every route, including code-first construction. Prompt enhancement is an art-direction step performed by the agent, not a separate hosted service, extra tool call or permission to generate an image. A long list of style adjectives does not replace a design or motion plan.

## Interpret, design, then enhance

1. **Interpret the request in context.** Preserve the user's original wording or supplied brief. Extract the subject, purpose (game asset, scene, sheet, code demo), number of assets/actions, facing/view, native size, references, mood, colors and exclusions. Identify what the user wants viewers to recognize and what should happen over time. Separate explicit requirements, contextual requirements and your own assumptions. Inspect supplied references before locking their relevant design features; follow `reference-study.md` for construction/motion study.
2. **Understand the construction.** Name the essential silhouette landmarks and negative spaces, independently moving parts, attachments/occlusion, material roles and action mechanism. For effects, specify where energy begins, which edge leads, what trails behind, how it breaks up and how it ends. For characters, specify support limbs, pivots and follow-through. For scenes, plan each independent asset and its movement before composition. Do not settle for 'dynamic', 'beautiful' or 'smooth'.
3. **Enhance into visible decisions.** Choose compatible details the user left open: shape language, focal point, native action cell with margins, camera/facing, actual hex ramps, light direction, layer ownership, decisive poses/shapes, spacing, durations, and loop or one-shot behavior. Keep these choices proportional to the native pixel budget. For a batch, plan meaningful silhouette and motion differences, not ten palette swaps. Use the skill's craft references to turn this design into pixels.
4. **Save before execution.** Put the original request, interpretation, must-keep list, assumptions, enhanced visual brief and motion plan in `asset.brief.md`. Choose the route using SKILL.md. For code-first work, add a concise construction plan (parts, guides/pivots, key poses, timings); no synthetic image prompt or generation is required. For eligible generation, save the exact enhanced prompt beside the asset before calling the tool, with encoded dimensions first, then design, camera, part separation, approved hex list and pixel contract. Send that saved wording unchanged. Use the existing sheet manifest when applicable; no additional schema is required.
5. **Check fidelity before and after rendering.** Every must-keep detail must survive the enhancement. Compare the first native render and final playback to the original request, enhanced design and relevant references; record concrete misses and repairs. A successful tool call or script report is not evidence that the intended design was achieved. Update the plan when the user changes direction; don't redesign accepted parts during a local correction.

Keep this record concise for a simple prop or one-pixel repair. A clear request needs no extra approval round. Use context to resolve routine choices, state assumptions briefly and proceed. Ask a short clarification only if a remaining ambiguity materially changes the deliverable and context cannot resolve it.

For scenes or complex multi-part assets, include a concise **asset inventory** in this same brief before the first generation or drawing pass. Name each important visible artwork, intended native footprint/placement, route (accepted reuse, generated design, or native construction), source/prompt location, required internal moving parts, and review status. Apply [scene-assembly.md](scene-assembly.md) to decide the boundaries. This is a design checklist, not a required new JSON format or a target number of layers. Reconcile it against the actual standalone files before assembly: an omitted tree, lamp or terrain design is unfinished work even when the hero asset looks good.

## Quantity and presentation mean different things

'10 slash animations' might mean ten separately usable effects, ten frames of one effect, or ten hits in a single combo. Record the interpretation. In an established request for ten styles plus 'ten more', preserve ten independent assets. If the user says 'one rapid ten-hit combo', design ten strikes on one timeline with intentional overlaps and a final dissipation. Do not silently replace a pack with a combo, or count frames as delivered animations.

A sheet is a packaging/layout choice, not proof that adjacent cells represent separate effects. Compute sheet width/height from rows, columns and native cell sizes; do not paste `--ar 16:9` into a prompt unless that ratio matches the requested output and grid math. Use only parameters the actual tool supports. A dark presentation canvas does not imply opaque black backgrounds in transparent game sprites.

## Translate expressive language into pixel-art construction

| Desired impression | Compatible construction |
| --- | --- |
| Luminous cyan/white blade | Saturated cyan body, narrow bright core and deeper blue trailing clusters, all from the locked ramp; optional separate lighting pass. |
| High speed / motion blur | Brief strike key shape, tapered swept arc, one authored smear and delayed trail breakup on native cells; no blurred raster filter. |
| Opacity fade | Dissolve/thin/break clusters or step through approved shades in binary-alpha source; continuous alpha only in a separately supported, requested runtime presentation. |
| Fluid motion / 60fps | Deliberate silhouette changes, spacing and frame durations; a 60Hz runtime may display fewer authored poses. Do not invent 60 unique sprite frames per second. |
| Anime impact / shake | Asymmetric wind-up/strike/settle timing, a brief hard-edged impact shape and sparse directional sparks. Keep camera shake separate from sprite coordinates; add it only when it fits the requested scene/demo. |
| Vector / 3D / cinematic example wording | Identify the useful intent (clean silhouette, energy direction, strong light) and express it as flat pixel clusters under the current skill contract. An explicit request to change medium should be handled as a route/scope choice, not silently mixed into native sprites. |

## Worked enhancement: one cyan ten-hit combo

This example assumes the user/context has selected **one combo**, a **64×64** action cell and cyan energy. These choices are illustrative, not defaults for all slash requests.

**Enhanced design:** One original side-view 2D pixel-art sword-energy combo. Begin with a wide rising crescent, alternate two shorter diagonal return cuts, accelerate into narrow crossing strikes, and finish the tenth hit with a broader cleave. Keep the main arc readable; trails from older strikes thin and fragment instead of building an opaque knot. Use `#142c4c` for trailing structure, `#1f78c8` for the body, `#4de2ff` for the leading edge and `#e6ffff` for a small core/impact. Transparent background; inspect on a separate dark and light stage. Native 64×64, one image pixel per cell, hard edges, no exterior outline, blur or added colors.

**Construction/motion plan:** Separate `trail`, `slash_body`, `core`, `sparks`; lock a common combat origin and keep full arcs inside the action cell. Set ten onset times and explicit direction/length for each hit before drawing; use a slower readable opening, tighter spacing in the flurry, and a longer final breakup. Author lead/peak/breakup key shapes, let sparks travel away from contact, and end empty as a one-shot. Select total duration and frame count to retain those readable beats; split editable action projects if studio limits require it. Camera shake belongs to an optional scene/demo, never baked coordinate jitter in every cel.

**Generation adaptation, only if the route permits it:** Compute the sheet grid from the selected timeline and per-cell dimensions, prepend the actual encoded sheet size and cell layout to the enhanced design, specify pose order and approved hex list, request real transparency and validate the raw dimensions/alpha. Do not use an image prompt to bypass code-first rules or assume a generator can return exact pixel sizes.

**Code-demo adaptation, only when requested:** Reuse the same design and beat schedule in the existing runtime. Paint the native grid to an offscreen canvas and enlarge with nearest-neighbor; keep effect layers, timing and optional stage shake separate. Reuse the project's animation facilities; do not introduce GSAP merely because an example mentions it. Keep timing and palette checks alongside visual playback inspection.
