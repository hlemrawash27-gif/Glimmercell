# Hits, whooshes, fire, and explosions

First interpret and enhance the request under [brief-design.md](brief-design.md), for code-first effects as well as generation. Record whether a requested count means separate effect variants, frames, or strikes in one combo. Translate mood words into concrete leading shapes, trails, contact points, breakup and timing while retaining the pixel/palette contract.

Use the same reference route as characters: supplied reference first, otherwise one static generated design concept when appropriate. Separate the effect's visual design from its motion study. Record native canvas, origin, direction, hit frame, duration, palette roles, and one-shot/loop intent. A bright still is not an animation plan.

## Draw changing shapes

| Effect | Construction | Failure to reject |
| --- | --- | --- |
| Sword whoosh | Derive an arc from the weapon tip's previous and current positions. Draw a broad leading crescent tapering into a trailing ribbon; let the oldest trail break into a few intentional clusters. Keep it on a separate layer behind/in front of the blade as the pose requires. | A complete static ring sliding with the hand; trail preceding the swing; trail obscuring the entire character. |
| Hit spark | Place the core exactly at contact. Draw a brief directional burst, then outward streaks that thin and separate. Distinguish a cutting slash, blunt impact, and magical hit by silhouette and spacing. | Spark before contact, detached impact origin, symmetrical star held throughout the hit. |
| Fire / projectile | Separate body, luminous core, flame envelope, and sparse embers. Move flame shapes from root toward the tip with overlapping birth/growth/breakup; keep the root attached to its emitter until release. | Translating one frozen flame, shifting the body when only the flame should change, random noise replacing shape flow. |
| Explosion | Ignition/flash -> rapid irregular bloom -> slower expanding lobes -> smoke/debris -> dissipation. Keep core, flame, smoke and debris independently timed. Cool and fragment clusters while the front moves outward and smoke rises/spreads. | Growing then shrinking the same disk, smoke restored to fire, cut-off final frame, uniform scaling of a still. |
| Large mushroom-like blast | Separate ground dust spreading sideways, rising connected column, and cap rolling outward. Change widths and lobe shapes over time; let the base disperse while the column/cap evolve. | A rectangular trunk and round crown that read as a tree; disconnected column; fading everything at the same rate. |

Draw the initial, peak, breakup, and final readable shapes first. Timing is not uniform: brief flash/strike, readable bloom, longer smoke decay. Set milliseconds from the desired game feel, not a universal frame recipe. Use a fixed canvas large enough for the peak and debris; keep the contact origin stable instead of auto-cropping each frame.

Code is useful for trajectories, arc guides, timing, layer composition, and repeatable checks. Design connected pixel clusters and key silhouettes deliberately; do not substitute randomly jittered circles or scaled masks for authored motion. Lighting follows the luminous layers and weakens as they cool. Smoke does not keep the flash's maximum brightness.

## Phase tracks and event checks

For a multi-stage effect, decide the onset, peak, breakup and ending before making frames. Give flash/core, flame, shock and smoke independent lifetimes. Bind contact-dependent tracks to the contact event, rather than starting every layer together. Sketch separate key shapes for those phases and mask heat/shading planes to their intended material silhouette. A curve, circle or polygon is only a construction guide; inspect its rasterized clusters and negative spaces.

The optional `rig.effectTimeline` below describes a small six-frame one-shot. Frames are **1-based**; `activeFrames` means the named cel contains painted pixels, not that the whole layer must be visible through occlusion. Keep it synchronized after frame edits. The studio preserves this metadata but has no event/phase editor or automatic effect simulator.

```json
{
  "endState": "empty",
  "tracks": [
    {"layer": "flash", "activeFrames": [2], "startEvent": "contact"},
    {"layer": "smoke", "activeFrames": [3, 4, 5]}
  ],
  "events": [
    {"name": "contact", "frame": 2, "origin": [16, 24], "layers": ["flash"], "radius": 0}
  ]
}
```

Use actual layer IDs and native in-canvas coordinates. Events need unique names. `startEvent` optionally binds the track's first planned and actual painted frame to that event; it catches an early flash even if the frame list was also written incorrectly. An event with an `origin` tests paint within its declared native-cell Chebyshev `radius` (0–3) on the listed tracked layers. Bind a flash/core/grip that should occupy that point; do not demand center paint on a hollow shock ring. Events without an origin are timing labels only. These are explicit intentions, not inferred physics.

`endState` is `empty`, `residue` or `loop`. Empty and residue use `rig.loop: false`; a continuous loop uses `true`. Empty checks all **visible** layers in the final frame, so review an isolated effect project rather than a flattened scene containing an actor/background. Residue additionally requires `residueLayers`, a nonempty list of allowed surviving layer IDs: each must remain visible/painted and no other visible layer may remain. A loop is not forced to end empty; inspect its seam under the existing animation workflow.

```bash
python skills/glimmercell-pixel-art/scripts/review_effects.py effect.glimmercell.json --output-dir effect-review
```

An existing project can stay unchanged by supplying the same plan as `--plan plan.json`. The helper writes `effect-report.json` and `effect-timing.png`, comparing planned activity with actual cel paint against real exposure durations. It reports missing/extra activity, onset conflicts, hidden tracks, missing declared contact paint, playback-mode mismatches and incorrect endings. Exit 0 means these declared checks passed, 1 means findings, and 2 means invalid input. Outputs are protected unless `--force` is used. It never repairs art or proves a convincing explosion; palette, clipping, actual playback and visual design remain separate checks. Use `review_changes.py` to locate the affected pixels.

## Original lifetime study

[build_study.py](../examples/effect-craft/build_study.py) and adjacent [viewer.html](../examples/effect-craft/viewer.html) provide an original 64×64 **instructional fixture**, not a finished VFX pack or an aesthetic benchmark. From the repo root (or use the equivalent installed-skill path):

```bash
python skills/glimmercell-pixel-art/examples/effect-craft/build_study.py --output-dir output/effect-craft-01
python skills/glimmercell-pixel-art/scripts/review_effects.py output/effect-craft-01/impact.glimmercell.json --output-dir output/effect-craft-01/effect-review
python skills/glimmercell-pixel-art/scripts/review_animation.py output/effect-craft-01/impact.glimmercell.json --output-dir output/effect-craft-01/review --zoom 4 --grid
```

The eighteen exposures total 1720ms. A 60ms pre-contact hold precedes a brief flash; independently drawn flame shapes break apart while three cooling smoke puffs move outward/upward and disperse more slowly. Debris has deterministic trajectories. Every shade belongs to the saved eight-color lock. Internal heat planes are clipped to their flame silhouette. Optional palette-bound light keys start at zero, brighten at contact and weaken as emission dies. The last frame is deliberately empty; the source project is a one-shot. Do not reverse it to manufacture a loop.

Inspect `preview.html` at native/4× size, scrub stages and use quarter speed on light/dark backgrounds. It stops at the empty ending; Replay is a presentation control. Saved outputs include source/layer PNGs, sheet, timing/phase plan and editable project. Blank opening/ending warnings from the general reviewer are expected here and must be interpreted against this plan. This fixture illustrates timing contracts; the next reference-led art trial must independently judge the effect's actual design and motion quality.

The underlying timing lesson is Saint11's [explosion phase diagram](https://github.com/saint11/Saint11Tutorials/blob/master/Explosion.gif), inspected for separate flash/blast/fire/smoke timing. No reference pixels are included or traced.

## Visual acceptance

Review the isolated effect on both dark and light backgrounds at 1× and then with the actor/scene at actual timing. Verify contact, direction, the full growth/breakup sequence, trails, clipping, and residual pixels. Compare key shapes to the reference and intended action. A one-shot ends in deliberate residue or an empty frame after dissipation (`rig.loop: false`); do not reverse destruction to manufacture a loop. A requested continuous fire loop uses staggered shape lifetimes and a checked seam. Report if playback could not be watched; a sheet alone verifies shapes, not perceived timing.
