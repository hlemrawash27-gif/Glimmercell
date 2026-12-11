---
name: glimmercell-pixel-art
description: Generate, convert, draw, animate, light, and review original layered pixel art with Glimmercell Studio. Use for character sprites, props, effects, multi-view studies, and sprite sheets.
---

# Glimmercell Pixel Art

Glimmercell is a pixel-art workflow with a companion local studio. Run `npm start` from the Glimmercell repository checkout and open `http://127.0.0.1:4173`. Installing this skill alone does not install the studio: keep or clone `https://github.com/hlemrawash27-gif/Glimmercell`, and locate the checkout by `src/project.mjs` rather than assuming a machine-specific path or folder name. Resolve `references/`, `scripts/` and `examples/` against this skill directory; repository-root commands need the separate checkout. The user's requested identity, mood, style, palette, canvas, and action lead the art. Every finished sprite pixel is one cell of its native canvas; enlarge previews only by whole-number nearest-neighbor scaling.

---

## 0. Understand → Design → Enhance (Mandatory Before Work)

For every new asset or meaningful revision, first interpret the user's intended design and action in context; do not feed their short request directly to a generator or jump straight into drawing code. Follow [brief-design.md](references/brief-design.md): preserve the original request, identify its must-keep requirements, define the visible design and motion, then save an enhanced implementation brief in `asset.brief.md` **before** placing pixels, writing drawing code or calling generation. For a small correction, update only the affected decisions rather than redesigning accepted art.

The enhancement must make concrete choices about silhouette, camera/facing, native canvas, locked hex ramps, independent parts, key shapes/poses, timing and ending. Resolve what quantities mean (variants, animation frames, or hits in one combo) using the conversation. State reasonable assumptions briefly; ask only when an unresolved choice materially changes the deliverable. Enrich unspecified details without overriding the user's design, references, size, style or existing skill rules.

Then choose the construction route below and turn that same design into a route-specific code plan or saved image prompt. Generation prompts start with the exact encoded dimensions and include the actual palette. Translate example language such as glow, blur, fades or cinematic shake into compatible pixel clusters, timed breakup and optional runtime presentation; do not silently adopt vector/3D rendering, soft RGB blending, opaque backgrounds or a different canvas. Recheck the first render and final playback against both the original request and enhanced brief.

## 1. Choose the Construction Route (Mandatory Gate)

Before drawing or generating anything, record the selected route and why in `asset.brief.md`. The user's explicit route, style, canvas and existing editable source take precedence. Otherwise apply the table in priority order: existing editable source first, micro canvas second, clean animated character third, then eligible larger/exploratory generation. A canvas fits a threshold only when both width and height fit it. An animation sheet's size is not its per-frame canvas size. Keep the requested output size unchanged.

| Condition | Mandatory Route | Why |
| :--- | :--- | :--- |
| **Code-only / hand-drawn / existing `.glimmercell.json`** | **Direct Native Layered Editing** | Honors editable sources and exact pixel control. |
| **Canvas `≤ 32×32`** (8×8, 16×16, 24×24, 32×32) | **Code-First Layered Construction** (Use references for design/proportions only; build pixels deterministically in code) | Image generators produce noisy sub-pixels and broken anatomy at micro resolutions. |
| **Characters requiring clean animation** (`≤ 64×64`) | **Code-First Layered Rig + Key Poses** (Build separate part layers + hand-tuned key poses in `.glimmercell.json` / script) | Provides control to reduce pixel boil, limb swapping, and rigid sliding; visual review still decides acceptance. |
| **Larger art / multi-pose exploration not covered by a code-first rule**, or an explicit generated-sheet request (when generation is permitted) | **Generated Sprite-Sheet or Concept Route** (`references/generated-sprite-sheets.md` / `references/generated-image-pipeline.md`) | Useful for eligible stylized sheets or concept exploration before native cleanup; subject to the earlier rules unless the user explicitly chooses this route. |

A supplied reference locks design, not implementation: inspect it first and do not generate a replacement concept unless requested. In code-first routes, references guide proportions, silhouette and palette; they do not supply finished native pixels. With no supplied reference, inspect relevant construction/motion examples under [reference-study.md](references/reference-study.md); generation is optional design exploration, not a hidden prerequisite or permission to use a hosted service. Do not copy found sprites, presets or branding. Preserve notices if third-party code is reused.

**Required Reference Reads (read ONLY what applies to your task before writing code):**
- All new art and recoloring → read `references/palette-craft.md` before choosing colors
- `8×8` to `32×32` sprites → read `references/micro-construction.md` and use the applicable construction/repair study in `references/worked-micro-craft.md`; for `16×16` items/people/creatures, inspect a matching native CC0 study under `references/micro-reference-library.md` unless the supplied reference already covers that need
- 2D game characters → read `references/game-character-design.md`
- Animation cycles & timing → read `references/animation-craft.md` and `references/motion-rig.md`; for walk/run or traveling cloth, use `references/motion-studies.md`
- Effects (slashes, fire, hits, explosions) → read `references/effects-craft.md`
- Multi-element scenes → read `references/scene-assembly.md` and `references/scene-animation.md`
- Studio JSON / lighting / review → read `references/project-format.md`, `references/lighting.md`, `references/quality-review.md`

---

## Color & Palette Enforcement (Anti-Slop Rule)

Never use washed-out, chalky, pastel, or muddy default colors unless the user explicitly asks for a muted/pastel mood. Every sprite and effect needs deliberate, high-readability ramps, clear value steps, and strong contrast against its intended background. Respect supplied identity colors and explicit palette requests.

- **Locked hex ramps only:** Before drawing, record each material/effect's ordered shadow → midtone → highlight hex ramp and its roles in `asset.brief.md`; save their combined unique colors in `palette.json`. Use only these approved colors across parts and frames. No invented off-ramp hexes mid-script. A deliberate palette revision updates the brief and lock first, then all affected frames and checks.
- **Value and saturation separation:** Typically use a deep dark shade, bold saturated midtone, and bright high-contrast highlight/core. Keep neighboring forms readable at native size. Bright near-white cores and quieter material accents are intentional ramp endpoints, not a reason to desaturate the whole sprite. Respect micro-canvas color budgets; do not add every example ramp to one sprite.
- **No muddy blending:** Never average or lerp painted RGB colors into gray/brown/pastel sludge. Select discrete ramp entries; keep edges crisp. Interpolating geometry or light position is still allowed.
- **Palette snap check:** After code drawing, conversion, recoloring or export, run `scripts/check_palette.py` with the saved approved `palette.json` against the project and final PNG/GIF/sheet files. Every non-transparent pixel must use an approved hex exactly. Fix off-palette pixels deliberately and rerun; never silently extend the lock to make a failed export pass. See [palette-craft.md](references/palette-craft.md) for the five punchy example ramps and exact commands.

Apply the same color contract in eligible image-generation prompts, including the actual approved hex list. Prompts cannot guarantee exact colors: inspect and normalize the native result before accepting it. Existing lighting previews remain available; baked final lighting needs a deliberately approved lit palette and the same export check ([lighting.md](references/lighting.md)). Diagnostic Parts colors, grids and review-page backgrounds are not production art.

---

## 2. Micro-Canvas & Pixel Budget Rules (`8×8` to `32×32`)

At small resolutions, **every single pixel carries silhouette or material meaning**. Never attempt high-res anatomy or tiny costume clutter. The color maxima below are the working budgets unless the user specifies a palette that overrides them. Proportions depend on subject, camera and style; fit all occupied parts inside the canvas and leave the needed action margins before assigning head/body space.

| Canvas | Total Colors | Proportion decision | Allowed Detail & Cluster Rules |
| :--- | :--- | :--- | :--- |
| **8×8** | **4–6 max** | Treat the figure as a symbol; allocate the few masses that establish facing and identity. | Pure silhouette + 1–2 focal eye/visor pixels max. Zero noisy diagonals. |
| **16×16** | **6–10 max** | Fit head, torso and stance inside measured occupied bounds; exaggerate the identifying feature for this camera. | Chunky shapes. Max 2–3 shades per material. No fingers, mouths, or tiny buckles. |
| **24×24** | **8–14 max** | Choose compact or longer anatomy from the reference/style; reserve gear and action clearance first. | Clear headgear/hair silhouette, distinct torso/legs, selective face landmarks. |
| **32×32** | **10–16 max** | Measure the requested camera and body type; preserve the same landmarks across poses. | Readable silhouette, 3-tone hue-shifted ramps, 2+ pixel shading clusters, clear weapon/prop separation. |

### Hard Micro-Art Rules
- **Pixel clusters over speckles:** Group shading into connected clusters of `2+` pixels. Never scatter accidental isolated `1px` noise. Deliberate eyes, glints and focal accents may be single cells; inspect and document their role instead of bulk-deleting them.
- **Hue-shifted ramps:** Shift shadows toward cooler/deeper hues (indigo, purple, deep teal) and highlights toward warmer/brighter hues (warm gold, cream, cyan) instead of flat black/white shading.
- **No accidental outlines:** Do **not** draw an enclosing exterior border at `16×16` or smaller (and default to lineless above `16×16` unless explicitly requested). Instead, enforce **strong value/hue contrast** between neighboring parts (e.g., a `1px` dark shadow crease where the near arm overlaps the torso, or darker far-leg tones so legs never merge).
- **Clean edges:** Remove accidental bumps, uneven step rhythm and orphan noise pixels. Choose runs that follow the intended contour; `2-1-2` or `3-1-3` are possible local patterns, not universal smoothing formulas. Preserve intentional crisp corners and deliberate diagonal features; never blur the edge to hide a poor contour.

---

## 3. Character Construction Protocol (5 Mandatory Passes)

When building a character in code or `.glimmercell.json`, **never draw the whole figure in one flat pass**. Construct it in this exact order:

1. **Reference Lock & Measurement Map:**
   - If the user supplied a reference, lock its defining silhouette, proportions, palette roles, facing direction, and signature landmarks. Never replace it with an unrelated concept.
   - Define `ground_y` (leave `1–2px` bottom margin on `32×32`, e.g., `y = 30`), `center_x`, `head_box`, `torso_box`, and `limb_anchors` before placing pixels.
2. **Silhouette & Layer Separation (Separate Cels):**
   - Split independently moving or overlapping parts into named layers (`far_arm`, `far_leg`, `torso`, `head`, `hair_or_cape`, `near_leg`, `near_arm`, `weapon_or_prop`, `fx`).
   - Reconstruct hidden torso/body pixels behind overlapping arms, capes, or props so nothing tears when animated.
   - Verify the solid silhouette alone reads clearly at `1×` and `4×` zoom before shading.
3. **Flat Material Blocking:**
   - Fill each part with its mid-tone base color and preserve broad readable groups. `40–60%` mid-tone coverage can be a starting example; material and focal contrast determine the actual balance.
   - Separate overlapping parts (head/collar, near arm/chest, front/back legs) using value contrast or a `1px` internal shadow boundary.
4. **Directional Volume & Cluster Shading:**
   - Lock a single light direction (default top-left `(-1, -1)`).
   - Place shadow clusters on bottom/away planes and highlight clusters on top/toward planes. Keep forms rounded and readable—never flat stripes or checkerboard dithering on tiny sprites.
5. **Focal Landmarks & Identity Check:**
   - Place high-contrast focal points last (eyes/visor, hair silhouette, scarf/crest, weapon edge).
   - Compare the `1×` sprite directly against the user's brief and reference lock before animating.

---

## 4. Character Animation Protocol (Pixel-Boil Prevention)

Never animate by regenerating the whole character from scratch per frame, and never slide a single rigid sprite block for organic actions. Pixel-boil prevention is the acceptance target, not a promise that a technique guarantees perfect art. The recipes below are starting motion specifications: tune spacing, durations and frame count to the subject, native size, input responsiveness and requested game feel. They do not require extra frames with arbitrary limb jumps. Use native image coordinates: **x right, y down**, so rising is negative Y and dropping is positive Y.

1. **Anchor & Joint Ownership:**
   - Lock `ground_y` and `anchor_x`. Identify near vs. far limbs and keep supporting feet planted in world space during stance/contact intervals. For in-place walk/run cycles, account for virtual root travel: the foot moves backward in local sprite coordinates while staying planted in world space. Do not freeze both local feet throughout locomotion.
2. **Build Decisive Key Poses First:**
   - **Idle:** Start with planted feet and a stable body. At micro sizes, try interior cluster/feature changes from [worked-micro-craft.md](references/worked-micro-craft.md) before translating the whole torso/head. If the silhouette needs a visible breath, use a small authored expansion or a `-1px → 0px` lift that preserves neck/hip underpaint. A 3–4-pose cycle around `140–180ms` per pose is one starting option; tune holds and secondary delay to the subject instead of enforcing one-cell bobbing.
   - **Walk:** Establish contact, weight acceptance, passing and opposite contact. Keep at least one supporting foot for a grounded biped walk, with a brief double-support pose where appropriate. Specify local stance-foot retreat and virtual root travel together; make the heel/toe, knees and body height agree. Preserve anatomical near/far IDs through crossings.
   - **Run:** Design a distinct gait with compressed contact, stronger drive/lean and a different recovery/spacing pattern. Include flight for a requested airborne biped run; deliberately identify a grounded/stylized gait when that is intended. Do not deliver the walk with only a shorter frame delay. Tune frame count/exposure to game feel; see [motion-studies.md](references/motion-studies.md) for an original measured example.
   - **Traveling cloth:** Pin the attachment, propagate phase along the form, and increase free-end motion away from the root. Redraw folds with the changing silhouette; inspect more than the hem. Use the cape study in [motion-studies.md](references/motion-studies.md) as a mechanism example, not a reusable cape preset.
   - **Attack (3–5 frames, asymmetric timing):**
     1. *Anticipation (`120–160ms`):* Pull weapon/arm back `1–3px`, lean torso back `1px`.
     2. *Active Strike (`50–80ms`):* Snap body forward `1–2px`, extend weapon along a clean arc, add a 1–2 frame bright slash smear on its own `fx` layer that breaks up/dissipates; native Glimmercell cels use palette indices and binary transparency. Use translucent blending only in a separate supported runtime/preview effect, never pretend the indexed cels store partial alpha.
     3. *Recovery (`100–140ms`):* Settle back toward neutral stance.
   - **Hit / Hurt (2 frames, `70–100ms` + `120ms`):** Recoil `1–2px` along the direction away from impact (choose the sign from the actual hit direction), with a brief high-contrast flash/rim shift, followed by recovery pose.
3. **Runtime Anchor & Physics Check:**
   - Measure per-pose anatomical roots (for example belt/hips) and preserve consistent joint/layer ownership. Turn around that origin, not an off-center cell rectangle containing a weapon.
   - A reference jump may already translate the body within its cell. Separate this authored travel from pose deformation before adding game physics, so vertical movement is not applied twice. Preserve bent legs and cloth motion; do not auto-center frame bounds.
   - Review a fixed-world capture with actor coordinates through takeoff, apex, landing and mid-air facing changes. For rigged art, use [skeleton-review.md](references/skeleton-review.md) / `scripts/review_rig.py` for declared geometry and actual joint-local paint checks; it does not infer anatomy or guarantee attractive motion.
4. **Seam & Loop Check:**
   - Verify the last frame transitions smoothly back into Frame 1 (for loops) or ends on a stable recovery pose (for one-shots).

---

## 5. Image Generation & Transparency Contract (When Generation Route Applies)

- **Native size enforcement:** Put the exact `W × H` requirement at the start of the prompt. For sheets, apply this to the full sheet and state the per-frame dimensions separately. Validate untouched generator output with `scripts/validate_native_concept.py candidate.png --size WxH --raw-image raw.png --require-native-generation`. Never pass off an upscaled/downscaled image as native generation. If raw dimensions fail and the tool cannot support them, report the limit and keep the strict generation stage incomplete. A larger reference plus local reconstruction requires acceptance when exact generated dimensions were demanded; repeated prompts cannot guarantee tool capabilities.
- **Prompt order:** Start with one concise exact encoded-size requirement, then write distinctive visual design, camera, silhouette and part separation, followed by the remaining technical pixel-grid contract. Save the enhanced prompt beside the asset before the call and pass that saved wording unchanged to the tool. Include `pixel art only, one equal-size square cell per pixel, hard aligned edges, flat clusters, limited palette, no blur or anti-aliasing`.
- **Sheet vs. Frame math:** For sprite sheets, calculate and request exact full-sheet dimensions and aspect ratio from rows × columns. Use [generated-sprite-sheets.md](references/generated-sprite-sheets.md) and cut losslessly with `scripts/import_sprite_sheet.py`. Explicit manifests, correct dimensions, alpha checks and measured cut boundaries remain required. The importer preserves source PNG/APNG alpha and records draft-size failures. Imported pose cels are flattened, not anatomical layers: split actual semantic parts and reconstruct hidden surfaces when clean part-controlled animation is required. Do not replace accepted artwork with rough primitives simply to claim a rig.
- **True Alpha PNGs:** Request `transparent_background: true` when supported and verify actual alpha channels before cutting. PNG/RGBA alone is insufficient: empty margins must be alpha zero, with no paper, ground shadow or translucent white matte. Preserve original alpha in PNG cuts and inspect on light/dark backgrounds. Never color-key white out of finished art (which erases pale eyes, teeth, highlights, and blades). Correct a failed generated background through the image tool and validate the result again.
- **Multi-asset scenes:** Plan the important visible objects in `asset.brief.md` before generating, using [scene-assembly.md](references/scene-assembly.md). Design and review them as standalone artworks at their intended scene footprint. For generation-eligible scenes, carry generation through the important companion assets too; a detailed generated building surrounded by rushed primitive trees, terrain or props fails the same visual review. Split assets by design, material, depth, motion, lighting or reuse needs; do not bundle the whole environment into one backdrop, fabricate layers from a finished illustration, or substitute layer count for actual separation. Keep coherent accepted designs and the route gate; not every shading cluster or effect mask needs another image call.

---

## 6. Lighting, Review & Delivery

1. **Part-Color & Silhouette Audit:**
   - Assign distinct inspection colors to adjacent parts in `.glimmercell.json` and check the studio's **Parts view** so every pixel belongs to the intended layer, then return to **Source** to verify material shading.
   - Check the **silhouette view** at `1×` and `4×`/`8×` nearest-neighbor zoom: if you cannot tell what the character is doing from the silhouette alone, fix the pose before exporting.
2. **Automated & Visual Quality Gate:**
   - Run `scripts/check_palette.py --palette palette.json` on the editable project and actual final art exports; palette membership must pass independently of color-count checks.
   - Run `scripts/review_animation.py` (and `--zoom 8 --grid` for rigged/layered animations) and inspect `motion-report.json.pixel_quality`.
   - For a suspected animation cut, stray change, stalled part or flickering shade, run `scripts/review_changes.py` on the relevant layer IDs. Its per-layer added/removed/recolored maps, exposure timeline and optional 4/8-connected color summaries locate changes without repairing or judging them automatically; see [quality-review.md](references/quality-review.md).
   - For staged effects, author the intended track lifetimes/contact events before rendering and check them with `scripts/review_effects.py` ([effects-craft.md](references/effects-craft.md)). Keep one-shot empty/residue endings and continuous loops explicit.
   - **A warning-free script report is not enough:** visually inspect every frame, attachment joint, ground baseline, and real-time playback. Treat failed visual review as unfinished work. If actual playback cannot be inspected, mark it as an unreviewed draft and keep it out of the finished-art gallery. Isolated-pixel and contact warnings are inspection candidates, not permission to erase intentional eyes or bridge every transparent gap.
   - Record technical results and visual assessment separately in the existing `asset.brief.md`. User-rejected art remains **needs revision** until the visible design is corrected; passing files or rigs cannot reset that verdict. Instructional mechanism studies are not production-quality benchmarks. Use [acceptance-trials.md](references/acceptance-trials.md) when evaluating a workflow upgrade.
3. **Studio Lighting (When Requested):**
   - Compare **Source** and **With light** side by side (`references/lighting.md`). Use the existing radial, cone, linear and form/rim modes as appropriate. Tie dynamic light keyframes to moving emitters (e.g., torch flame core). Source pixels and lighting preview remain separate; inspect baked exports when lighting is exported.
   - New projects use `paletteLighting.mode: "locked"` with explicitly authored dark-to-light material index ramps. Use **Approved palette ramps** for palette-bound lighting/export; unassigned colors stay unchanged. Existing projects without this metadata retain legacy lighting. Save the palette lock and check actual baked files.
4. **Export & Delivery:**
   - Save the editable `.glimmercell.json` project file, transparent `1×` composite/layer PNGs, sprite sheet + timing JSON, and an integer nearest-neighbor display copy (`4×` or `8×`).
   - If the user specifies a delivery folder, copy only the final standalone GIF (animation) or PNG (still) there while keeping editable project files in the workspace. When the user has pruned a gallery for a public showcase, preserve that selection: do not restore deleted/rejected art or automatically promote new trials because technical checks pass. Keep new showcase candidates in their review folder until selected.

## 7. Portable Tools & Existing Capabilities

- The executable studio schema is `src/project.mjs` at the Glimmercell repo root. Current editor limits are 128×128, 64 palette colors, 32 layers and 120 frames; verify actual imports with `validateProject`. Larger composed scenes remain scripted sources unless supported by the editor. Do not invent layer/bone editor controls.
- Keep existing native construction, concept conversion, exact-size validation, reference measurement, sheet import, animation review, skeleton review, scene assembly, multi-view work and lighting capabilities. No studio rewrite or extra MCP infrastructure is needed. Read [project-format.md](references/project-format.md), [quality-review.md](references/quality-review.md) and the task-specific references for actual formats/options.
- Use [reference-study.md](references/reference-study.md) for relevant construction/motion studies and [original-art.md](references/original-art.md) for material/cluster craft. Study-only references need not be CC0; never ship or copy reference pixels without appropriate rights. Fixed-view art needs only the requested view; recurring multi-direction assets preserve handedness, identity, palette and anchors.
- For generated concepts use [generated-image-pipeline.md](references/generated-image-pipeline.md) only after the route gate allows it. Do not connect a hosted art service or spend credits without user authorization. Save prompt, raw output, measurements, source and corrections with each asset.
- Retain editable cels, named parts, inspection colors and a reproducible drawing recipe. Prefer a targeted pose/cluster correction over rewriting the full accepted design. Preserve user-selected delivery paths and only copy accepted final art into a finished gallery.

Original Glimmercell skill text, helpers and included original examples are Copyright 2026 hlemrawash, under the adjacent [MIT License](LICENSE). Linked artists' reference works retain their own rights.
