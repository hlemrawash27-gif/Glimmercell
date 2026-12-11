# Original micro construction and repair studies

Read alongside [micro-construction.md](micro-construction.md) for native sprites and [animation-craft.md](animation-craft.md) for subtle motion. These are small instructional comparisons with reproducible sources, not art presets, mandatory designs, or a claim that a technically valid sprite is professionally finished. Use the construction decision for an original user design; do not paste the example character into unrelated requests.

## Rebuild and inspect

The self-contained source is [build_studies.py](../examples/micro-craft/build_studies.py), using Pillow already required by the skill. From the Glimmercell repo root:

```bash
python skills/glimmercell-pixel-art/examples/micro-craft/build_studies.py --output-dir output/micro-craft-01
```

For an installed skill, use that skill's `examples/micro-craft/build_studies.py` path. Choose an empty directory; use `--force` only to replace a previous generated study there. It writes native PNGs, one editable layered project and palette lock per case, a labeled comparison page, and `preview.html` with actual timed motion at native size and 8× nearest-neighbor scale. The enlarged diagram is a review image with labels/backgrounds; apply palette checks to the individual art files instead.

## Repair decisions on the actual grid

| Study | Construction | Deliberate defect → targeted repair |
| --- | --- | --- |
| **8×8 lantern** | Handle opening, glass mass, metal fittings and a narrow glass highlight; no enclosing decorative outline. | An extra bright cell at `(7,0)` reads as a detached speck. Remove that cell while retaining the glass highlight and intentional handle opening. A rule that deletes every single bright cell would damage the design. The object uses the full canvas height intentionally. |
| **16×16 side-facing scout** | Head/visor and nose establish facing; scarf supplies identity; different near/far leg tones and a stance gap separate support masses. Parts have their own cels and underpaint. | Clearing row `y=7` detaches the head/shoulder region; filling `x=7,y=12..14` merges the stance. Restore the intended neck/shoulder cells and reopen that specific gap. Do not globally fill transparent areas. |
| **24×24 hatchet** | Blade planes establish a hard material; shaft continues beneath binding. Different semantic parts can share colors. | Removing the shaft at `(11..12,12..13)` opens a two-row break below the binding. Restore shaft underpaint at that joint, then inspect the grip/blade relationship. A plausible attachment point alone does not prove painted continuity. |
| **32×32 faceted rock** | A dark side, broad front and small top facet follow an upper-left key light. | Concentric bright bands make a pillow-shaded counterexample. Replace them with connected planes of unequal area, placing the small glint on the top facet. Fix the lighting model before adding surface texture. |

The script constructs each resolution independently on its native grid. It does not downsample a larger drawing, upscale one tiny mask to call it a new resolution, or use found tutorial pixels. Inspect the actual 1× thumbnails first, then the magnified clusters. These examples teach local defects; still judge the overall design against the user's brief and game background.

## Stable-silhouette shade motion

The scout project has four timed exposures with **two distinct chest-highlight states** (`180,140,180,220ms`). Adjacent repeated states are deliberate holds. The two-cell highlight changes between rows 9 and 10 inside existing torso paint; it remains visible below the scarf. Head, feet, body positions and every alpha cell stay fixed. No off-ramp shades, fades or half-pixels are introduced.

Open `preview.html`, compare native and enlarged playback, and pause on both states. This is an exercise in suggesting subtle movement with internal clusters, not a complete breathing cycle. If the shift reads only as flashing, revise the cluster shape, exposure or material placement; do not approve it simply because its silhouette is stable. For an actual breath, design chest expansion/settle and secondary cloth behavior as needed, while keeping support and joints continuous.

For a new walk/run, first draw distinct contact, passing and extension silhouettes. Check support versus swing, lean, spacing and exposure timing before polishing. Rigid part translations can establish guides; redraw bends and exposed surfaces. Keep optional smears brief and along the motion path, with contact/impact synchronized. These studies do not replace the existing rig or action workflow.

## Technique sources and ownership

The lessons motivating these original exercises include Saint11's [cluster sketching](https://saint11.art/pixel_art_articles/article2/), [AA/banding](https://saint11.art/pixel_art_articles/article5/), and [subpixel motion diagram](https://github.com/saint11/Saint11Tutorials/blob/master/Subpixel.gif), plus SLYNYRD's [tiny design](https://www.slynyrd.com/blog/2023/11/26/pixelblog-47-tiny-pixels) and [key-pose animation](https://www.slynyrd.com/blog/2018/8/19/pixelblog-8-intro-to-animation). Reference diagrams are educational observations; their pixels are not included in this example source or its outputs.
