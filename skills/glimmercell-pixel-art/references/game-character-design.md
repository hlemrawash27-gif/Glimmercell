# Construct a character for a 2D game

Read before generating or drawing a playable character. Start from the user's intended game camera and style. Stylized anatomy is a design choice: the joints explain movement, while the silhouette and clusters explain the character. Do not let a generic human skeleton force realistic proportions or long narrow limbs onto a compact game sprite.

## Pixel budget before detail

For a side-scroller, state **flat 2D side-view game sprite, fixed orthographic side camera** in the prompt. Facing right means the face, feet and main action read toward screen right. Show enough of the far limbs to explain the stance, without turning the chest into a three-quarter portrait. Avoid perspective foreshortening, a volumetric 3D render, cinematic lighting, realistic surface texture, and an illustration merely covered in square marks. Flat 2D art can still use a few deliberate shading planes.

On a 64×64 action cell, sketch the largest attack and jump poses before committing to the resting footprint. For example, a body roughly 40–48 cells high can leave room for helmet, overhead weapon and foot motion; this is a planning example, not a mandatory proportion. Choose head size, torso width, limb thickness, hand size and weapon length together. Make limbs thick enough for connected shapes and intentional bends. A larger head, simplified face, broad hands and compact legs may read better than realistic seven-head anatomy; follow the intended style and reference. Never independently scale each part or shrink a sword after the design is locked just to squeeze in a failing pose—restage the whole pose or revise the action footprint coherently.

Allocate the detail budget: face/helmet and weapon get the focal accents, torso establishes costume, lower limbs establish the stance. Use a few broad material ramps before choosing rivets, trim or plates. At 64×64, 12–24 colors is a useful starting budget; use fewer when the design supports it. More colors or many parallel stripes do not substitute for shape. Armor plates need a readable surface and overlap, not a stack of evenly spaced horizontal lines across every joint. Cloth folds follow the pose and compress at bends. Do not fill every free cell with texture.

## Preserve the approved design when layering

Create a native **design master** and compare it to the reference before making a full animation set. Retain its silhouette, palette roles, landmark positions and cluster shapes as the baseline. Separate semantically owned parts and paint hidden surfaces. Reuse accepted native clusters where they remain appropriate; redraw bends and exposed surfaces deliberately. Do not preserve only the generated head and replace the rest with generic polygon limbs and rectangular armor. That can keep the colors while discarding the actual design.

Before in-betweens, show or inspect a side-by-side reference, native master and strongest action pose at 1× and integer zoom. List concrete differences and fix them: missing helmet crest, thinning limbs, lost curved armor silhouette, straightened costume, different head/body balance, or blade that no longer reads as the intended weapon. A concept that only looks attractive when large has failed its job as a native sprite design. Do not proceed to all five actions with an unaccepted master.

## Bones support drawn poses

Set segment lengths and intentional foreshortening ranges from the design **before** generating motion. Do not compute allowable ranges from all finished frames merely to make the checker pass. Use a small rounding allowance, then inspect violations. Draw contact, passing, airborne, anticipation, strike and recovery silhouettes. Build anatomy around those poses, keeping painted joints and equipment grips connected. A guide skeleton with correct lengths can still produce stiff, ugly, or poorly balanced art.

Idle: subtle chest/cloth motion, anchored feet, continuous neck and hips. Walk: clear weight transfer and opposite arm/leg rhythm. Run: distinct lean, compression, push-off and airborne shapes; faster walk frames alone are insufficient. Jump: bend knees and hips with consistent limb volume, keep feet grounded before takeoff and after landing, and distinguish the within-cell pose from game-world jump travel. Attack: change torso, shoulder, arm and support stance together, preserve grip and blade shape, and place a separately drawn trail along actual weapon travel. A rotating sword over a rigid standing body is not a complete attack animation.

## Acceptance is visual

Judge the actual game-sized sprite before its enlarged preview: recognizable subject, intended camera, readable silhouette and pose, coherent materials, clean clusters, and reference identity. Inspect all Parts frames and real-time playback at native size and a useful integer zoom. Check that secondary motion follows the action and that idle/walk/run loops carry position and motion smoothly through the seam. Treat jump/attack as one-shots unless requested otherwise.

Record both visual findings and deterministic checks. Never equate “zero warnings” with professional quality. If the user rejects the design, stop reusing it as the master; revisit the reference and first silhouette instead of polishing an animation set built on the rejected shape.
