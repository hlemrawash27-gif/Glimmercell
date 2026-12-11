import { createProject, addLayer, addFrame, validateProject, flattenFrame, lightForFrame, completeLight, partPixels, PART_COLORS, STARTER_RAMPS, parsePaletteRamps } from '/project.mjs';
import { rgbaPixels } from '/lighting.mjs';

const $ = id => document.getElementById(id);
const storageKey = 'glimmercell.project.v1';
let project, needsPaletteChoice = false;
try { project = validateProject(JSON.parse(localStorage.getItem(storageKey))); }
catch { project = createProject(); needsPaletteChoice = true; }
let frameIndex = 0, layerId = project.layers.at(-1).id, colorIndex = Math.min(1, project.palette.length - 1), tool = 'pencil';
let playing = false, playIndex = 0, playTimer = null, dragging = false, lightDragging = false;
let partsView = false, showGrid = true, isolatedLayerId = null, strokeStart = null, strokeCel = null;
const undoStack = [], redoStack = [];
const editor = $('editor'), preview = $('lit-editor');
const sourceWell = editor.parentElement, litWell = preview.parentElement;
let viewScale = null;

function displayScale() {
  if (viewScale != null) return viewScale;
  const width = Math.min(sourceWell.clientWidth, litWell.clientWidth) - 32;
  const height = Math.min(sourceWell.clientHeight, litWell.clientHeight) - 32;
  return Math.max(1, Math.min(64, Math.floor(Math.min(width / project.width, height / project.height))));
}

function status(message, error = false) { $('status').textContent = message; $('status').style.color = error ? '#a64031' : '#65584d'; }
function autosave() { try { localStorage.setItem(storageKey, JSON.stringify(project)); } catch { status('Browser storage is full. Save the project JSON.', true); } }
function checkpoint() { undoStack.push(JSON.stringify(project)); if (undoStack.length > 40) undoStack.shift(); redoStack.length = 0; }
function changed({ lists = false } = {}) { autosave(); drawEditor(); drawPreview(); if (lists) renderLists(); refreshControls(); }
function restore(snapshot) {
  project = validateProject(JSON.parse(snapshot));
  frameIndex = Math.min(frameIndex, project.frames.length - 1);
  if (!project.layers.some(layer => layer.id === layerId)) layerId = project.layers.at(-1).id;
  colorIndex = Math.min(colorIndex, project.palette.length - 1);
  changed({ lists: true });
}
function undo() { if (!undoStack.length) return; redoStack.push(JSON.stringify(project)); restore(undoStack.pop()); }
function redo() { if (!redoStack.length) return; undoStack.push(JSON.stringify(project)); restore(redoStack.pop()); }

function imageCanvas(frame, lit = false, layer = null, partView = false) {
  const canvas = document.createElement('canvas');
  canvas.width = project.width; canvas.height = project.height;
  const pixels = layer ? project.frames[frame].cels[layer] : flattenFrame(project, frame);
  const rgba = partView ? partPixels(project, frame, layer) : rgbaPixels(project, frame, lit, pixels);
  canvas.getContext('2d').putImageData(new ImageData(rgba, project.width, project.height), 0, 0);
  return canvas;
}
function drawEditor() {
  const scale = displayScale();
  editor.width = project.width * scale; editor.height = project.height * scale;
  const ctx = editor.getContext('2d');
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(imageCanvas(playing ? playIndex : frameIndex, false, isolatedLayerId, partsView), 0, 0, editor.width, editor.height);
  if (showGrid && scale >= 8) {
    ctx.strokeStyle = 'rgba(61,42,34,.17)'; ctx.lineWidth = 1; ctx.beginPath();
    for (let x = 0; x <= project.width; x++) { ctx.moveTo(x * scale + .5, 0); ctx.lineTo(x * scale + .5, editor.height); }
    for (let y = 0; y <= project.height; y++) { ctx.moveTo(0, y * scale + .5); ctx.lineTo(editor.width, y * scale + .5); }
    ctx.stroke();
  }
  $('canvas-size').textContent = `${project.width} × ${project.height}`;
  $('zoom-label').textContent = viewScale == null ? `Fit · ${scale}×` : `${scale}×`;
}
function drawPreview() {
  const scale = displayScale();
  preview.width = project.width * scale; preview.height = project.height * scale;
  const frame = playing ? playIndex : frameIndex;
  const ctx = preview.getContext('2d'); ctx.imageSmoothingEnabled = false;
  ctx.drawImage(imageCanvas(frame, true, isolatedLayerId), 0, 0, preview.width, preview.height);
  const light = lightForFrame(project, frame);
  const px = light.x * preview.width, py = light.y * preview.height;
  const radius = Math.max(6, scale * .27);
  ctx.lineWidth = Math.max(2, scale * .09);
  ctx.strokeStyle = '#44291f'; ctx.beginPath(); ctx.arc(px, py, radius + 2, 0, Math.PI * 2); ctx.stroke();
  ctx.strokeStyle = '#fff4dc'; ctx.beginPath(); ctx.arc(px, py, radius, 0, Math.PI * 2); ctx.stroke();
  ctx.fillStyle = '#d96938'; ctx.fillRect(Math.round(px - 2), Math.round(py - 2), 4, 4);
  if (light.type !== 'radial') {
    const a = light.angle * Math.PI / 180, length = Math.max(20, scale * 3);
    ctx.strokeStyle = '#fff4dc'; ctx.lineWidth = 2; ctx.beginPath();
    ctx.moveTo(px, py); ctx.lineTo(px + Math.cos(a) * length, py + Math.sin(a) * length); ctx.stroke();
    if (light.type === 'cone') {
      for (const side of [-1, 1]) {
        const edge = a + side * light.spread * Math.PI / 360;
        ctx.beginPath(); ctx.moveTo(px, py);
        ctx.lineTo(px + Math.cos(edge) * length, py + Math.sin(edge) * length); ctx.stroke();
      }
    }
  }
  $('preview-status').textContent = `Frame ${frame + 1} of ${project.frames.length}`;
}
function renderPalette() {
  const palette = $('palette'); palette.replaceChildren();
  project.palette.forEach((color, index) => {
    const swatch = document.createElement('button');
    swatch.className = `swatch${colorIndex === index ? ' active' : ''}`;
    swatch.style.background = color; swatch.title = `${index}: ${color}`;
    swatch.setAttribute('aria-label', `Color ${index + 1} ${color}`);
    swatch.onclick = () => { colorIndex = index; tool = 'pencil'; renderPalette(); refreshTools(); };
    palette.append(swatch);
  });
  $('color-count').textContent = `${project.palette.length} colors`;
  $('color-picker').value = project.palette[colorIndex];
}
function renderLayers() {
  const list = $('layers'); list.replaceChildren();
  project.layers.forEach((layer, index) => {
    const row = document.createElement('button'); row.className = `layer${layer.id === layerId ? ' selected' : ''}`;
    const dot = document.createElement('span'); dot.className = 'part-dot'; dot.style.background = layer.partColor ?? PART_COLORS[index % PART_COLORS.length];
    const eye = document.createElement('span'); eye.className = 'eye'; eye.textContent = layer.visible ? '◉' : '○';
    eye.title = 'Toggle visibility';
    eye.onclick = event => { event.stopPropagation(); checkpoint(); layer.visible = !layer.visible; changed({ lists: true }); };
    const name = document.createElement('span'); name.className = 'layer-name'; name.textContent = layer.name;
    row.append(dot, eye, name); row.onclick = () => { layerId = layer.id; if (isolatedLayerId) isolatedLayerId = layer.id; renderLayers(); renderPartLegend(); refreshControls(); drawEditor(); drawPreview(); };
    row.ondblclick = () => { const next = prompt('Layer name', layer.name); if (next?.trim()) { checkpoint(); layer.name = next.trim().slice(0, 40); changed({ lists: true }); } };
    list.append(row);
  });
  renderPartLegend();
}
function renderPartLegend() {
  const legend = $('parts-legend'); legend.replaceChildren(); legend.hidden = !partsView;
  if (!partsView) return;
  const heading = document.createElement('span'); heading.className = 'legend-heading'; heading.textContent = 'PART IDS'; legend.append(heading);
  project.layers.forEach((layer, index) => {
    const chip = document.createElement('button'); chip.className = `part-chip${layer.id === layerId ? ' active' : ''}`;
    const dot = document.createElement('i'); dot.style.background = layer.partColor ?? PART_COLORS[index % PART_COLORS.length];
    const label = document.createElement('span'); label.textContent = layer.name;
    chip.append(dot, label); chip.onclick = () => { layerId = layer.id; if (isolatedLayerId) isolatedLayerId = layer.id; renderLayers(); refreshControls(); drawEditor(); drawPreview(); };
    legend.append(chip);
  });
}
function renderFrames() {
  const list = $('frames'); list.replaceChildren();
  project.frames.forEach((frame, index) => {
    const button = document.createElement('button'); button.className = `frame${index === frameIndex ? ' selected' : ''}`;
    const thumb = document.createElement('canvas'); thumb.width = project.width; thumb.height = project.height;
    thumb.getContext('2d').drawImage(imageCanvas(index), 0, 0);
    const label = document.createElement('span'); label.textContent = `${index + 1} · ${frame.duration}ms`;
    if (frame.light) { const key = document.createElement('span'); key.className = 'light-key-mark'; key.textContent = '◆'; key.title = 'Light keyframe'; button.append(key); }
    button.append(thumb, label); button.onclick = () => { frameIndex = index; changed({ lists: true }); };
    list.append(button);
  });
}
function renderLists() { renderPalette(); renderLayers(); renderFrames(); }
function refreshTools() {
  document.querySelectorAll('[data-tool]').forEach(button => button.classList.toggle('active', button.dataset.tool === tool));
  const hints = { pencil: 'Pencil · B', eraser: 'Eraser · E', fill: 'Fill · G', pick: 'Pick color · I', line: 'Line · L', rect: 'Rectangle · R' };
  $('tool-hint').textContent = partsView ? 'Click a part to select it' : hints[tool];
}
function refreshControls() {
  $('project-name').value = project.name;
  $('duration').value = project.frames[frameIndex].duration;
  $('duration-label').textContent = `${project.frames[frameIndex].duration} ms`;
  const light = lightForFrame(project, frameIndex);
  $('light-type').value = light.type;
  const mapping = project.paletteLighting ?? { mode: 'legacy', ramps: [] };
  $('light-color-mode').value = mapping.mode;
  $('ramp-controls').hidden = mapping.mode !== 'locked';
  if (document.activeElement !== $('light-ramps')) $('light-ramps').value = mapping.ramps.map(ramp => ramp.join(', ')).join('\n');
  const mapped = new Set(mapping.ramps.flat()).size;
  $('light-palette-hint').textContent = mapping.mode === 'locked'
    ? `Uses approved colors only. ${project.palette.length - mapped} unassigned colors keep their source shade.`
    : 'Original warm / cool lighting; baked exports can contain additional shades.';
  for (const key of ['radius', 'strength', 'ambient', 'angle', 'spread', 'rim']) {
    $(key).value = light[key];
    $(`${key}-value`).textContent = key === 'angle' || key === 'spread' ? `${Math.round(light[key])}°` : Number(light[key]).toFixed(2);
  }
  $('angle-control').hidden = light.type === 'radial';
  $('spread-control').hidden = light.type !== 'cone';
  $('rim-control').hidden = light.type !== 'form';
  $('light-mode-hint').textContent = ({
    radial: 'A local glow around the marker.',
    cone: 'A beam from the marker in the chosen direction.',
    linear: 'A directional wash across the canvas.',
    form: 'Directional light that follows opaque edges and planes.'
  })[light.type];
  $('dither').checked = light.dither;
  $('light-keyframed').checked = !!project.light.keyframed;
  $('light-key-status').textContent = !project.light.keyframed ? 'One light for every frame' : project.frames[frameIndex].light ? `Key on frame ${frameIndex + 1}` : `Interpolated on frame ${frameIndex + 1}`;
  $('set-light-key').disabled = !project.light.keyframed;
  $('clear-light-key').disabled = !project.light.keyframed || !project.frames[frameIndex].light;
  $('part-color').value = project.layers.find(layer => layer.id === layerId)?.partColor ?? PART_COLORS[project.layers.findIndex(layer => layer.id === layerId) % PART_COLORS.length];
  $('isolate-layer').textContent = isolatedLayerId ? 'Show all' : 'Isolate';
  $('light-footer').textContent = project.light.keyframed ? 'Drag to set a light key' : `${light.type} light · drag marker`;
  $('source-hint').textContent = partsView ? 'Inspect color-coded parts' : 'Draw the original pixels';
  refreshTools();
  $('undo').disabled = undoStack.length === 0; $('redo').disabled = redoStack.length === 0;
  $('delete-layer').disabled = project.layers.length === 1;
  $('delete-frame').disabled = project.frames.length === 1;
}

function editorPoint(event) {
  const box = editor.getBoundingClientRect();
  return [Math.floor((event.clientX - box.left) / box.width * project.width), Math.floor((event.clientY - box.top) / box.height * project.height)];
}
function fill(cel, start, oldValue, newValue) {
  if (oldValue === newValue) return;
  const queue = [start], visited = new Uint8Array(cel.length);
  while (queue.length) {
    const index = queue.pop();
    if (index < 0 || index >= cel.length || visited[index] || cel[index] !== oldValue) continue;
    visited[index] = 1; cel[index] = newValue;
    const x = index % project.width;
    if (x > 0) queue.push(index - 1);
    if (x < project.width - 1) queue.push(index + 1);
    if (index >= project.width) queue.push(index - project.width);
    if (index < cel.length - project.width) queue.push(index + project.width);
  }
}
function plotLine(cel, from, to, value) {
  let [x, y] = from;
  const [x2, y2] = to, dx = Math.abs(x2 - x), dy = -Math.abs(y2 - y);
  const sx = x < x2 ? 1 : -1, sy = y < y2 ? 1 : -1;
  let err = dx + dy;
  for (;;) {
    if (x >= 0 && x < project.width && y >= 0 && y < project.height) cel[y * project.width + x] = value;
    if (x === x2 && y === y2) break;
    const twice = 2 * err;
    if (twice >= dy) { err += dy; x += sx; }
    if (twice <= dx) { err += dx; y += sy; }
  }
}
function plotRect(cel, from, to, value) {
  const x1 = Math.max(0, Math.min(from[0], to[0])), x2 = Math.min(project.width - 1, Math.max(from[0], to[0]));
  const y1 = Math.max(0, Math.min(from[1], to[1])), y2 = Math.min(project.height - 1, Math.max(from[1], to[1]));
  for (let x = x1; x <= x2; x++) { cel[y1 * project.width + x] = value; cel[y2 * project.width + x] = value; }
  for (let y = y1; y <= y2; y++) { cel[y * project.width + x1] = value; cel[y * project.width + x2] = value; }
}
function paint(event) {
  const [x, y] = editorPoint(event);
  if (x < 0 || x >= project.width || y < 0 || y >= project.height) return;
  const cel = project.frames[frameIndex].cels[layerId], index = y * project.width + x;
  const value = tool === 'eraser' ? -1 : colorIndex;
  if (tool === 'line' || tool === 'rect') {
    cel.splice(0, cel.length, ...strokeCel);
    if (tool === 'line') plotLine(cel, strokeStart, [x, y], value);
    else plotRect(cel, strokeStart, [x, y], value);
  } else if (tool === 'fill') fill(cel, index, cel[index], value);
  else cel[index] = value;
  autosave(); drawEditor(); drawPreview(); renderFrames();
}
editor.addEventListener('pointerdown', event => {
  if (playing) stopPlay();
  const [x, y] = editorPoint(event);
  if (x < 0 || x >= project.width || y < 0 || y >= project.height) return;
  const index = y * project.width + x;
  if (partsView) {
    for (let i = project.layers.length - 1; i >= 0; i--) {
      const layer = project.layers[i];
      if (layer.visible && project.frames[frameIndex].cels[layer.id][index] !== -1) { layerId = layer.id; renderLayers(); refreshControls(); break; }
    }
    return;
  }
  if (tool === 'pick') {
    const picked = flattenFrame(project, frameIndex)[index];
    if (picked >= 0) { colorIndex = picked; tool = 'pencil'; renderPalette(); refreshTools(); status('Picked color from the visible sprite.'); }
    return;
  }
  checkpoint(); dragging = true;
  if (tool === 'line' || tool === 'rect') { strokeStart = [x, y]; strokeCel = [...project.frames[frameIndex].cels[layerId]]; }
  editor.setPointerCapture(event.pointerId); paint(event);
});
editor.addEventListener('pointermove', event => { if (dragging && tool !== 'fill') paint(event); });
editor.addEventListener('pointerup', () => { dragging = false; strokeCel = null; refreshControls(); });
editor.addEventListener('pointercancel', () => { dragging = false; strokeCel = null; });

function moveLight(event) {
  const box = preview.getBoundingClientRect();
  const { light, created } = editableLight();
  light.x = Math.max(-.5, Math.min(1.5, (event.clientX - box.left) / box.width));
  light.y = Math.max(-.5, Math.min(1.5, (event.clientY - box.top) / box.height));
  autosave(); drawPreview(); if (created) renderFrames(); refreshControls();
}
function editableLight() {
  if (!project.light.keyframed) return { light: project.light, created: false };
  const frame = project.frames[frameIndex];
  if (frame.light) return { light: frame.light, created: false };
  const { keyframed, ...evaluated } = lightForFrame(project, frameIndex);
  frame.light = evaluated;
  return { light: frame.light, created: true };
}
preview.addEventListener('pointerdown', event => { if (playing) stopPlay(); checkpoint(); lightDragging = true; preview.setPointerCapture(event.pointerId); moveLight(event); });
preview.addEventListener('pointermove', event => { if (lightDragging) moveLight(event); });
preview.addEventListener('pointerup', () => { lightDragging = false; refreshControls(); });
preview.addEventListener('pointercancel', () => { lightDragging = false; });

function stopPlay() { playing = false; clearTimeout(playTimer); $('play').textContent = '▶ Play'; drawEditor(); drawPreview(); }
function tickPlay() {
  if (!playing) return;
  drawEditor(); drawPreview();
  playTimer = setTimeout(() => { playIndex = (playIndex + 1) % project.frames.length; tickPlay(); }, project.frames[playIndex].duration);
}
$('play').onclick = () => {
  if (playing) { stopPlay(); return; }
  playing = true; playIndex = frameIndex; $('play').textContent = '■ Stop'; tickPlay();
};

$('toolbox-toggle').onclick = () => {
  document.body.classList.toggle('toolbox-hidden');
  $('toolbox-toggle').textContent = document.body.classList.contains('toolbox-hidden') ? 'Show toolbox' : 'Hide toolbox';
  requestAnimationFrame(() => { drawEditor(); drawPreview(); });
};
$('zoom-out').onclick = () => { viewScale = Math.max(1, displayScale() - 2); drawEditor(); drawPreview(); };
$('zoom-in').onclick = () => { viewScale = Math.min(64, displayScale() + 2); drawEditor(); drawPreview(); };
$('zoom-fit').onclick = () => { viewScale = null; drawEditor(); drawPreview(); };
$('grid-toggle').onclick = () => { showGrid = !showGrid; $('grid-toggle').classList.toggle('active', showGrid); $('grid-toggle').setAttribute('aria-pressed', String(showGrid)); drawEditor(); };
$('parts-toggle').onclick = () => { partsView = !partsView; $('parts-toggle').classList.toggle('active', partsView); $('parts-toggle').setAttribute('aria-pressed', String(partsView)); renderPartLegend(); refreshTools(); refreshControls(); drawEditor(); };
$('fullscreen-toggle').onclick = async () => {
  try { if (document.fullscreenElement) await document.exitFullscreen(); else await document.documentElement.requestFullscreen(); }
  catch { status('Full screen was unavailable in this browser.', true); }
};
document.addEventListener('fullscreenchange', () => {
  $('fullscreen-toggle').textContent = document.fullscreenElement ? 'Exit full screen' : 'Full screen';
  requestAnimationFrame(() => { drawEditor(); drawPreview(); });
});
new ResizeObserver(() => { if (viewScale == null) { drawEditor(); drawPreview(); } }).observe(sourceWell);
document.querySelectorAll('[data-tool]').forEach(button => button.onclick = () => { tool = button.dataset.tool; refreshTools(); });
$('undo').onclick = undo; $('redo').onclick = redo;
document.addEventListener('keydown', event => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'z') { event.preventDefault(); event.shiftKey ? redo() : undo(); }
  if (event.target instanceof HTMLInputElement || event.target instanceof HTMLSelectElement) return;
  if (event.key.toLowerCase() === 'b') { tool = 'pencil'; refreshTools(); }
  if (event.key.toLowerCase() === 'e') { tool = 'eraser'; refreshTools(); }
  const shortcuts = { g: 'fill', i: 'pick', l: 'line', r: 'rect' };
  if (shortcuts[event.key.toLowerCase()]) { tool = shortcuts[event.key.toLowerCase()]; refreshTools(); }
});
$('color-picker').onchange = event => { checkpoint(); project.palette[colorIndex] = event.target.value; changed({ lists: true }); };
$('add-color').onclick = () => {
  if (project.palette.length >= 64) { status('Palette is limited to 64 colors.', true); return; }
  checkpoint(); project.palette.push($('color-picker').value); colorIndex = project.palette.length - 1; changed({ lists: true });
};
$('light-color-mode').onchange = event => {
  checkpoint();
  project.paletteLighting ??= { mode: 'legacy', ramps: [] };
  project.paletteLighting.mode = event.target.value;
  changed();
};
$('apply-ramps').onclick = () => {
  try {
    const ramps = parsePaletteRamps($('light-ramps').value, project.palette.length);
    checkpoint(); project.paletteLighting = { mode: 'locked', ramps };
    changed(); status('Material ramps applied. Source pixels are unchanged.');
  } catch (error) { status(error.message, true); }
};
$('export-palette').onclick = () => {
  downloadBlob(new Blob([JSON.stringify({ palette: project.palette, ramps: project.paletteLighting?.ramps ?? [] }, null, 2)], { type: 'application/json' }), `${slug()}-palette.json`);
  status('Saved the current palette lock. Update it deliberately when changing colors.');
};
$('add-layer').onclick = () => { checkpoint(); layerId = addLayer(project, `Layer ${project.layers.length + 1}`).id; changed({ lists: true }); };
$('part-color').onchange = event => { checkpoint(); project.layers.find(layer => layer.id === layerId).partColor = event.target.value; changed({ lists: true }); };
$('isolate-layer').onclick = () => { isolatedLayerId = isolatedLayerId ? null : layerId; refreshControls(); drawEditor(); drawPreview(); status(isolatedLayerId ? 'Showing the selected part only.' : 'Showing all visible parts.'); };
$('delete-layer').onclick = () => {
  if (project.layers.length < 2) return;
  checkpoint(); project.layers = project.layers.filter(layer => layer.id !== layerId);
  if (isolatedLayerId === layerId) isolatedLayerId = null;
  for (const frame of project.frames) delete frame.cels[layerId];
  layerId = project.layers.at(-1).id; changed({ lists: true });
};
function moveLayer(direction) {
  const index = project.layers.findIndex(layer => layer.id === layerId), next = index + direction;
  if (next < 0 || next >= project.layers.length) return;
  checkpoint(); [project.layers[index], project.layers[next]] = [project.layers[next], project.layers[index]];
  changed({ lists: true });
}
$('layer-up').onclick = () => moveLayer(1); $('layer-down').onclick = () => moveLayer(-1);
$('add-frame').onclick = () => { checkpoint(); frameIndex = addFrame(project); changed({ lists: true }); };
$('clone-frame').onclick = () => { checkpoint(); frameIndex = addFrame(project, frameIndex); changed({ lists: true }); };
$('delete-frame').onclick = () => {
  if (project.frames.length < 2) return;
  checkpoint(); project.frames.splice(frameIndex, 1); frameIndex = Math.min(frameIndex, project.frames.length - 1);
  changed({ lists: true });
};
$('duration').oninput = event => { project.frames[frameIndex].duration = Number(event.target.value); $('duration-label').textContent = `${event.target.value} ms`; autosave(); renderFrames(); };
$('duration').onpointerdown = checkpoint;
for (const key of ['radius', 'strength', 'ambient', 'angle', 'spread', 'rim']) {
  $(key).onpointerdown = checkpoint;
  $(key).oninput = event => { if (playing) stopPlay(); const { light, created } = editableLight(); light[key] = Number(event.target.value); autosave(); drawPreview(); if (created) renderFrames(); refreshControls(); };
}
$('light-type').onchange = event => { if (playing) stopPlay(); checkpoint(); editableLight().light.type = event.target.value; changed({ lists: true }); };
$('dither').onchange = event => { if (playing) stopPlay(); checkpoint(); editableLight().light.dither = event.target.checked; changed({ lists: true }); };
$('light-keyframed').onchange = event => {
  if (playing) stopPlay(); checkpoint();
  if (event.target.checked) {
    project.light.keyframed = true;
    if (!project.frames.some(frame => frame.light)) {
      const { keyframed, ...initial } = completeLight(project.light);
      project.frames[frameIndex].light = initial;
    }
  } else {
    Object.assign(project.light, lightForFrame(project, frameIndex));
    project.light.keyframed = false;
  }
  changed({ lists: true });
};
$('set-light-key').onclick = () => { if (!project.light.keyframed) return; if (playing) stopPlay(); checkpoint(); const { keyframed, ...evaluated } = lightForFrame(project, frameIndex); project.frames[frameIndex].light = evaluated; changed({ lists: true }); status(`Light key set on frame ${frameIndex + 1}.`); };
$('clear-light-key').onclick = () => { if (!project.light.keyframed || !project.frames[frameIndex].light) return; if (playing) stopPlay(); checkpoint(); delete project.frames[frameIndex].light; changed({ lists: true }); status(`Light key removed from frame ${frameIndex + 1}.`); };
$('project-name').onchange = event => { checkpoint(); project.name = event.target.value.trim().slice(0, 80) || 'Untitled sprite'; changed(); };

for (const [id, ramp] of Object.entries(STARTER_RAMPS)) $('new-palette').add(new Option(ramp.name, id));
$('new-palette').add(new Option('Keep current palette', 'current'));
$('new-palette').add(new Option('Custom hex palette', 'custom'));
function previewNewPalette() {
  const choice = $('new-palette').value;
  $('custom-palette-field').hidden = choice !== 'custom';
  const colors = choice === 'current' ? project.palette : STARTER_RAMPS[choice]?.colors ?? [];
  $('new-palette-preview').replaceChildren(...colors.map(color => {
    const swatch = document.createElement('span'); swatch.style.background = color; swatch.title = color; return swatch;
  }));
}
function openNewProject() {
  $('new-project-error').textContent = ''; previewNewPalette(); $('new-project-dialog').showModal();
}
$('new-project').onclick = openNewProject;
$('new-palette').onchange = previewNewPalette;
$('cancel-new-project').onclick = () => $('new-project-dialog').close();
$('new-project-form').onsubmit = event => {
  event.preventDefault();
  try {
    const match = /^\s*(\d+)\s*[x×,]\s*(\d+)\s*$/.exec($('new-size').value);
    if (!match || +match[1] < 1 || +match[1] > 128 || +match[2] < 1 || +match[2] > 128) throw new Error('Use a size such as 16x16, up to 128x128.');
    const choice = $('new-palette').value;
    let palette, ramps;
    if (choice === 'current') { palette = project.palette; ramps = project.paletteLighting?.ramps ?? []; }
    else if (choice === 'custom') {
      palette = $('new-custom-palette').value.trim().split(/[\s,]+/).map(color => color.toLowerCase());
      if (!palette.length || palette.length > 64 || palette.some(color => !/^#[0-9a-f]{6}$/.test(color)) || new Set(palette).size !== palette.length)
        throw new Error('Enter 1–64 unique #RRGGBB colors, separated by commas or spaces.');
      ramps = [];
    } else { palette = STARTER_RAMPS[choice].colors; ramps = [palette.map((_, index) => index)]; }
    const incoming = createProject(+match[1], +match[2], { palette, ramps });
    checkpoint(); project = incoming; frameIndex = 0; layerId = project.layers[0].id; colorIndex = Math.min(1, palette.length - 1); viewScale = null; isolatedLayerId = null;
    stopPlay(); changed({ lists: true }); $('new-project-dialog').close(); status('New artwork created with your chosen palette.');
  } catch (error) { $('new-project-error').textContent = error.message; }
};
$('open-project').onclick = () => $('file-input').click();
$('file-input').onchange = async event => {
  const file = event.target.files?.[0]; if (!file) return;
  try {
    const incoming = validateProject(JSON.parse(await file.text()));
    checkpoint(); project = incoming; frameIndex = 0; layerId = project.layers.at(-1).id; colorIndex = 0; viewScale = null; isolatedLayerId = null;
    stopPlay(); changed({ lists: true }); status(`Opened ${file.name}`);
  } catch (error) { status(error.message, true); }
  event.target.value = '';
};

function slug() { return project.name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'sprite'; }
function downloadBlob(blob, filename) { const url = URL.createObjectURL(blob); const link = document.createElement('a'); link.href = url; link.download = filename; link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); }
function downloadCanvas(canvas, filename) { canvas.toBlob(blob => { if (blob) downloadBlob(blob, filename); }, 'image/png'); }
$('save-project').onclick = () => {
  try { validateProject(project); downloadBlob(new Blob([JSON.stringify(project, null, 2)], { type: 'application/json' }), `${slug()}.glimmercell.json`); status('Saved editable project JSON.'); }
  catch (error) { status(error.message, true); }
};
$('export-png').onclick = () => { downloadCanvas(imageCanvas(frameIndex, $('bake-light').checked), `${slug()}-frame-${frameIndex + 1}.png`); status('Exported transparent frame PNG.'); };
$('export-layer').onclick = () => { downloadCanvas(imageCanvas(frameIndex, false, layerId), `${slug()}-${project.layers.find(layer => layer.id === layerId).name.toLowerCase().replace(/[^a-z0-9]+/g, '-')}.png`); status('Exported isolated layer PNG.'); };
$('export-sheet').onclick = () => {
  const sheet = document.createElement('canvas'); sheet.width = project.width * project.frames.length; sheet.height = project.height;
  const ctx = sheet.getContext('2d');
  project.frames.forEach((_, index) => ctx.drawImage(imageCanvas(index, $('bake-light').checked), index * project.width, 0));
  downloadCanvas(sheet, `${slug()}-sheet.png`);
  downloadBlob(new Blob([JSON.stringify({ frameWidth: project.width, frameHeight: project.height, durations: project.frames.map(frame => frame.duration) }, null, 2)], { type: 'application/json' }), `${slug()}-sheet.json`);
  status('Exported sprite sheet and frame timing JSON.');
};

renderLists(); changed();
if (needsPaletteChoice) openNewProject();
