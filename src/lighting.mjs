import { lightForFrame, completeLight } from './project.mjs';

// Preview lighting is quantized per pixel. Source palette indices remain untouched.
const BAYER4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));
const hexRgb = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16));

export function shadeColor(hex, level) {
  const [r, g, b] = hexRgb(hex);
  // Warm highlights and cool shadows create a small authored-looking ramp.
  const target = level >= 0 ? [255, 219, 162] : [60, 48, 109];
  const blend = clamp(Math.abs(level) * (level >= 0 ? 0.42 : 0.7), 0, 0.75);
  const scale = level >= 0 ? 1 + level * 0.55 : 1 + level * 0.65;
  return [r, g, b].map((value, i) => Math.round(clamp(value * scale * (1 - blend) + target[i] * blend, 0, 255)));
}

export function lightLevel(x, y, width, height, sourceLight, outwardNormal = null) {
  const light = completeLight(sourceLight);
  const dx = (x + 0.5) / width - light.x;
  const dy = (y + 0.5) / height - light.y;
  const distance = Math.hypot(dx, dy);
  const radians = light.angle * Math.PI / 180;
  const directionX = Math.cos(radians), directionY = Math.sin(radians);
  const along = dx * directionX + dy * directionY;
  let falloff;
  if (light.type === 'cone') {
    const half = light.spread / 2;
    const offAxis = Math.acos(clamp(along / Math.max(distance, 1e-9), -1, 1)) * 180 / Math.PI;
    const edge = clamp((half - offAxis) / Math.min(12, half * 0.4), 0, 1);
    falloff = along > 0 ? clamp(1 - distance / light.radius, 0, 1) * edge : 0;
  } else if (light.type === 'linear') {
    falloff = clamp(1 - Math.max(0, along) / light.radius, 0, 1);
  } else if (light.type === 'form') {
    const wash = clamp(0.65 - along / (2 * light.radius), 0, 1) * 0.72;
    const [nx, ny] = outwardNormal ?? [0, 0];
    const length = Math.hypot(nx, ny);
    const rim = length ? clamp(-(nx * directionX + ny * directionY) / length, 0, 1) * light.rim : 0;
    falloff = clamp(wash + rim, 0, 1);
  } else {
    falloff = clamp(1 - distance / light.radius, 0, 1);
  }
  const raw = clamp(light.ambient - 1 + falloff * light.strength, -1, 1);
  const stepped = raw * 4;
  if (!light.dither) return Math.round(stepped) / 4;
  const low = Math.floor(stepped);
  const fraction = stepped - low;
  const threshold = (BAYER4[(y & 3) * 4 + (x & 3)] + 0.5) / 16;
  return clamp((low + (fraction > threshold ? 1 : 0)) / 4, -1, 1);
}

export function rgbaPixels(project, frameIndex, lit = false, flattened) {
  const pixels = flattened ?? project.frames[frameIndex].cels[project.layers[0].id];
  const data = new Uint8ClampedArray(pixels.length * 4);
  const locked = project.paletteLighting?.mode === 'locked';
  const palette = project.palette.map(hexRgb);
  const materialRamps = new Map();
  if (locked) for (const ramp of project.paletteLighting.ramps) {
    ramp.forEach((index, position) => materialRamps.set(index, { ramp, position }));
  }
  const ramps = project.palette.map((color, index) => Array.from({ length: 9 }, (_, step) => {
    const level = (step - 4) / 4;
    if (!lit || level === 0) return palette[index];
    if (!locked) return shadeColor(color, level); // Missing metadata preserves old projects exactly.
    const material = materialRamps.get(index);
    if (!material) return palette[index]; // No implicit cross-material color matching.
    const { ramp, position } = material;
    const offset = level >= 0 ? Math.round(level * (ramp.length - 1 - position)) : -Math.round(-level * position);
    return palette[ramp[position + offset]];
  }));
  const light = lightForFrame(project, frameIndex);
  const opaque = (x, y) => x >= 0 && y >= 0 && x < project.width && y < project.height &&
    pixels[y * project.width + x] >= 0 ? 1 : 0;
  for (let i = 0; i < pixels.length; i++) {
    const paletteIndex = pixels[i];
    if (paletteIndex < 0) continue;
    const x = i % project.width, y = Math.floor(i / project.width);
    const normal = lit && light.type === 'form' ? [
      opaque(x - 1, y) + opaque(x - 2, y) - opaque(x + 1, y) - opaque(x + 2, y),
      opaque(x, y - 1) + opaque(x, y - 2) - opaque(x, y + 1) - opaque(x, y + 2)
    ] : null;
    const level = lit ? lightLevel(x, y, project.width, project.height, light, normal) : 0;
    const rgb = ramps[paletteIndex][Math.round(level * 4) + 4];
    data.set([rgb[0], rgb[1], rgb[2], 255], i * 4);
  }
  return data;
}
