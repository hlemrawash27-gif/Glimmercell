# Study pixel-art references without copying

## Reference route and design lock

Apply the mandatory route gate in SKILL.md first. For micro sprites and clean animated characters through64×64, use references for design/proportions and construct native layered key poses in code. Use [generated-sprite-sheets.md](generated-sprite-sheets.md) only for eligible generation/exploration or an explicit sheet request. A supplied reference prevents an unsolicited replacement concept; it can still guide an authorized animation sheet of the same character. With no supplied reference, an approved sheet can establish identity and key poses together. A separate static concept is useful when design exploration is needed, not mandatory for every sheet.

User-supplied reference -> inspect it first and do not call image generation for a new concept unless asked. Identify its purpose: exact character identity, general style, palette, anatomy, or motion. A style example is not permission to copy its character. If several supplied references disagree, the written brief and latest correction decide which features to keep. Missing poses are constructed from the chosen identity; do not silently invent a replacement design.

No supplied reference -> inspect a relevant construction/motion example and make an original silhouette study. A generated static concept is optional design exploration only when the chosen route and service permissions allow it; follow [generated-image-pipeline.md](generated-image-pipeline.md). Respect code-only requests and service restrictions. If generation is unavailable, state that and make a local silhouette/pose study from the brief and relevant construction references; do not claim to have generated a concept.

Before construction, write a short **reference lock** in `asset.brief.md`: native canvas and view; 3–5 recognition landmarks; silhouette and occupied bounds; head/torso/limb proportions; palette roles; things to omit; required action and ending. Record which details are explicit versus inferred. For each landmark record its target native-cell location or extent. When a high-resolution feature cannot survive, simplify its shape while preserving its role, rather than adding random tiny marks.

Use two distinct kinds of evidence: a design reference answers “what is it?”; a motion reference answers “how does it move?”. A static portrait or explosion peak cannot establish footfall order, strike timing, flame motion, or dissipation. Inspect relevant key frames or a sequence for those questions. Do not claim to have studied playback from a single still.

At the first native render, compare reference -> sprite -> correction for silhouette, landmarks, palette, and view. Do this before in-betweens. Repeat at the strongest action pose and final playback. Reopen the reference instead of relying on memory. Accept the delivered sprite on its own at 1×; do not use the attractive reference image to conceal unreadable or drifting final art.

## Educational study

For 16×16 items, people and small creatures, the bundled [native CC0 study library](micro-reference-library.md) provides source-verified cells plus measured construction sheets through `scripts/study_reference.py`. Use a relevant study instead of downloading another large pack when it already answers the construction question. Preserve each source's credit/license and never present bundled reference pixels as original Glimmercell output.

For a new sprite or animation, inspect at least one relevant pixel-art example before final pixel placement. Choose it for a specific construction question: scale and camera for proportions, material for shading, or motion for animation. **A study-only reference does not need to be CC0.** Its license matters if source pixels, a derivative design, or bundled image data will be distributed. When licensing is unclear, keep the reference as a link and observation only; do not ship its image with the project.

1. Open the actual image and its source page. Record creator, title, URL, native dimensions when known, and the question it helps answer in `asset.brief.md`. Record the license when it is shown; do not infer permission from a search result or a site's general label.
2. Inspect one or two useful frames at native size and integer nearest-neighbor zoom. Note occupied bounds, silhouette landmarks, negative spaces, body proportions, palette roles, connected shade clusters, and decisive one-cell accents. For animation, compare extreme poses, contacts, holds, timing, and the loop seam. `scripts/measure_reference.py` can report bounds and frequent colors, but it cannot judge anatomy or motion.
3. Write one transfer note: **observation -> decision for this brief -> how the original design differs**. Close the reference, draw a new silhouette on the requested grid, and construct original clusters. Do not trace, recolor, copy pixel coordinates, or use a reference frame as the final asset.
4. Compare the first render with the user's brief and the narrow construction lesson. Correct silhouette, proportion, or attachment problems before polishing, then inspect the result again at native size.

Prefer references matching the requested view, scale, and action over famous but irrelevant examples. Useful technique lessons include Saint11's [cluster sketching](https://saint11.art/pixel_art_articles/article2/), [shading](https://saint11.art/pixel_art_articles/article4/), and [manual anti-aliasing and banding](https://saint11.art/pixel_art_articles/article5/). Keep those as educational sources, not design templates.
