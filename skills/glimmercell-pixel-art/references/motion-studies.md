# Original walk/run and traveling-cloth studies

Use these with [animation-craft.md](animation-craft.md), [motion-rig.md](motion-rig.md) and [quality-review.md](quality-review.md). The goal is to transfer a mechanism to the user's original design. The included art is instructional, not a preset character, a finished game pack or evidence that passing tools proves attractive motion.

## Rebuild and inspect

[build_studies.py](../examples/motion-craft/build_studies.py) and its adjacent [viewer.html](../examples/motion-craft/viewer.html) require only the existing Pillow dependency. From the Glimmercell repo root:

```bash
python skills/glimmercell-pixel-art/examples/motion-craft/build_studies.py --output-dir output/motion-craft-01
```

Use the equivalent installed-skill path when needed; keep both example files together. The builder saves its intent brief and explicit hex locks before drawing. It refuses to silently replace a different lock. Choose an empty output directory, or use `--force` for a previous generated study. Outputs include independent cels, source PNGs/layer PNGs, sheets, timing, layered projects and a self-contained `preview.html` with native/8× playback, quarter speed, pause and light/dark stages. World-travel lanes enlarge by 4× and intentionally reset after four complete cycles.

## A walk and a run with different mechanics

The original 24×24 courier uses separate head, torso, near/far arms, near/far legs and scarf. The dark far parts stay anatomically far during crossings. Head, shoulder and hip underpaint remain present as limbs move. The run has a forward chest/head offset relative to the hips, stronger arm drive, compressed stance and two flight poses. It is drawn from a separate pose table, not produced by playing the walk faster.

| Study | Key construction | Exposure example |
| --- | --- | --- |
| Walk | Near contact, weight acceptance, far passing, up/reach, opposite contact, then the other half. At least one boot supports the body; contact poses include brief double support. | Eight poses at 110ms = 880ms |
| Run | Near contact, compression, push/drive, flight/reach, then the opposite side. Both boots leave the ground in poses 4 and 8. | Eight poses at 80ms = 640ms |

These are chosen demonstration timings, not mandatory counts or speed limits. A different subject, small canvas or responsive game may need fewer poses, different exposures or a grounded stylized gait. Study the selected gait rather than enforcing this biped on every creature.

**Measure support:** the courier's virtual root advances two cells per exposure, sixteen per cycle. During the first walk stance, the near ankle retreats locally `16 → 14 → 12 → 10 → 8` while offsets advance `0 → 2 → 4 → 6 → 8`, so its world X stays `16`. In the run, the first near stance is shorter: local `17 → 15 → 13` plus root `0 → 2 → 4`, still world X `17`. The opposite leg has its own contact interval. Do not freeze both local feet for the whole animation.

The example stores offsets inside `rig.skeleton.worldOffsets`, with explicit 1-based contact intervals in `rig.skeleton.contacts`. `rig.cycleTravel` and `rig.phaseLabels` are study/preview metadata; they are not studio editor controls or an automatic locomotion system. Existing `review_rig.py` checks the declared support and joint-local paint. Inspect the source and world lane across the seam as well; per-cycle offsets alone do not automatically verify a seam-spanning contact.

Rigid transforms can establish a guide, but limbs are rasterized around authored joints in every pose and must still be inspected for contour/volume changes. If a projected elbow/forearm collapses to zero length, correct the pose and paint instead of widening validation ranges simply to silence the finding.

## A wave that travels through cloth

The independent 32×32 cape has a fixed clasp and cloth layer. Twelve 90ms exposures form a 1080ms periodic loop. Two painted root cells stay covered by the unchanged clasp. Along the cloth, a changing wave phase offsets row sections; displacement grows toward the free end. Sections near the shoulder, middle and hem reach their extremes at different times. The fold boundary follows that phase and its highlights occupy selected planes rather than tracing the whole edge.

Use the formula only as an authored shape guide. The final rows are whole native cells, with a locked crimson/scarlet ramp, explicit sparse warm highlights and no exterior border. There is no blur, RGB blending, random jitter or cloth simulation. A different cape needs its own silhouette, attachment width, wave amplitude, flow direction and fold decisions. A flag stretches away from its pole; a hanging cape has gravity and drape. Do not apply the same strip to both without redesigning the form.

Inspect row sections near the root, midpoint and free end, then view the clean composite at native size and real timing. Check root continuity, cloth connectivity, flow direction, fold motion, stationary-clasp changes and last-to-first travel. Stable roots alone cannot establish a convincing wave.

## Review commands

```bash
python skills/glimmercell-pixel-art/scripts/review_animation.py output/motion-craft-01/walk/walk.glimmercell.json --output-dir output/motion-craft-01/walk/review --zoom 8 --grid
python skills/glimmercell-pixel-art/scripts/review_rig.py output/motion-craft-01/walk/walk.glimmercell.json --output-dir output/motion-craft-01/walk/rig-review
python skills/glimmercell-pixel-art/scripts/review_changes.py output/motion-craft-01/walk/walk.glimmercell.json --output-dir output/motion-craft-01/walk/changes --layers near_leg far_leg torso head --components
python skills/glimmercell-pixel-art/scripts/review_changes.py output/motion-craft-01/cape/cape.glimmercell.json --output-dir output/motion-craft-01/cape/changes --layers cloth clasp --components
```

Apply the same checks to the run and use `check_palette.py` against each case's `palette.json` for source/exports. A stationary clasp should have zero changed cells; the cloth should change along its length. Large added/removed regions on a leg can be legitimate stride motion. Interpret change maps alongside the silhouette, Part IDs, joints and timing. Do not optimize cluster counts or globally bridge gaps to manufacture a pass.

Technique observations came from SLYNYRD's [key-pose animation lesson](https://www.slynyrd.com/blog/2018/8/19/pixelblog-8-intro-to-animation) and [traveling wind/fabric lesson](https://www.slynyrd.com/blog/2021/7/16/pixelblog-33-wind-effects). Their diagrams were viewed for construction and timing; no reference pixels are included in the example files or generated studies.
