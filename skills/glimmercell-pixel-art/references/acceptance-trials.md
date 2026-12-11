# Assess a skill/workflow change without confusing checks with artwork

Use this when upgrading Glimmercell or comparing two construction approaches. Ordinary tiny corrections do not need a new benchmark suite. Keep existing accepted sources and workflows intact; run checks relevant to the change, then broaden only for a new concern or regression.

## Separate three outcomes

Record these briefly in the existing `asset.brief.md`, with source/review paths:

1. **Technical result:** passed, failed, or unrun. Name the actual reports: native dimensions, palette/alpha/export checks, source/Parts review, rig/contact or effect timing where applicable. Tests establish only what they measure.
2. **Visual assessment:** pending, needs revision, or accepted. Compare the actual native-size result and timed playback to the requested identity, camera, silhouette, proportions, material/color focus and action. State concrete misses and corrections. An agent can make this assessment from evidence within its authorized work; no extra approval round is required merely because a checklist exists.
3. **User feedback:** preserve an explicit rejection or requested change. Art the user rejected stays needs revision until the visible issue is corrected. Do not override that feedback with green tests, more layers or a plausible skeleton.

An instructional source can pass its mechanism tests while remaining unsuitable as a game asset. Label it as an instructional study; do not copy it to the finished-art gallery or present it as evidence of professional art quality. Unknown playback, unsupported generator size, unreviewed cuts and unresolved visible defects remain drafts.

## Compare the same task

For a meaningful visual trial, keep the user brief, design/reference lock, native canvas, intended game background and output actions fixed between versions. Save the original baseline before changing the implementation. Change one relevant construction choice at a time and explain the visible effect. Do not compare a detailed large reference with a newly invented tiny character and attribute every difference to a tool.

Use a reference for the job it was chosen to do: design identity, material planes, anatomy or a particular motion. A general movement tutorial does not by itself lock the character's design. Originality still matters: study construction, do not trace/recolor or ship another artist's pixels. Follow [reference-study.md](reference-study.md) and the user's supplied reference first. A missing or weak visual design remains an art problem even when geometry and file checks pass.

## Small trial set for the next art evaluation

Run only the cases relevant to the upgrade; these sizes and subjects are comparison tasks, not mandatory art defaults:

| Trial | Visual questions | Existing technical aids |
| --- | --- | --- |
| 16×16 adventurer idle/walk | Does identity survive at 1×? Are stance/facing clear? Do the face and costume retain their intended shapes? | Native/Parts pages, approved palette, changed-pixel maps, declared joint/support review |
| 32×32 creature | Does it read as the intended creature, with the correct appendages and characteristic silhouette? | Same source/Parts/cluster checks; authored anatomy labels rather than color-based guesses |
| 32×32 cloth loop | Does phase travel through the form while the root stays attached? Do the folds move plausibly? | Per-layer changes, pinned source paint, loop seam and real timing |
| 64×64 one-shot impact | Do contact, bloom, breakup and cooling read at the intended speed, with a deliberate ending? | Declared effect tracks/events, source/Parts playback, palette and decoded export timing |

A test harness may verify source/export parity or inject known broken pixels to exercise diagnostics. It must not translate that into an automatic art score. Review color on the actual game background; a fixed contrast threshold cannot establish palette harmony or focal hierarchy. Report changed behavior, observed visual differences and remaining limitations separately.

## Preserve portability and existing tools

Use the existing Python/Pillow and Node paths. Do not introduce editors, MCP servers, hosted services or extra image-processing dependencies to run these checks. Existing project JSON and legacy lighting remain supported. Newly produced conversion/import drafts start with locked palette lighting and no inferred material ramps; this preserves source colors until an artist deliberately authors ramps.

The raw-RGBA iteration in the native validator/import helper avoids reliance on `get_flattened_data`, introduced in [Pillow 12.1](https://pillow.readthedocs.io/en/stable/releasenotes/12.1.0.html), while the project declares Pillow 10 or newer. This is a narrow compatibility repair, not proof that every environment has been exhaustively tested.
