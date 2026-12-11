# Working on Glimmercell

- Read `skills/glimmercell-pixel-art/SKILL.md` before creating or modifying art. Follow its applicable craft references and preserve the user's brief.
- The studio lives in `src/` and `studio/`. `src/project.mjs` is the executable project schema. Preserve existing imports, exports and non-destructive source/light separation.
- Keep instructions portable across coding agents. Prefer existing local tools; do not add a hosted service or MCP infrastructure for an ordinary asset task.
- Keep editable art source, exact palette and timing. Inspect native size, every frame and playback. Technical checks and visual acceptance are separate.
- Keep `docs/showcase/` curated. New trials stay in ignored output until deliberately selected; do not restore rejected artwork.
- Run `npm test` and `python -m unittest discover -s test` for affected code. Exercise changed browser flows. For documentation edits, check links and examples instead of adding wording-matching tests.
