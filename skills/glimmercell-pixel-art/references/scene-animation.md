# Animate a scene on a shared timeline

Use this when several independent artworks act in one scene. First complete the asset inventory, companion-quality review and editable parts using [scene-assembly.md](scene-assembly.md). If planned trees, terrain or props still read as placeholders, finish those artworks before adding motion to the composite; animation does not repair missing design. Then give the action a beat map with frame ranges and durations: setup, approach, anticipation, contact, response, and ending. Choose the beats that belong to the brief; a quiet loop does not need an impact phase. Estimate travel in native cells per second and watch it at the intended playback size. If an object crosses a large part of the scene before its shape or motion can be read, lengthen the approach or change the staging rather than relying on a slower GIF player.

## Motion ownership

Give every independently moving part its own cels and pivot. A projectile's rigid body may translate or tumble while its flame bends, changes length, and leaves trailing embers. Keep the flame root attached to the body as the tip lags and flickers; a rigidly translated whole projectile is not flame animation. In a space scene, star glints can pulse over a stable backdrop. For a rotating planet, move surface texture beneath a stable globe silhouette and light direction; clouds may drift at another rate, while the shadow and atmospheric rim stay attached to the visible limb. Fill the entire rotating surface beneath clouds and fixed shading, then compare every frame's opaque planet mask to the original silhouette so no gap opens at the edge. Inspect each part alone and the assembled result.

## Evolving events

Plan effects as changing **states**, not one still enlarged and then reduced. A strike can proceed through localized contact, a growing fracture or shock, a bloom, and fragments or residue. The exact order depends on the event and user brief. If a subject breaks, carry recognizable pieces of its original art into the following frames with coherent travel and occlusion; do not restore the intact source in an irreversible one-shot. An expanding blast can dissipate by thinning, changing color, and scattering material while its leading edge continues outward. Avoid a simple reverse-size animation unless the brief specifically asks for contraction or a magical reset.

For breaks, derive pieces from the original surface so they retain its colors and details. Use irregular boundaries and compare the pieces at 1×; a few uniform radial sectors often read as a sliced icon rather than broken material. Put luminous core, smoke, shock, and debris on separate layers when they change timing or draw order. Match reflections and light keys to the luminous source's actual frame and position.

## Review gates

- Inspect a storyboard of every key beat at native size, then play the complete animation at its real frame durations. Verify that the approach is legible, contact happens where parts meet, secondary motion does not freeze, and large events change state coherently.
- Check each isolated asset's frames and Parts view for stray pixels, gaps, accidental clipping, and sudden jumps. Review the composite again for occlusion, palette mismatch, and changing light direction.
- Decide whether the scene is a loop or a one-shot. For a loop, compare last-to-first continuity for every moving layer, not only the composite. For a one-shot, verify the ending holds or settles intentionally and export without an automatic restart if that is the intended playback.
- Treat automated motion warnings as clues. A warning-free report does not prove that the speed, scale progression, or physical motion looks good.
