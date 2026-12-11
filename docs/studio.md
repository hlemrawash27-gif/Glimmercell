# Glimmercell Studio

Run `npm start` from the checkout and open http://127.0.0.1:4173. The editor works on an exact native grid; enlarged views use nearest-neighbor scaling.

## Draw and organize

Start with **New**, choose dimensions and an explicit starting palette, or enter custom hex colors. Projects support up to 128×128 cells, 64 colors, 32 layers and 120 frames.

Use pencil, eraser, fill, pick, line and rectangle tools. Name layers for the parts they actually own. **Parts view** replaces material colors with inspection colors so you can check boundaries; select a layer from its legend or the layer list. **Isolate** inspects just that layer. Its Part ID color affects diagnostics, not the artwork's palette.

Use **Grid**, zoom, **Fit**, **Hide toolbox** and **Full screen** to adjust the workspace. Source and With light show the same frame at the same scale.

## Light without repainting

New projects use **Approved palette ramps**. Under **Material ramps**, enter palette indices from shadow to highlight, one material per line. Lighting selects existing colors along those ramps. Unlisted colors remain unchanged. Hover palette swatches for indices.

- **Radial:** local lamps, flames and emissive objects.
- **Cone:** a spotlight or angled pool of light.
- **Linear:** directional atmosphere or side lighting.
- **Form + rim:** contour-aware illumination and edge accents.

Drag the marker in With light and adjust direction, radius, strength and falloff. The preview preserves Source. Older projects without palette-lighting metadata retain their legacy light behavior; choose locked mapping and deliberate ramps when an exact palette export is needed.

Enable **Animate light with keyframes**, choose a frame, adjust the light and use **Set key**. The studio interpolates light settings between keys. Tie those keys to the source's actual emitter position and timing.

## Animate and export

Create blank or duplicate frames, set frame durations and use **Play**. Both canvases advance together. Editor playback repeats the timeline for inspection; source metadata can still declare a one-shot for game integration. Review last-to-first for actual loops and a deliberate recovery/empty ending for one-shots.

**Save project** writes editable `.glimmercell.json`. **Frame PNG**, **Layer PNG**, and **Sheet + timing** export game assets. **Bake light into PNG** selects the lit result for export; inspect the saved file and check its palette. Save the palette lock separately when using exact color checks.

Animated GIFs and contact-page reviews are produced by the Python workflow rather than a studio GIF-export button. See [Getting started](getting-started.md) and the [quality review reference](../skills/glimmercell-pixel-art/references/quality-review.md).

Local browser storage keeps a draft automatically when it fits the browser quota. Large layered projects can exceed that quota and show a save reminder; editing and file export still work. Save project files for backups, sharing, or moving to another browser.

[Back to Glimmercell](../README.md)
