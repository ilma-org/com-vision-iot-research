"use strict";
// Writes slots.json and labels.csv in the format read by src/vision/slots/crops.py.

const $ = (id) => document.getElementById(id);
const canvas = $("canvas");
const ctx = canvas.getContext("2d");

let files = [];    // frame images; the position in this list is the frame number
let frame = 0;
let image = null;  // bitmap of the current frame
let size = null;   // [width, height]
let slots = [];    // {roi: [x0, y0, x1, y1], polygon}; the position in this list is the slot id
let changes = [];  // per slot: Map(frame -> 0 or 1). A state holds until the next entry.
let drag = null;   // {from, to} while drawing a box
let pan = null;    // {at, moved, slot} while the pointer is down to pan or to click a box
let request = 0;
let tool = "draw";
let spaceHeld = false;
const thumbs = new Map();  // frame -> filmstrip button
const view = { scale: 1, x: 0, y: 0, fit: true };  // image pixel * scale + (x, y) = viewer pixel
const unsaved = { slots: false, labels: false };

const HINTS = {
  draw: "Drag to draw one box per slot.",
  erase: "Click a box to delete the slot.",
  status: "Click a box to switch empty or occupied. Drag to pan.",
};
const COLORS = ["#a9d8ff", "#ff8a3c"];  // empty, occupied
const THUMB = 142;  // filmstrip thumbnail width plus gap, in CSS pixels

const say = (text) => { $("status").textContent = text; };
const labeled = () => changes.some((c) => c.size);
const clamp = (v, min, max) => Math.min(Math.max(v, min), max);
const el = (tag, props, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
};

// ---- labels ----

function stateAt(slot, f) {
  let latest = -1, value = 0;
  for (const [at, v] of changes[slot]) {
    if (at <= f && at > latest) { latest = at; value = v; }
  }
  return value;
}

function toggle(slot) {
  const value = 1 - stateAt(slot, frame);
  if (value === stateAt(slot, frame - 1)) changes[slot].delete(frame);
  else changes[slot].set(frame, value);
  unsaved.labels = true;
}

// Every real state change as [frame, slot, state], in frame order.
function history() {
  const rows = [];
  changes.forEach((map, slot) => {
    let last = 0;
    for (const [at, value] of [...map].sort((a, b) => a[0] - b[0])) {
      if (value !== last) rows.push([at, slot, value]);
      last = value;
    }
  });
  return rows.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
}

function jumpChange(direction) {
  const frames = history().map(([at]) => at);
  const target = direction > 0 ? frames.find((f) => f > frame) : frames.findLast((f) => f < frame);
  if (target !== undefined) show(target);
}

function removeSlot(i) {
  if (i < 0 || (changes[i].size && !confirm(`Delete slot ${i} and its labels?`))) return;
  slots.splice(i, 1);
  changes.splice(i, 1);
  unsaved.slots = true;
  unsaved.labels = labeled();
  render();
}

// ---- frames ----

async function loadFrames(list) {
  const picked = [...list]
    .filter((f) => /\.(jpe?g|png)$/i.test(f.name))
    .sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
  if (!picked.length) return;
  if (labeled() && !confirm("Loading new frames clears the labels. Continue?")) return;
  const first = await createImageBitmap(picked[0]);
  // Slots stay for another clip of the same camera. A new frame size means new slots.
  if (size && (first.width !== size[0] || first.height !== size[1])) slots = [];
  for (const thumb of thumbs.values()) URL.revokeObjectURL(thumb.firstChild.src);
  thumbs.clear();
  files = picked;
  size = [first.width, first.height];
  changes = slots.map(() => new Map());
  unsaved.labels = false;
  view.fit = true;
  $("track").style.width = `${files.length * THUMB}px`;
  $("track").replaceChildren();
  $("strip").scrollLeft = 0;
  say(HINTS[tool]);
  await show(0);
}

async function show(f) {
  if (!files.length) return;
  frame = clamp(f, 0, files.length - 1);
  const mine = ++request;
  const bitmap = await createImageBitmap(files[frame]);
  if (mine !== request) return;  // a newer frame was asked for
  image = bitmap;
  revealFrame();
  render();
  if (bitmap.width !== size[0] || bitmap.height !== size[1]) {
    say(`${files[frame].name} is ${bitmap.width}x${bitmap.height}, expected ${size[0]}x${size[1]}.`);
  }
}

// ---- zoom ----

const fitScale = () => Math.min(canvas.clientWidth / size[0], canvas.clientHeight / size[1]);

// Keep the image over the middle of the viewer, so it cannot be panned out of sight.
function clampView() {
  view.x = clamp(view.x, canvas.clientWidth / 2 - size[0] * view.scale, canvas.clientWidth / 2);
  view.y = clamp(view.y, canvas.clientHeight / 2 - size[1] * view.scale, canvas.clientHeight / 2);
}

// (cx, cy) is the viewer point that stays in place.
function zoomTo(scale, cx = canvas.clientWidth / 2, cy = canvas.clientHeight / 2) {
  if (!image) return;
  const next = clamp(scale, fitScale() / 2, 16);
  view.x = cx - (cx - view.x) * next / view.scale;
  view.y = cy - (cy - view.y) * next / view.scale;
  view.scale = next;
  view.fit = false;
  clampView();
  draw();
}

function fit() {
  view.fit = true;
  draw();
}

// ---- drawing ----

function box({ from, to }) {
  return [
    Math.floor(Math.min(from[0], to[0])), Math.floor(Math.min(from[1], to[1])),
    Math.ceil(Math.max(from[0], to[0])), Math.ceil(Math.max(from[1], to[1])),
  ];
}

function draw() {
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.round(canvas.clientWidth * dpr);  // also clears the canvas
  canvas.height = Math.round(canvas.clientHeight * dpr);
  if (!image) return;
  if (view.fit) {
    view.scale = fitScale();
    view.x = (canvas.clientWidth - size[0] * view.scale) / 2;
    view.y = (canvas.clientHeight - size[1] * view.scale) / 2;
  }
  $("zoom").textContent = `${Math.round(view.scale * 100)}%`;
  ctx.setTransform(dpr * view.scale, 0, 0, dpr * view.scale, dpr * view.x, dpr * view.y);
  ctx.imageSmoothingEnabled = view.scale < 2;
  ctx.drawImage(image, 0, 0);

  const px = 1 / view.scale;  // one screen pixel in image pixels
  const opacity = $("opacity").value / 100;
  ctx.lineWidth = $("border").value * px;
  ctx.font = `600 ${11 * px}px system-ui, sans-serif`;
  ctx.textBaseline = "middle";
  slots.forEach(({ roi: [x0, y0, x1, y1] }, i) => {
    const occupied = stateAt(i, frame);
    if (occupied) {
      ctx.fillStyle = `rgba(255, 138, 60, ${opacity})`;
      ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
    }
    ctx.strokeStyle = COLORS[occupied];
    ctx.strokeRect(x0, y0, x1 - x0, y1 - y0);
    if (!$("show-labels").checked) return;
    let text = occupied ? `${i} occupied` : `${i}`;
    if (ctx.measureText(text).width + 8 * px > x1 - x0) text = `${i}`;  // narrow box: no overlap with the next tag
    const height = 15 * px;
    const top = y0 >= height ? y0 - height : y0;
    ctx.fillStyle = COLORS[occupied];
    ctx.fillRect(x0, top, ctx.measureText(text).width + 8 * px, height);
    ctx.fillStyle = "#101010";
    ctx.fillText(text, x0 + 4 * px, top + height / 2);
  });
  if (drag) {
    const [x0, y0, x1, y1] = box(drag);
    ctx.strokeStyle = "#fff";
    ctx.strokeRect(x0, y0, x1 - x0, y1 - y0);
  }
}

// ---- side panel and filmstrip ----

function renderSidebar() {
  const counter = files.length ? `${frame + 1} / ${files.length}` : "0 / 0";
  $("name").textContent = files.length ? files[frame].name : "No frames";
  $("counter").textContent = $("position").textContent = counter;

  const rows = history();
  const list = $("history");
  list.replaceChildren(...rows.map(([at, slot, value]) => el("button",
    { type: "button", className: at === frame ? "current" : "", onclick: () => show(at) },
    el("span", { textContent: `frame ${at}` }),
    el("span", { textContent: `slot ${slot} ${value ? "occupied" : "empty"}` }),
  )));
  // Scroll to the latest change at or before this frame.
  const latest = rows.findLastIndex(([at]) => at <= frame);
  if (latest >= 0) list.scrollTop = list.children[latest].offsetTop - list.clientHeight / 2;

  $("slots").replaceChildren(...slots.map((_, i) => {
    const occupied = stateAt(i, frame);
    const row = el("div", { className: "slot" },
      el("i"),
      el("span", { textContent: `Slot ${i}` }),
      el("button", {
        type: "button", className: "state", textContent: occupied ? "occupied" : "empty",
        onclick: () => { if (image) { toggle(i); render(); } },
      }),
      el("button", {
        type: "button", className: "remove", textContent: "×", ariaLabel: `Delete slot ${i}`,
        onclick: () => removeSlot(i),
      }),
    );
    row.style.setProperty("--state", COLORS[occupied]);
    return row;
  }));
}

function thumbFor(i) {
  if (!thumbs.has(i)) {
    thumbs.set(i, el("button", { type: "button", className: "thumb", onclick: () => show(i) },
      el("img", { src: URL.createObjectURL(files[i]), alt: "" }),
      el("span", { textContent: files[i].name }),
    ));
  }
  return thumbs.get(i);
}

// Only the thumbnails in view are in the page, so long clips stay fast.
function renderStrip() {
  if (!files.length) return;
  const { scrollLeft, clientWidth } = $("strip");
  const start = Math.floor(scrollLeft / THUMB);
  const end = Math.min(files.length, Math.ceil((scrollLeft + clientWidth) / THUMB));
  const changed = new Set(history().map(([at]) => at));
  $("track").replaceChildren(...Array.from({ length: end - start }, (_, n) => {
    const thumb = thumbFor(start + n);
    thumb.style.left = `${(start + n) * THUMB}px`;
    thumb.classList.toggle("current", start + n === frame);
    thumb.classList.toggle("changed", changed.has(start + n));
    return thumb;
  }));
}

// Scroll the filmstrip only when the current frame is out of view.
function revealFrame() {
  const strip = $("strip");
  const left = frame * THUMB;
  if (left < strip.scrollLeft || left + THUMB > strip.scrollLeft + strip.clientWidth) {
    strip.scrollLeft = left - (strip.clientWidth - THUMB) / 2;
  }
}

function render() {
  draw();
  renderSidebar();
  renderStrip();
}

// ---- pointer ----

function local(event) {
  const r = canvas.getBoundingClientRect();
  return [event.clientX - r.left, event.clientY - r.top];
}
const toImage = ([x, y]) => [(x - view.x) / view.scale, (y - view.y) / view.scale];
const inImage = ([x, y]) => [clamp(x, 0, size[0]), clamp(y, 0, size[1])];

// Boxes can overlap, so take the one with the nearest centre.
function slotAt([x, y]) {
  let best = -1, bestDistance = Infinity;
  slots.forEach(({ roi: [x0, y0, x1, y1] }, i) => {
    if (x < x0 || x > x1 || y < y0 || y > y1) return;
    const distance = Math.hypot(x - (x0 + x1) / 2, y - (y0 + y1) / 2);
    if (distance < bestDistance) { best = i; bestDistance = distance; }
  });
  return best;
}

canvas.addEventListener("pointerdown", (event) => {
  if (!image || event.button > 1) return;
  event.preventDefault();  // no middle-click autoscroll
  const at = local(event);
  const p = toImage(at);
  const panning = event.button === 1 || spaceHeld;
  if (!panning && tool === "erase") return removeSlot(slotAt(p));
  canvas.setPointerCapture(event.pointerId);
  if (panning || tool === "status") {
    pan = { at, moved: false, slot: panning ? -1 : slotAt(p) };
  } else {
    drag = { from: inImage(p), to: inImage(p) };
  }
});

canvas.addEventListener("pointermove", (event) => {
  if (pan) {
    const at = local(event);
    const dx = at[0] - pan.at[0], dy = at[1] - pan.at[1];
    if (!pan.moved && Math.hypot(dx, dy) < 4) return;  // still a click
    pan.moved = true;
    pan.at = at;
    view.fit = false;
    view.x += dx;
    view.y += dy;
    clampView();
    draw();
  } else if (drag) {
    drag.to = inImage(toImage(local(event)));
    draw();
  }
});

canvas.addEventListener("pointerup", (event) => {
  if (pan) {
    const { moved, slot } = pan;
    pan = null;
    if (!moved && slot >= 0) { toggle(slot); render(); }
    return;
  }
  if (!drag) return;
  drag.to = inImage(toImage(local(event)));
  const [x0, y0, x1, y1] = box(drag);
  drag = null;
  if (x1 - x0 >= 5 && y1 - y0 >= 5) {  // ignore stray clicks
    slots.push({ roi: [x0, y0, x1, y1], polygon: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]] });
    changes.push(new Map());
    unsaved.slots = true;
    unsaved.labels = labeled();
  }
  render();
});

canvas.addEventListener("pointercancel", () => { drag = pan = null; draw(); });

canvas.addEventListener("contextmenu", (event) => {
  event.preventDefault();
  if (image && tool === "draw") removeSlot(slotAt(toImage(local(event))));
});

canvas.addEventListener("wheel", (event) => {
  event.preventDefault();
  const delta = event.deltaY * (event.deltaMode === 1 ? 33 : 1);  // Firefox may count lines
  zoomTo(view.scale * Math.exp(-delta * 0.0015), ...local(event));
}, { passive: false });

// ---- import and export ----

function slotsJson() {
  return JSON.stringify({
    image_size: size,
    slots: slots.map(({ roi, polygon }, id) => ({ id, roi, polygon })),
  });
}

// One row per frame and slot: calibrate.py needs every frame of the clip.
function labelsCsv() {
  const rows = ["frame,slot,occupied"];
  const now = slots.map(() => 0);
  for (let f = 0; f < files.length; f++) {
    for (let s = 0; s < slots.length; s++) {
      if (changes[s].has(f)) now[s] = changes[s].get(f);
      rows.push(`${f},${s},${now[s]}`);
    }
  }
  return rows.join("\r\n") + "\r\n";
}

function download(name, text) {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([text]));
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

async function importSlots(file) {
  const data = JSON.parse(await file.text());
  if (data.image_size[0] !== size[0] || data.image_size[1] !== size[1]) {
    throw new Error(`slots.json is for ${data.image_size.join("x")} frames, loaded ${size.join("x")}.`);
  }
  if (labeled() && !confirm("Loading slots.json clears the labels. Continue?")) return;
  slots = data.slots.map(({ roi, polygon }) => ({ roi, polygon }));
  changes = slots.map(() => new Map());
  unsaved.slots = unsaved.labels = false;
  say(`Loaded ${slots.length} slots.`);
}

async function importLabels(file) {
  if (!slots.length) throw new Error("Draw or load the slots first.");
  const [header, ...lines] = (await file.text()).trim().split(/\r?\n/);
  if (header !== "frame,slot,occupied") throw new Error("labels.csv must start with frame,slot,occupied.");
  const values = slots.map(() => []);
  let count = 0;
  for (const line of lines) {
    const [f, s, occupied] = line.split(",").map(Number);
    if (!values[s]) throw new Error(`labels.csv names slot ${s}, but there are ${slots.length} slots.`);
    values[s][f] = occupied;
    count = Math.max(count, f + 1);
  }
  if (count !== files.length) throw new Error(`labels.csv has ${count} frames, loaded ${files.length}.`);
  if (labeled() && !confirm("Replace the current labels?")) return;
  changes = values.map((row) => {
    const map = new Map();
    for (let f = 0, last = 0; f < count; f++) {
      const v = row[f] || 0;
      if (v !== last) map.set(f, v);
      last = v;
    }
    return map;
  });
  unsaved.labels = false;
  say("Loaded labels.");
}

function onFile(id, load) {
  $(id).addEventListener("change", async (event) => {
    const input = event.target;
    try {
      if (!files.length) throw new Error("Open the frame images first.");
      if (input.files[0]) await load(input.files[0]);
      render();
    } catch (error) {
      say(error.message);
    }
    input.value = "";
  });
}

$("frames").addEventListener("change", async (event) => {
  try {
    await loadFrames(event.target.files);
  } catch (error) {
    say(error.message);
  }
  event.target.value = "";
});
onFile("import-slots", importSlots);
onFile("import-labels", importLabels);

$("export-slots").addEventListener("click", () => {
  if (!slots.length) return say("Draw at least one slot first.");
  download("slots.json", slotsJson());
  unsaved.slots = false;
});

$("export-labels").addEventListener("click", () => {
  if (!files.length || !slots.length) return say("Open frames and draw slots first.");
  if (!labeled() && !confirm("Every slot is empty in every frame. Download anyway?")) return;
  download("labels.csv", labelsCsv());
  unsaved.labels = false;
});

// ---- controls ----

function setTool(name) {
  tool = name;
  drag = pan = null;
  for (const button of document.querySelectorAll("[data-tool]")) {
    button.ariaPressed = button.dataset.tool === name;
  }
  canvas.style.cursor = { draw: "crosshair", erase: "not-allowed", status: "pointer" }[name];
  say(HINTS[name]);
  draw();
}

function showLabels(on) {
  $("show-labels").checked = on;
  draw();
}

for (const button of document.querySelectorAll("[data-tool]")) {
  button.addEventListener("click", () => setTool(button.dataset.tool));
}
for (const button of document.querySelectorAll("[data-open]")) {
  button.addEventListener("click", () => $(button.dataset.open).click());
}
for (const button of document.querySelectorAll("[data-go]")) {
  const go = button.dataset.go;
  button.addEventListener("click", () => {
    show(go === "first" ? 0 : go === "last" ? files.length - 1 : frame + Number(go));
  });
}
$("strip").addEventListener("scroll", renderStrip);
$("strip").addEventListener("wheel", (event) => {
  if (Math.abs(event.deltaX) >= Math.abs(event.deltaY)) return;  // already a sideways scroll
  event.preventDefault();
  $("strip").scrollLeft += event.deltaY * (event.deltaMode === 1 ? 33 : 1);
}, { passive: false });
$("zoom-in").addEventListener("click", () => zoomTo(view.scale * 1.25));
$("zoom-out").addEventListener("click", () => zoomTo(view.scale / 1.25));
$("zoom-fit").addEventListener("click", fit);
$("zoom-full").addEventListener("click", () => zoomTo(1));
$("help-button").addEventListener("click", () => $("help").showModal());
$("show-labels").addEventListener("change", draw);
for (const id of ["border", "opacity"]) {
  $(id).addEventListener("input", () => {
    $("border-value").textContent = `${$("border").value}px`;
    $("opacity-value").textContent = `${$("opacity").value}%`;
    draw();
  });
}
$("clear").addEventListener("click", () => {
  if (!slots.length || !confirm("Delete all slots and their labels?")) return;
  slots = [];
  changes = [];
  unsaved.slots = true;
  unsaved.labels = false;
  render();
});

// A mouse click leaves no focus behind, so Space pans instead of pressing the last button again.
document.addEventListener("click", (event) => {
  if (event.detail > 0 && !$("help").open) event.target.closest("button, input")?.blur();
});

document.addEventListener("keydown", (event) => {
  if (event.ctrlKey || event.metaKey || event.altKey || $("help").open) return;
  const key = event.key.length === 1 ? event.key.toLowerCase() : event.key;
  // Sliders in the side panel keep their own arrow, Home and End keys.
  if (event.target.matches("aside input[type=range]") && /^(Arrow|Home|End)/.test(key)) return;
  if (key === " ") {
    if (event.target.matches("button, input[type=checkbox]")) return;  // keyboard user pressing it
    event.preventDefault();
    spaceHeld = true;
    return;
  }
  if (/^[0-9]$/.test(key)) {
    if (image && Number(key) < slots.length) { toggle(Number(key)); render(); }
    return;
  }
  const step = event.shiftKey ? 10 : 1;
  const action = {
    ArrowLeft: () => show(frame - step),
    ArrowRight: () => show(frame + step),
    Home: () => show(0),
    End: () => show(files.length - 1),
    "[": () => jumpChange(-1),
    "]": () => jumpChange(1),
    d: () => setTool("draw"),
    e: () => setTool("erase"),
    s: () => setTool("status"),
    "+": () => zoomTo(view.scale * 1.25),
    "=": () => zoomTo(view.scale * 1.25),
    "-": () => zoomTo(view.scale / 1.25),
    f: fit,
    z: () => zoomTo(1),
    h: () => showLabels(!$("show-labels").checked),
    "?": () => $("help").showModal(),
  }[key];
  if (!action) return;
  event.preventDefault();  // otherwise a focused filmstrip or slider scrolls too
  action();
});

document.addEventListener("keyup", (event) => {
  if (event.key !== " " || !spaceHeld) return;
  event.preventDefault();
  spaceHeld = false;
});
window.addEventListener("blur", () => { spaceHeld = false; });

new ResizeObserver(draw).observe(canvas);
new ResizeObserver(renderStrip).observe($("strip"));

window.addEventListener("beforeunload", (event) => {
  if (unsaved.slots || unsaved.labels) event.preventDefault();
});
