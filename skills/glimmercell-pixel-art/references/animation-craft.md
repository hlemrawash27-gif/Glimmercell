# Constructing pixel animation

For generated character sheets, use [generated-sprite-sheets.md](generated-sprite-sheets.md) to obtain and import the poses. Apply the timing, anatomy, loop and action criteria below to those actual cels; do not automatically replace accepted artwork with newly drawn procedural parts. Native key-pose construction remains the alternative for code-only requests, failed poses and part-level corrections.

Use this with [motion-rig.md](motion-rig.md) when a sprite moves. First decide whether the animation loops or ends. Keep canvas, palette roles, character proportions, and ground anchor stable unless the action deliberately changes them.

## Pose before in-betweens

For a subtle idle or recoil on a tiny sprite, first ask whether the silhouette needs to move. Suggest motion with a small change to an interior cluster, feature, or portion of an edge, using only approved colors and whole native cells. This is subpixel animation by perception, not fractional raster coordinates or automatic RGB interpolation. See [worked-micro-craft.md](worked-micro-craft.md) for an original stable-silhouette exercise. Check that the changing clusters are actually visible after composition rather than hidden under a scarf or arm; keep them attached to the form and watch for flicker. A palette shift alone does not establish breathing or physical motion.

For game integration, distinguish local pose deformation from world travel. A generated jump sheet often already moves the body upward within the cell. Applying game jump physics on top can double that travel and cause snaps when frames change. Measure a stable anatomical root (pelvis/belt for a character) in each pose, map those landmarks to a common actor origin, and let physics provide the world-space jump. Keep intentional knee tucks, torso bends and grounded preparation/landing shapes. Mirror each frame around that anatomical origin, not the middle of a cell containing an off-center weapon. Exclude trails and gear reach from the root measurement. Do not use per-frame bounding-box centering, which confuses action reach with body movement. Test native playback with mid-air facing changes and capture a fixed-world view plus actor-coordinate trace; correct roots before changing physics to hide the symptom.

Draw the resting pose, the most extreme readable pose, and the contact or passing pose as separate silhouettes. Set their duration and spacing before filling intermediate frames. A 1-cell move at 8×8 or 16×16 is substantial: use longer holds or a larger action cell rather than adding frames whose limbs jump arbitrarily. Distinguish a held pose from an accidental duplicate.

For walk/run and traveling cloth, read [motion-studies.md](motion-studies.md). Its original sources demonstrate local versus world-space foot contacts, a distinct flight/drive pattern for running, and phase moving down a pinned cape. The example coordinates and exposure times are educational choices, not a universal gait template. Classify the subject's gait and gameplay intent before adapting them.

| Action | Key poses and contact | Motion to check |
| --- | --- | --- |
| Idle | Rest, inhale/settle, return | Planted feet remain fixed. Chest/head shift subtly; cloth, hair or tail lags and then settles. |
| Walk | Contact, passing, opposite contact, passing | Legs exchange support/swing roles, not anatomical identity or camera-depth labels; arms counter-swing. In a traveling walk the support foot stays planted in world space. In an in-place game cycle it travels backward relative to the root. Body rises and falls with weight transfer. |
| Run | Compressed contact, airborne extension, opposite contact | Stronger spacing and shorter ground contact than a walk. Torso leans in travel direction; trailing parts follow with delay. |
| Attack | Anticipation, fast strike/contact, follow-through, recovery | Weapon remains attached to hand. Contact direction and impact effect agree. Recovery does not simply reverse a one-shot impact. |
| Jump | Crouch, push-off, rise, apex, fall, landing | Ground contact changes only at takeoff/landing. Compress on preparation and landing; extend during push-off. Avoid large vertical jumps between adjacent frames. |

For each part, record its pivot, parent, travel path, and front/back relationship. A flexible cape, tail, flag, or plume needs several clean shapes rooted at the attachment, with greater displacement toward the tip. Redraw hidden torso or hip pixels before moving a layer; transforming a crop of the finished composite can leave holes. Compose the parts and inspect their ownership in Parts view.

Use timing to make the action legible: longer anticipation/settle, brief high-speed strike or push-off, and a deliberate contact hold when needed. Watch the animation at the intended game scale and duration; a contact sheet alone cannot reveal bad speed. Compare adjacent frames for changed-cell concentration, silhouette shape, attachment, hand/foot count, and secondary-motion phase.

When a transition looks broken, use `scripts/review_changes.py` under [quality-review.md](quality-review.md) to isolate the affected layer. Read added/removed cells separately from recoloring, then inspect the same transition in Source and Parts. Hidden underpaint can change in that report without affecting the visible composite. The tool locates differences; attachment, material continuity and motion still require interpretation.

For a loop, compare the last-to-first transition in both the composite and independently moving layers. The terminal pose need not duplicate frame 1; position, direction, timing, and secondary motion must lead into it. For a one-shot, inspect the final hold or dissipation and mark `rig.loop: false` so the reviewer does not treat a return to the starting pose as required. Run the reviewer and inspect its coordinate-level findings, native sheets, Parts sheets, and playback. Automated warnings identify places to inspect; they do not decide whether the motion feels convincing.
