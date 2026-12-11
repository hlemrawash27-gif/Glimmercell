# Getting started

Glimmercell has two connected pieces: a portable skill that guides your coding agent, and a browser studio for editing and inspection. Installing the skill alone does not install or start the studio.

## Add the skill

```bash
npx skills add hlemrawash27-gif/Glimmercell
```

The [skills CLI](https://skills.sh/docs/cli) requires Node.js 22.20+ and handles agent selection. The CLI has optional telemetry; its documented opt-out is the environment variable `DISABLE_TELEMETRY=1`.

For manual installation, copy the entire `skills/glimmercell-pixel-art` directory into your agent's skills directory. Preserve the references, scripts, examples and license. For an agent without skill discovery, point it directly to [SKILL.md](../skills/glimmercell-pixel-art/SKILL.md) and ask it to read it before working.

## Start the studio

```bash
git clone https://github.com/hlemrawash27-gif/Glimmercell.git
cd Glimmercell
npm start
```

Open http://127.0.0.1:4173. The studio uses Node.js 20+ and built-in Node modules; no npm package installation or build is needed. Keep the terminal running while using it. Windows users can launch `Open Glimmercell Studio.cmd` and stop the server by closing its server window.

Choose an unused port if 4173 is already occupied. In PowerShell:

```powershell
$env:GLIMMERCELL_PORT = '4180'
npm start
```

Then open http://127.0.0.1:4180. The server binds to your computer's loopback address.

## Open an editable example

- [Sakura Silk](../examples/sakura-silk/README.md): a 64×64, four-layer, six-color effect with a one-shot empty ending. The README showcase GIF repeats for presentation; the source declares the effect as a one-shot.
- [Copperlight Cottage](../examples/copperlight-cottage/README.md): unzip the source archive, then open its project JSON to inspect 48 frames and keyed palette lighting.

Use **Open** in the studio to import a `.glimmercell.json` file. Browser storage is a convenience draft, not a portable backup. Use **Save project** to retain your work.

## Give the agent a concrete task

> Use Glimmercell to create one original 64×64 sword-energy slash. Use a transparent background, a locked cyan palette, separate trail/body/core/spark layers, a fixed combat origin and a one-shot empty ending. Save editable source and timing. Inspect every frame at native size and play it before delivery.

For a scene, name the elements you care about and describe the motion. The skill should expand that into an asset inventory, develop each useful artwork independently, and compare their style before assembly. An accepted plane reference covers the plane; it does not supply clouds or scenery.

## Python helpers

Python 3.10+ and Pillow are required only for the image/review scripts:

```bash
python -m pip install -r requirements.txt
python skills/glimmercell-pixel-art/scripts/review_animation.py examples/sakura-silk/sakura.glimmercell.json --output-dir output/sakura-review --zoom 6
python skills/glimmercell-pixel-art/scripts/check_palette.py --palette examples/sakura-silk/palette.json examples/sakura-silk/sakura.glimmercell.json examples/sakura-silk/sakura.gif
```

Use a fresh review output directory, or explicitly use the reviewer's `--force` option for a rerun. The scripts are local; image generation, when selected, requires a separate authorized tool. Glimmercell does not bundle a model, account or paid art service.

[Studio guide](studio.md) · [Workflow and craft references](../skills/glimmercell-pixel-art/SKILL.md) · [Back to Glimmercell](../README.md)
