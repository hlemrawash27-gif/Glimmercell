import test from 'node:test';
import assert from 'node:assert/strict';
import { createProject, validateProject, parsePaletteRamps, addFrame, flattenFrame, STARTER_RAMPS } from '../src/project.mjs';
import { rgbaPixels, shadeColor } from '../src/lighting.mjs';

test('new projects use a small locked ramp and copy caller-owned palettes and ramps', () => {
  const project = createProject();
  assert.deepEqual(project.palette, STARTER_RAMPS.frost.colors);
  assert.deepEqual(project.paletteLighting, { mode: 'locked', ramps: [[0, 1, 2, 3]] });
  const palette = ['#123456', '#abcdef'], ramps = [[0, 1]];
  const custom = createProject(8, 8, { palette, ramps });
  palette[0] = '#ffffff'; ramps[0][0] = 1;
  assert.equal(custom.palette[0], '#123456');
  assert.deepEqual(custom.paletteLighting.ramps, [[0, 1]]);
  assert.deepEqual(createProject(8, 8, { palette: ['#123456'] }).paletteLighting.ramps, []);
});

test('material ramps never cross into another material; unassigned colors stay fixed', () => {
  const colors = [...STARTER_RAMPS.frost.colors, ...STARTER_RAMPS.volcanic.colors, '#ff00a1'];
  const p = createProject(3, 1, { palette: colors, ramps: [[0, 1, 2, 3], [4, 5, 6, 7]] });
  p.frames[0].cels[p.layers[0].id] = [1, 5, 8];
  p.light = { ...p.light, x: 0.5, y: 0.5, radius: 4, strength: 2, ambient: 1 };
  let image = rgbaPixels(p, 0, true, flattenFrame(p, 0));
  const hex = offset => '#' + [...image.slice(offset, offset + 3)].map(n => n.toString(16).padStart(2, '0')).join('');
  assert.equal(hex(0), colors[3]); assert.equal(hex(4), colors[7]); assert.equal(hex(8), colors[8]);
  p.light.strength = 0; p.light.ambient = 0;
  image = rgbaPixels(p, 0, true, flattenFrame(p, 0));
  assert.equal(hex(0), colors[0]); assert.equal(hex(4), colors[4]); assert.equal(hex(8), colors[8]);
});

test('all light shapes, dithering and animated keys stay inside the lock with hard transparency', () => {
  const p = createProject(12, 12);
  const cel = p.frames[0].cels[p.layers[0].id];
  for (let y = 1; y < 11; y++) for (let x = 1; x < 11; x++) cel[y * 12 + x] = 1 + x % 2;
  addFrame(p, 0); addFrame(p, 0);
  p.light.keyframed = true;
  const before = JSON.stringify(p.frames.map(f => f.cels));
  const allowed = new Set(p.palette.map(c => c.toLowerCase()));
  for (const type of ['radial', 'cone', 'linear', 'form']) for (const dither of [false, true]) {
    p.frames[0].light = { ...p.light, type, dither, x: 0.2, angle: 350 };
    p.frames[2].light = { ...p.light, type, dither, x: 0.8, angle: 10 };
    for (let frame = 0; frame < 3; frame++) {
      const rgba = rgbaPixels(p, frame, true, flattenFrame(p, frame));
      for (let i = 0; i < rgba.length; i += 4) {
        assert.ok(rgba[i + 3] === 0 || rgba[i + 3] === 255);
        if (rgba[i + 3]) assert.ok(allowed.has('#' + [...rgba.slice(i, i + 3)].map(n => n.toString(16).padStart(2, '0')).join('')));
      }
    }
  }
  assert.equal(JSON.stringify(p.frames.map(f => f.cels)), before);
  validateProject(JSON.parse(JSON.stringify(p)));
});

test('legacy mode and projects without mapping metadata retain original warm/cool output', () => {
  assert.deepEqual(shadeColor('#37304c', 1), [157, 135, 136]);
  assert.deepEqual(shadeColor('#37304c', -1), [48, 39, 84]);
  const p = createProject(1, 1, { palette: ['#37304c'] });
  p.frames[0].cels[p.layers[0].id][0] = 0;
  p.light = { ...p.light, x: 0.5, y: 0.5, strength: 2, ambient: 1 };
  delete p.paletteLighting;
  const legacy = rgbaPixels(p, 0, true);
  assert.deepEqual([...legacy], [157, 135, 136, 255]);
  p.paletteLighting = { mode: 'legacy', ramps: [] };
  assert.deepEqual(rgbaPixels(p, 0, true), legacy);
  assert.deepEqual([...rgbaPixels(p, 0, false)], [55, 48, 76, 255]);
});

test('invalid ramp edits/imports fail instead of silently selecting colors', () => {
  assert.deepEqual(parsePaletteRamps('0, 1\n2 3', 4), [[0, 1], [2, 3]]);
  assert.deepEqual(parsePaletteRamps('', 4), []);
  for (const text of ['0, 4', '0, 0', '0, 1\n1, 2', '-1', '1.5', '0, potato'])
    assert.throws(() => parsePaletteRamps(text, 4));
  const p = createProject();
  p.paletteLighting.ramps = [[0, 99]];
  assert.throws(() => validateProject(p), /palette lighting/);
  p.paletteLighting = { mode: 'auto', ramps: [] };
  assert.throws(() => validateProject(p), /palette lighting/);
});
