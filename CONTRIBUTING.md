# Contributing to Glimmercell

Keep changes focused on a concrete workflow or visible art problem. The studio is plain browser JavaScript with a small Node server; preserve existing project imports and exports.

## Development

Use Node.js 20+ and Python 3.10+. Install Pillow with `python -m pip install -r requirements.txt`, then run:

```bash
npm test
python -m unittest discover -s test
```

For studio changes, also exercise the affected editor flow. Check project loading, Source/With light consistency and export when relevant. Use temporary output or the ignored `output/` directory for generated checks.

## Skill changes

Start with [SKILL.md](skills/glimmercell-pixel-art/SKILL.md). Keep shared decisions there and detailed techniques in the relevant references. Preserve native construction, reference-based design, optional generation, editable parts, animation inspection and exact palette checks. A prompt or passing script does not prove art quality.

Explain what demonstrated failure a rule fixes. Avoid extra infrastructure, dependencies or mandatory generation calls when the existing local tools solve the problem.

## Artwork and examples

Keep original art, references and generated design sources clearly distinguished. Preserve rights and provenance; do not copy another artist's pixels into original examples. Important scene assets need independent design and review, not just extra layer names.

Inspect native size and integer zoom, all frames, playback and the ending. Retain editable source, palette and timing. Report technical checks separately from visual assessment. Propose showcase additions deliberately; do not restore removed examples or populate the gallery with every trial.

Original contributions use the project's [MIT License](LICENSE). Keep third-party notices and educational reference licenses intact. See [NOTICE.md](NOTICE.md).
