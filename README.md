<p align="center"><img src="assets/logo.png" width="112" alt="Glimmercell's orange husky mascot"></p>
<h1 align="center">Glimmercell</h1>
<p align="center"><strong>Give every pixel a purpose.</strong><br>A pixel-art skill for coding agents, paired with a local studio for layers, animation and light.</p>
<p align="center">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-b96940?style=flat-square"></a>
  <a href="skills/glimmercell-pixel-art/SKILL.md"><img alt="Portable agent skill" src="https://img.shields.io/badge/agent_skill-portable-46706c?style=flat-square"></a>
  <img alt="Local studio, no npm dependencies" src="https://img.shields.io/badge/studio-local_%C2%B7_zero_npm_dependencies-604f69?style=flat-square">
</p>
<p align="center"><a href="#install">Install</a> · <a href="#selected-artwork">Artwork</a> · <a href="#the-studio">Studio</a> · <a href="#the-workflow">Workflow</a> · <a href="docs/getting-started.md">Getting started</a></p>

---

Glimmercell gives Codex, Claude and other coding agents a practical pixel-art workflow: understand the brief, study references, lock the palette, build meaningful parts, animate, inspect and export. The companion studio keeps the actual pixels editable, with **Source** and **With light** canvases side by side.

The studio runs on your computer. No account or MCP server is required. Image generation is an optional route through a tool you already have; it is not bundled or required for native construction.

## Selected artwork

Four selected results, from quiet environments to a timed combat effect. Click an image to view the GIF at its full display size.

<table width="100%">
  <tr>
    <td width="50%" align="center"><a href="docs/showcase/copperlight-cottage.gif"><img src="docs/showcase/copperlight-cottage.gif" width="100%" alt="Copper-roof cottage with animated lantern illumination, chimney smoke and fireflies"></a><br><strong>Copperlight Cottage</strong><br><sub>Layered environment · palette-bound animated light</sub></td>
    <td width="50%" align="center"><a href="docs/showcase/sakura-silk.gif"><img src="docs/showcase/sakura-silk.gif" width="100%" alt="Pink sword-energy crescent breaking into drifting sakura petals"></a><br><strong>Sakura Silk</strong><br><sub>Six locked colors · four editable effect layers</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="docs/showcase/skyward-liner.gif"><img src="docs/showcase/skyward-liner.gif" width="100%" alt="Airliner flying through layered blue sky and clouds"></a><br><strong>Skyward Liner</strong><br><sub>Independent aircraft, sky and cloud artwork</sub></td>
    <td align="center"><a href="docs/showcase/beach-waves.gif"><img src="docs/showcase/beach-waves.gif" width="100%" alt="Sunset beach with turquoise water and animated shoreline waves"></a><br><strong>Sunset Beach</strong><br><sub>Moving water over persistent shore scenery</sub></td>
  </tr>
</table>

By **hlemrawash**. These are selected examples, not artwork presets. The [showcase manifest](docs/showcase/manifest.json) records the selection. Open the [editable Sakura Silk example](examples/sakura-silk/README.md) to inspect a complete effect, or the [cottage source archive](examples/copperlight-cottage/README.md) for the lighting scene.

## Install

Install the skill using the open [skills CLI](https://skills.sh/docs/cli), which requires Node.js 22.20+:

```bash
npx skills add hlemrawash27-gif/Glimmercell
```

The installer adds the skill to your agent; the studio is a separate local checkout. You can also copy the complete [glimmercell-pixel-art](skills/glimmercell-pixel-art) folder into your agent's configured skills directory. Keep its references, scripts and examples together.

To run the studio:

```bash
git clone https://github.com/hlemrawash27-gif/Glimmercell.git
cd Glimmercell
npm start
```

Open **http://127.0.0.1:4173**. The studio requires Node.js 20+ and has no npm dependencies, so `npm install` is unnecessary. On Windows, you can also run **Open Glimmercell Studio.cmd**.

The optional Python image/review helpers require Python 3.10+ and Pillow:

```bash
python -m pip install -r requirements.txt
```

See [Getting started](docs/getting-started.md) for installation details, a first task and the difference between the skill and studio.

## The studio

![Glimmercell Studio showing the same layered cottage in Source and With light canvases](docs/studio.png)

| Work with the art | Inspect what changes |
| --- | --- |
| Pencil, eraser, fill, picker, line and rectangle | Named layers, isolation and color-coded Parts view |
| Explicit palettes and editable material ramps | Lighting restricted to approved palette colors |
| Frame timeline, playback and per-frame durations | Radial, cone, linear and form/rim light with frame keys |
| Editable project JSON, frame/layer PNGs, sheet + timing | Matched Source / With light canvases, zoom and full screen |

Source pixels stay separate from the lighting preview. Current project limits are **128×128**, **64 palette colors**, **32 layers**, and **120 frames**. Larger scenes can remain scripted compositions; the editor does not pretend to import unsupported sizes. Read the [studio guide](docs/studio.md).

## The workflow

1. **Understand and enhance.** Turn the request into a concrete design and motion brief without losing the user's intent.
2. **Study and plan.** Inspect references for construction and motion. Measure the silhouette, palette, proportions and attachment points.
3. **Build the actual assets.** Develop important scene objects independently. Give supporting trees, terrain and props the same care as the focal subject; keep meaningful parts editable.
4. **Animate with ownership.** Use key poses, pivots, persistent hidden surfaces, deliberate timing and secondary motion.
5. **Review the pixels.** Inspect native size, Parts view, every frame, playback and the loop seam or one-shot ending. Check dimensions, alpha and exact palette membership with local scripts.
6. **Export the source too.** Keep editable cels, palettes, timing and a reproducible construction recipe with the final art.

The [skill](skills/glimmercell-pixel-art/SKILL.md) routes to focused guides for micro sprites, characters, materials, effects, rigging, scene assembly and lighting. A supplied reference preserves the design identity. Eligible generated concepts and sheets are measured and cleaned locally; prompts cannot guarantee exact native dimensions or coherent animation.

**Small sprites remain a challenge.** In particular, 16×16 characters need careful manual cluster and pose work. Automated checks locate problems; they do not certify attractive artwork. The [CC0 micro-reference library](skills/glimmercell-pixel-art/references/micro-reference-library.md) supplies attributed construction studies, separate from the original showcase.

## Learn and contribute

- [Getting started](docs/getting-started.md) — install, first task and sample projects.
- [Studio guide](docs/studio.md) — editing, lighting, saving and export.
- [Pixel-art skill](skills/glimmercell-pixel-art/SKILL.md) — routes, craft guides and local tools.
- [Quality review](skills/glimmercell-pixel-art/references/quality-review.md) — what the checks establish and what still needs eyes.
- [Contributing](CONTRIBUTING.md) — development and artwork review expectations.

Run the existing checks from the repo root:

```bash
npm test
python -m unittest discover -s test
```

The runtime is plain JavaScript and browser APIs. Python helpers use Pillow. There is no build step, extra MCP infrastructure or bundled hosted generation service.

## License

Original code, skill, documentation and original showcase artwork are **MIT**, copyright **2026 hlemrawash**. See [LICENSE](LICENSE). Credit is appreciated; retain the MIT notice when redistributing copies or substantial portions.

The November font keeps its own terms, and bundled educational reference PNGs remain **CC0-1.0**. See [NOTICE.md](NOTICE.md) for those separate rights and credits.
