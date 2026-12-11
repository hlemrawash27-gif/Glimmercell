export const FORMAT = 'glimmercell/v1';
export const LEGACY_PALETTE = [
  '#191528', '#37304c', '#615579', '#9b8ab3', '#e8daf7',
  '#283d54', '#396b80', '#5bb8bb', '#b1e4da',
  '#703e5b', '#c06176', '#e99b8d', '#f6d6a3', '#fff1d6',
  '#5b493f', '#a97557', '#d7aa71'
];
// Color starting points, not sprite/art presets. Each is an authored dark-to-light ramp.
export const STARTER_RAMPS = {
  frost: { name: 'Frost / blade', colors: ['#142c4c', '#1f78c8', '#4de2ff', '#e6ffff'] },
  venom: { name: 'Verdant / venom', colors: ['#13331e', '#227a34', '#4ce043', '#d8ff75'] },
  volcanic: { name: 'Amber / volcanic', colors: ['#3b120c', '#b82916', '#ff6a1a', '#ffd94a'] },
  void: { name: 'Arcane / void', colors: ['#241142', '#6e27c5', '#c84bff', '#f7dcff'] },
  gold: { name: 'Bone / sand / gold', colors: ['#4a3219', '#b57c2a', '#f0be46', '#fff4b8'] }
};
export const DEFAULT_PALETTE = [...STARTER_RAMPS.frost.colors];
export const PART_COLORS = ['#e8655b', '#6fb8c3', '#f3ba50', '#a888d4', '#76c49a', '#e98bb3', '#84a8e8', '#db9b62'];
export const LIGHT_TYPES = ['radial', 'cone', 'linear', 'form'];
export const LIGHT_SHAPE_DEFAULTS = { type: 'radial', angle: 45, spread: 70, rim: 0.65 };
export const completeLight = light => ({ ...LIGHT_SHAPE_DEFAULTS, ...light });

const blankCel = (width, height) => Array(width * height).fill(-1);
const makeId = () => globalThis.crypto?.randomUUID?.() ?? `layer-${Date.now()}-${Math.random().toString(36).slice(2)}`;

export function createProject(width = 16, height = 16, options = {}) {
  const layer = { id: makeId(), name: 'Base', visible: true, partColor: PART_COLORS[0] };
  return validateProject({
    format: FORMAT,
    name: 'Untitled sprite',
    width,
    height,
    palette: [...(options.palette ?? DEFAULT_PALETTE)],
    paletteLighting: { mode: 'locked', ramps: options.ramps?.map(ramp => [...ramp]) ?? (options.palette ? [] : [[0, 1, 2, 3]]) },
    layers: [layer],
    frames: [{ duration: 120, cels: { [layer.id]: blankCel(width, height) } }],
    light: { x: 0.25, y: 0.15, radius: 0.9, strength: 0.9, ambient: 0.55,
      dither: false, keyframed: false, ...LIGHT_SHAPE_DEFAULTS }
  });
}

export function validatePaletteLighting(setting, paletteSize) {
  if (!setting || !['locked', 'legacy'].includes(setting.mode) || !Array.isArray(setting.ramps) || setting.ramps.length > 64)
    throw new Error('Invalid palette lighting: expected a mode and material ramps');
  const seen = new Set();
  for (const ramp of setting.ramps) {
    if (!Array.isArray(ramp) || !ramp.length) throw new Error('Invalid palette lighting: empty material ramp');
    for (const index of ramp) {
      if (!Number.isInteger(index) || index < 0 || index >= paletteSize || seen.has(index))
        throw new Error('Invalid palette lighting: use each valid palette index in at most one ramp');
      seen.add(index);
    }
  }
  return setting;
}

export function parsePaletteRamps(text, paletteSize) {
  const ramps = text.trim() ? text.trim().split(/\r?\n/).map(line => {
    const tokens = line.trim().split(/[\s,]+/);
    if (tokens.some(token => !/^\d+$/.test(token))) throw new Error('Use palette indices separated by commas, one material ramp per line.');
    return tokens.map(Number);
  }) : [];
  return validatePaletteLighting({ mode: 'locked', ramps }, paletteSize).ramps;
}

export function addLayer(project, name = 'Layer') {
  if (project.layers.length >= 32) throw new Error('Maximum 32 layers');
  const layer = { id: makeId(), name: String(name).slice(0, 40) || 'Layer', visible: true, partColor: PART_COLORS[project.layers.length % PART_COLORS.length] };
  project.layers.push(layer);
  for (const frame of project.frames) frame.cels[layer.id] = blankCel(project.width, project.height);
  return layer;
}

export function addFrame(project, sourceIndex = null) {
  if (project.frames.length >= 120) throw new Error('Maximum 120 frames');
  const source = sourceIndex == null ? null : project.frames[sourceIndex];
  const cels = {};
  for (const layer of project.layers) {
    cels[layer.id] = source ? [...source.cels[layer.id]] : blankCel(project.width, project.height);
  }
  const frame = { duration: source?.duration ?? 120, cels };
  if (source?.light) frame.light = { ...source.light };
  project.frames.push(frame);
  return project.frames.length - 1;
}

export function validateProject(value) {
  const bad = message => { throw new Error(`Invalid Glimmercell project: ${message}`); };
  if (!value || value.format !== FORMAT) bad('format');
  if (!Number.isInteger(value.width) || value.width < 1 || value.width > 128 ||
      !Number.isInteger(value.height) || value.height < 1 || value.height > 128) bad('canvas size');
  if (!Array.isArray(value.palette) || !value.palette.length || value.palette.length > 64 ||
      value.palette.some(color => typeof color !== 'string' || !/^#[0-9a-fA-F]{6}$/.test(color))) bad('palette');
  if (value.paletteLighting != null) validatePaletteLighting(value.paletteLighting, value.palette.length);
  if (!Array.isArray(value.layers) || !value.layers.length || value.layers.length > 32) bad('layers');
  const ids = new Set();
  for (const layer of value.layers) {
    if (!layer || typeof layer.id !== 'string' || !layer.id || ids.has(layer.id) ||
        typeof layer.name !== 'string' || typeof layer.visible !== 'boolean' ||
        (layer.partColor != null && !/^#[0-9a-fA-F]{6}$/.test(layer.partColor))) bad('layer metadata');
    ids.add(layer.id);
  }
  if (!Array.isArray(value.frames) || !value.frames.length || value.frames.length > 120) bad('frames');
  for (const frame of value.frames) {
    if (!Number.isInteger(frame?.duration) || frame.duration < 20 || frame.duration > 5000 ||
        !frame.cels || typeof frame.cels !== 'object') bad('frame metadata');
    if (Object.keys(frame.cels).length !== ids.size) bad('cel count');
    for (const id of ids) {
      const cel = frame.cels[id];
      if (!Array.isArray(cel) || cel.length !== value.width * value.height ||
          cel.some(pixel => !Number.isInteger(pixel) || pixel < -1 || pixel >= value.palette.length)) bad('cel pixels');
    }
    if (frame.light != null && !validLight(frame.light)) bad('frame light');
  }
  const light = value.light;
  if (!validLight(light) || (light.keyframed != null && typeof light.keyframed !== 'boolean')) bad('light');
  return value;
}

function validLight(light) {
  return light && ['x', 'y', 'radius', 'strength', 'ambient'].every(key => Number.isFinite(light[key])) &&
    typeof light.dither === 'boolean' && light.radius > 0 && light.radius <= 4 &&
    light.strength >= 0 && light.strength <= 2 && light.ambient >= 0 && light.ambient <= 1.5 &&
    (light.type == null || LIGHT_TYPES.includes(light.type)) &&
    (light.angle == null || (Number.isFinite(light.angle) && light.angle >= 0 && light.angle < 360)) &&
    (light.spread == null || (Number.isFinite(light.spread) && light.spread >= 10 && light.spread <= 170)) &&
    (light.rim == null || (Number.isFinite(light.rim) && light.rim >= 0 && light.rim <= 1));
}

export function lightForFrame(project, index) {
  if (!project.light.keyframed) return completeLight(project.light);
  const keys = project.frames.map((frame, i) => frame.light ? i : -1).filter(i => i >= 0);
  if (!keys.length) return completeLight(project.light);
  const before = keys.filter(i => i <= index).at(-1) ?? keys[0];
  const after = keys.find(i => i >= index) ?? keys.at(-1);
  if (before === after) return completeLight(project.frames[before].light);
  const a = completeLight(project.frames[before].light), b = completeLight(project.frames[after].light);
  const elapsed = (from, to) => project.frames.slice(from, to).reduce((sum, frame) => sum + frame.duration, 0);
  const t = elapsed(before, index) / elapsed(before, after);
  const angleDelta = ((b.angle - a.angle + 540) % 360) - 180;
  return {
    x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t,
    radius: a.radius + (b.radius - a.radius) * t,
    strength: a.strength + (b.strength - a.strength) * t,
    ambient: a.ambient + (b.ambient - a.ambient) * t,
    dither: t < 0.5 ? a.dither : b.dither,
    type: t < 0.5 ? a.type : b.type,
    angle: (a.angle + angleDelta * t + 360) % 360,
    spread: a.spread + (b.spread - a.spread) * t,
    rim: a.rim + (b.rim - a.rim) * t
  };
}

export function partPixels(project, index, onlyLayerId = null) {
  const rgba = new Uint8ClampedArray(project.width * project.height * 4);
  project.layers.forEach((layer, layerIndex) => {
    if ((onlyLayerId && layer.id !== onlyLayerId) || (!onlyLayerId && !layer.visible)) return;
    const color = layer.partColor ?? PART_COLORS[layerIndex % PART_COLORS.length];
    const rgb = [1, 3, 5].map(i => parseInt(color.slice(i, i + 2), 16));
    project.frames[index].cels[layer.id].forEach((pixel, i) => {
      if (pixel < 0) return;
      rgba.set([rgb[0], rgb[1], rgb[2], 255], i * 4);
    });
  });
  return rgba;
}

export function flattenFrame(project, index) {
  const frame = project.frames[index];
  const out = blankCel(project.width, project.height);
  for (const layer of project.layers) {
    if (!layer.visible) continue;
    const cel = frame.cels[layer.id];
    for (let i = 0; i < out.length; i++) if (cel[i] !== -1) out[i] = cel[i];
  }
  return out;
}
