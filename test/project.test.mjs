import test from 'node:test';
import assert from 'node:assert/strict';
import { createProject as createNativeProject, LEGACY_PALETTE, addLayer, addFrame, validateProject, flattenFrame, lightForFrame, partPixels } from '../src/project.mjs';
import { lightLevel, rgbaPixels } from '../src/lighting.mjs';

// Existing behavior tests use the original project defaults, as saved projects do.
function createProject(width, height) {
  const project = createNativeProject(width, height, { palette: LEGACY_PALETTE });
  delete project.paletteLighting;
  project.light.dither = true;
  return project;
}

test('layers and animation frames preserve independent editable cels', () => {
  const project = createProject(4, 4);
  const base = project.layers[0].id;
  project.frames[0].cels[base][5] = 2;
  const sword = addLayer(project, 'Sword');
  project.frames[0].cels[sword.id][5] = 7;
  const next = addFrame(project, 0);
  project.frames[next].cels[sword.id][5] = -1;
  assert.equal(flattenFrame(project, 0)[5], 7);
  assert.equal(flattenFrame(project, next)[5], 2);
  assert.equal(project.frames[0].cels[sword.id][5], 7);
  assert.equal(project.frames[next].cels[sword.id][5], -1);
  assert.equal(validateProject(JSON.parse(JSON.stringify(project))).frames.length, 2);
});

test('lighting moves preview colors without changing the authored pixels', () => {
  const project = createProject(4, 4);
  project.frames[0].cels[project.layers[0].id][0] = 7;
  const source = JSON.stringify(project.frames[0].cels);
  const first = rgbaPixels(project, 0, true, flattenFrame(project, 0));
  project.light.x = 1; project.light.y = 1;
  const moved = rgbaPixels(project, 0, true, flattenFrame(project, 0));
  assert.notDeepEqual([...first.slice(0, 3)], [...moved.slice(0, 3)]);
  assert.equal(JSON.stringify(project.frames[0].cels), source);
  assert.ok(lightLevel(0, 0, 4, 4, project.light) <= 0);
});

test('invalid palette and cel indices are rejected on import', () => {
  const project = createProject(2, 2);
  project.frames[0].cels[project.layers[0].id][0] = 99;
  assert.throws(() => validateProject(project), /cel pixels/);
});

test('part inspection colors follow visible layer ownership without recoloring source pixels', () => {
  const project = createProject(2, 1);
  const base = project.layers[0];
  base.partColor = '#ff0000';
  project.frames[0].cels[base.id][0] = 3;
  const front = addLayer(project, 'Sleeve');
  front.partColor = '#00ff00';
  project.frames[0].cels[front.id][0] = 6;
  const pixels = partPixels(project, 0);
  assert.deepEqual([...pixels.slice(0, 4)], [0, 255, 0, 255]);
  front.visible = false;
  assert.deepEqual([...partPixels(project, 0).slice(0, 4)], [255, 0, 0, 255]);
  assert.equal(project.frames[0].cels[base.id][0], 3);
  assert.equal(project.frames[0].cels[front.id][0], 6);
});

test('light keyframes interpolate across frames and preserve legacy projects', () => {
  const project = createProject(2, 2);
  addFrame(project, 0); addFrame(project, 1);
  project.light.keyframed = true;
  project.frames[0].light = { x: 0, y: 0, radius: 1, strength: 1, ambient: 0.5, dither: true };
  project.frames[2].light = { x: 1, y: 1, radius: 2, strength: 0.5, ambient: 1, dither: false };
  assert.equal(lightForFrame(project, 1).x, 0.5);
  assert.equal(lightForFrame(project, 1).radius, 1.5);
  assert.equal(lightForFrame(project, 1).dither, false);
  assert.equal(project.frames[1].light, undefined);
  project.frames[0].duration = 80;
  project.frames[1].duration = 160;
  assert.equal(lightForFrame(project, 1).x, 1 / 3);
  assert.equal(validateProject(JSON.parse(JSON.stringify(project))).frames.length, 3);
  delete project.light.keyframed;
  for (const field of ['type', 'angle', 'spread', 'rim']) delete project.light[field];
  delete project.layers[0].partColor;
  for (const frame of project.frames) delete frame.light;
  assert.equal(validateProject(project).light.x, 0.25);
  assert.equal(lightForFrame(project, 1).type, 'radial');
});

test('cone and linear light use direction and distance instead of a circular pool', () => {
  const light = { x: 0.5, y: 0.5, radius: 1, strength: 2, ambient: 0,
    dither: false, type: 'cone', angle: 0, spread: 50, rim: 0.5 };
  assert.ok(lightLevel(13, 8, 16, 16, light) > lightLevel(2, 8, 16, 16, light));
  assert.ok(lightLevel(13, 8, 16, 16, light) > lightLevel(8, 2, 16, 16, light));
  light.type = 'linear'; light.x = 0;
  assert.ok(lightLevel(2, 8, 16, 16, light) > lightLevel(14, 8, 16, 16, light));
  assert.equal(validateProject({ ...createProject(), light }).light.type, 'linear');
});

test('form light follows the opaque contour and leaves authored cels unchanged', () => {
  const project = createProject(7, 7);
  const cel = project.frames[0].cels[project.layers[0].id];
  for (let y = 1; y < 6; y++) for (let x = 1; x < 6; x++) cel[y * 7 + x] = 7;
  project.light = { x: 0.5, y: 0.5, radius: 1, strength: 1.7, ambient: 0.35,
    dither: false, keyframed: false, type: 'form', angle: 0, spread: 70, rim: 1 };
  const before = [...cel];
  const lit = rgbaPixels(project, 0, true, flattenFrame(project, 0));
  const left = [...lit.slice((3 * 7 + 1) * 4, (3 * 7 + 1) * 4 + 3)];
  const right = [...lit.slice((3 * 7 + 5) * 4, (3 * 7 + 5) * 4 + 3)];
  assert.notDeepEqual(left, right);
  assert.deepEqual([...lit.slice(0, 4)], [0, 0, 0, 0]);
  assert.deepEqual(cel, before);
});

test('new light keys interpolate direction across zero and accept legacy keys', () => {
  const project = createProject(2, 2);
  addFrame(project, 0); addFrame(project, 1);
  project.light.keyframed = true;
  project.frames[0].light = { ...project.light, angle: 350, type: 'cone' };
  project.frames[2].light = { ...project.light, angle: 10, type: 'form', rim: 1 };
  const middle = lightForFrame(project, 1);
  assert.equal(middle.angle, 0);
  assert.equal(middle.type, 'form');
  assert.ok(middle.rim > 0.65 && middle.rim < 1);
  assert.equal(validateProject(project).frames.length, 3);
  project.frames[0].light = { x: 0, y: 0, radius: 1, strength: 1,
    ambient: 0.5, dither: false };
  assert.equal(lightForFrame(project, 0).type, 'radial');
});
