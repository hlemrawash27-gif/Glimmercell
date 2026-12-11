# Native 16×16 construction studies

Use this for new 16×16 items, people and small creatures when the user has not supplied a better matching reference. This is an offline, attributed CC0 study library, not model retraining, an artwork preset or evidence that micro characters are solved. The [catalog](micro-library/catalog.json) contains 16 studies / 40 native frames from three packs. Third-party images remain CC0 under [their license](micro-library/CC0-1.0.txt); Glimmercell's own skill text/helpers remain MIT.

## Inspect a matching study before drawing

From the studio root (or use the installed skill's script path):

```bash
python skills/glimmercell-pixel-art/scripts/study_reference.py --list
python skills/glimmercell-pixel-art/scripts/study_reference.py --study db32-potion --output-dir output/potion-reference
python skills/glimmercell-pixel-art/scripts/study_reference.py --study fleurman-b-front --output-dir output/person-reference
python skills/glimmercell-pixel-art/scripts/study_reference.py --study 0x72-goblin-run --output-dir output/creature-reference
```

The read-only helper verifies source hashes/dimensions and writes `construction.png`, a self-contained `preview.html` and `study-report.json`: exact native occupancy/bounds, per-row opaque runs, actual palette counts, same-color 4/8-connected cluster summaries and silhouette connectivity. It reuses the existing cluster analysis, needs only Pillow and never downloads, traces or repairs art. Reviews must stay outside the reference library. A source PNG sequence has no timing metadata; the 140ms study exposure is explicitly an instructional choice, not the original artist's animation timing.

## What to transfer

| Study IDs | Concrete construction lesson | Apply to an original design |
| --- | --- | --- |
| `db32-potion` | The selected bottle occupies 112 cells and uses eight colors. Its narrow stopper/neck opens into a broad bowl. A small side highlight describes glass. | Budget the neck and bowl before decoration; choose a different bottle profile and liquid cluster. Keep the glint compact rather than flooding the whole body with pale colors. |
| `db32-sword`, `db32-axe`, `db32-key` | A long axis, widened guard/head and deliberate openings establish identity before surface marks. | Draw the axis and important negative space first. Check that grip/shaft are continuous. Give a new weapon its own blade/guard proportions. |
| `db32-book`, `db32-shield`, `db32-gem`, `db32-apple` | A few unequal connected planes distinguish cover/pages, wood/metal, facets and fruit. | Give each material its own broad midtone plane and selected highlight. Do not solve every object with concentric bright bands. |
| `fleurman-a-front/side`, `fleurman-b-front/side` | Large hair/head masses, simple clothing and small opposing foot shapes keep tiny people readable. The B-front neutral pose occupies 160 cells; its source uses 13 colors, increasing to 14 in the step poses. | Transfer the hierarchy and limb spacing, not a universal proportion or palette budget. Our normal 16×16 budget is lower (6–10 colors): simplify secondary hair/clothing shades while preserving the chosen identity. Design a different head shape/costume first. |
| `0x72-goblin-idle/run`, `0x72-imp-idle/run` | The goblin's first run pose occupies 84 cells with four colors. A dominant hood/face or horns provide identity, while feet and exposed lower-body gaps carry locomotion. | Preserve one strong creature motif and coherent foot roles. Choose a different silhouette; do not add human-scale anatomical detail or move all parts rigidly together. |

Many sources use an exterior outline. Study their internal masses, gaps, contrast and motion; **do not inherit their outline automatically**. Original Glimmercell work remains lineless unless the user asks otherwise. Rebuild the edge with material/value separation rather than stripping a border and leaving a smaller broken interior.

## Turn observation into pixels

1. Choose one design/scale study and, if relevant, one motion study matching the camera. Record their IDs and the useful mechanism in `asset.brief.md`. A front-facing RPG walker does not establish side-view sword-attack anatomy.
2. Read native bounds and row runs. Mark head/torso/feet/gear regions manually from the image; the tool does not infer anatomy. Record the important gap and 2–3 recognition cues. Use measured source occupancy to understand a budget, not as a target score.
3. Close the source image and sketch two or three **new** silhouettes on the requested grid. Compare major masses and gaps at 1× before color. Preserve the user's dimensions, no-outline preference and lower palette budget.
4. Paint broad material clusters, then focal cells. A deliberate eye/glint may be one cell; a scatter of unmotivated singleton colors is not detail. Retain semantic layers and hidden joint underpaint.
5. Compare reference mechanism → original master → strongest pose. Name and fix the largest mismatch before in-betweens. Passing cluster, rig or palette checks does not approve the design.

## Provenance and scope

- [16x16 RPG Items (DB32)](https://opengameart.org/content/16x16-rpg-items-db32), ARoachIFoundOnMyPillow, CC0. Eight selected original 16×16 PNGs; no resizing or recoloring.
- [Tiny Characters Set](https://opengameart.org/content/tiny-characters-set), Fleurman, based on [GrafxKid's RPG Character Sprites](https://opengameart.org/content/rpg-character-sprites), CC0. Two people, front/side poses. Original strips are 64×51 with a **17-pixel row pitch**. Selected 16×16 cells are cropped losslessly; only exact border-connected background is cleared, recorded per crop. The reused neutral frame/order is an explicit study choice.
- [16x16 DungeonTileset II](https://0x72.itch.io/dungeontileset-ii), 0x72 / Robert; creator credits GrafxKid's palette work, CC0. Selected goblin/imp frames are actually 16×16. Human knight/elf files are **16×28** and chort files **16×23**; a 16-pixel tile grid does not establish sprite dimensions. Those taller sprites are not bundled as micro references.

Catalog records retain source URLs, license evidence, archive hashes, member filenames, crop rectangles, modifications and each bundled PNG hash. The library is labeled third-party reference art; never put these frames or recolors into the original Glimmercell showcase. Original archives, site HTML, caches and unselected downloads stay in local research.
