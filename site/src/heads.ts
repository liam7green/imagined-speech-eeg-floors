/*
 * 3D point-cloud heads (three.js).
 *
 * Geometry: 5,200 points sampled from the fsaverage scalp surface shipped with MNE-Python, and
 * electrode sites from each dataset's montage (Chisco: the 122 named channels in its EDF headers;
 * KaraOne: 64-channel Quik-Cap names; FEIS: the 14-channel consumer headset; Thinking Out Loud:
 * BioSemi 128; EEG-8: the paper's eight-channel subset), placed with MNE's standard positions and
 * snapped to the scalp. Built by a one-off script into src/data/head.json.
 *
 *  initHeroHead()   - the hero: one head that assembles, then shows each dataset's electrodes in turn
 *  initDatasetRow() - section 01: four heads, one per dataset, that merge into one as you scroll
 */
import * as THREE from "three";
import head from "./data/head.json";
import { reducedMotion } from "./util";

type MontageKey = "chisco" | "karaone" | "feis" | "tol" | "eeg8";
const H = head as { scalp: number[]; montages: Record<MontageKey, number[][]> };

export const DATASETS: Array<{ key: MontageKey; name: string; color: string; channels: string; detail: string }> = [
  { key: "chisco", name: "Chisco", color: "#a283f2", channels: "122 EEG channels", detail: "Chinese sentences, read then imagined" },
  { key: "karaone", name: "KaraOne", color: "#f472b6", channels: "64 EEG channels", detail: "Phonemic prompts and words" },
  { key: "feis", name: "FEIS", color: "#2fd3bb", channels: "14 channels, consumer headset", detail: "English phonemes" },
  { key: "tol", name: "Thinking Out Loud", color: "#5aa2ff", channels: "128 EEG channels", detail: "Spanish direction words" },
];

/* MRI frame (x right, y anterior, z superior) -> three.js (x right, y up, z toward the face) */
const toThree = (x: number, y: number, z: number) => new THREE.Vector3(x, z, y);

const SCALP = (() => {
  const s = H.scalp, n = s.length / 3, out = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const v = toThree(s[i * 3], s[i * 3 + 1], s[i * 3 + 2]);
    out[i * 3] = v.x; out[i * 3 + 1] = v.y; out[i * 3 + 2] = v.z;
  }
  return out;
})();

/* ---------- shaders ---------- */
const SCALP_VERT = /* glsl */ `
  attribute float aRand;
  attribute vec3 aStart;
  uniform float uSize, uPR, uTime, uAssemble, uDissolve, uRef;
  varying float vAlpha;
  void main() {
    float t = clamp((uAssemble - aRand * 0.55) / 0.45, 0.0, 1.0);
    t = t * t * (3.0 - 2.0 * t);
    vec3 dir = normalize(position + vec3(1e-4));
    vec3 p = mix(aStart, position, t);
    p += dir * 0.006 * sin(uTime * 1.1 + aRand * 60.0);
    float dz = smoothstep(aRand * 0.7, aRand * 0.7 + 0.3, uDissolve);
    p += dir * dz * (0.15 + 0.35 * aRand);
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    gl_Position = projectionMatrix * mv;
    gl_PointSize = uSize * uPR * (uRef / -mv.z);
    vec3 nv = normalize(normalMatrix * dir);
    vAlpha = mix(0.22, 0.95, smoothstep(-0.35, 0.65, nv.z)) * t * (1.0 - dz);
  }`;
const SCALP_FRAG = /* glsl */ `
  uniform vec3 uColor;
  uniform float uOpacity;
  varying float vAlpha;
  void main() {
    float d = length(gl_PointCoord - 0.5);
    if (d > 0.5) discard;
    float a = smoothstep(0.5, 0.1, d);
    gl_FragColor = vec4(uColor, a * vAlpha * uOpacity);
  }`;
const ELEC_VERT = /* glsl */ `
  attribute float aOrder;
  uniform float uSize, uPR, uReveal, uFade, uTime, uRef;
  varying float vAlpha;
  varying float vPop;
  void main() {
    float r = clamp((uReveal - aOrder * 0.65) / 0.35, 0.0, 1.0);
    float pop = r < 1.0 ? r * (1.0 + 0.6 * sin(r * 3.14159)) : 1.0;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * mv;
    gl_PointSize = uSize * uPR * (uRef / -mv.z) * pop;
    vec3 nv = normalize(normalMatrix * normalize(position));
    vAlpha = mix(0.12, 1.0, smoothstep(-0.25, 0.5, nv.z)) * step(0.001, r) * (1.0 - uFade);
    vPop = 0.85 + 0.15 * sin(uTime * 2.0 + aOrder * 20.0);
  }`;
const ELEC_FRAG = /* glsl */ `
  uniform vec3 uColor;
  varying float vAlpha;
  varying float vPop;
  void main() {
    float d = length(gl_PointCoord - 0.5);
    if (d > 0.5) discard;
    float core = smoothstep(0.2, 0.1, d);
    float halo = smoothstep(0.5, 0.18, d) * 0.28 * vPop;
    vec3 c = mix(uColor, vec3(1.0), core * 0.35);
    gl_FragColor = vec4(c, (core + halo) * vAlpha);
  }`;

interface HeadObj {
  group: THREE.Group;
  scalp: THREE.ShaderMaterial;
  elec: Partial<Record<MontageKey, THREE.ShaderMaterial>>;
}

function makeHead(montages: MontageKey[], colors: Partial<Record<MontageKey, string>>, pr: number, scalpSize: number, elecSize: number): HeadObj {
  const group = new THREE.Group();
  const n = SCALP.length / 3;
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(SCALP, 3));
  const rand = new Float32Array(n), start = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    rand[i] = Math.random();
    const th = Math.random() * Math.PI * 2, ph = Math.acos(2 * Math.random() - 1), r = 2.2 + Math.random() * 1.8;
    start[i * 3] = r * Math.sin(ph) * Math.cos(th); start[i * 3 + 1] = r * Math.cos(ph); start[i * 3 + 2] = r * Math.sin(ph) * Math.sin(th);
  }
  g.setAttribute("aRand", new THREE.BufferAttribute(rand, 1));
  g.setAttribute("aStart", new THREE.BufferAttribute(start, 3));
  const scalp = new THREE.ShaderMaterial({
    vertexShader: SCALP_VERT, fragmentShader: SCALP_FRAG, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { uRef: { value: 1 }, uSize: { value: scalpSize }, uPR: { value: pr }, uTime: { value: 0 }, uAssemble: { value: 1 }, uDissolve: { value: 0 }, uColor: { value: new THREE.Color("#b4c0d2") }, uOpacity: { value: 1.0 } },
  });
  group.add(new THREE.Points(g, scalp));
  const elec: HeadObj["elec"] = {};
  for (const key of montages) {
    const pts = H.montages[key];
    const pos = new Float32Array(pts.length * 3), order = new Float32Array(pts.length);
    pts.forEach((p, i) => {
      const v = toThree(p[0], p[1], p[2]);
      pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z;
    });
    // reveal front to back
    const zs = pts.map((p) => p[1]);
    const zmin = Math.min(...zs), zmax = Math.max(...zs);
    pts.forEach((p, i) => { order[i] = 1 - (p[1] - zmin) / (zmax - zmin + 1e-6); });
    const eg = new THREE.BufferGeometry();
    eg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    eg.setAttribute("aOrder", new THREE.BufferAttribute(order, 1));
    const m = new THREE.ShaderMaterial({
      vertexShader: ELEC_VERT, fragmentShader: ELEC_FRAG, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      uniforms: { uRef: { value: 1 }, uSize: { value: elecSize }, uPR: { value: pr }, uReveal: { value: 0 }, uFade: { value: 0 }, uTime: { value: 0 }, uColor: { value: new THREE.Color(colors[key] || "#ffffff") } },
    });
    group.add(new THREE.Points(eg, m));
    elec[key] = m;
  }
  return { group, scalp, elec };
}

function setRef(h: HeadObj, ref: number): void {
  h.scalp.uniforms.uRef.value = ref;
  for (const m of Object.values(h.elec)) if (m) m.uniforms.uRef.value = ref;
}

function makeRenderer(canvas: HTMLCanvasElement): THREE.WebGLRenderer | null {
  try {
    const r = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: true, powerPreference: "low-power" });
    r.setClearColor(0x000000, 0);
    return r;
  } catch {
    return null;
  }
}

const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (x: number) => { x = clamp(x); return x * x * (3 - 2 * x); };

function setCamera(cam: THREE.PerspectiveCamera, azDeg: number, elDeg: number, dist: number, target = new THREE.Vector3(0, 0.02, 0)) {
  const az = (azDeg * Math.PI) / 180, el = (elDeg * Math.PI) / 180;
  cam.position.set(target.x + dist * Math.sin(az) * Math.cos(el), target.y + dist * Math.sin(el), target.z + dist * Math.cos(az) * Math.cos(el));
  cam.lookAt(target);
}

/* ===================== hero ===================== */
export function initHeroHead(): void {
  const canvas = document.getElementById("hero-canvas") as HTMLCanvasElement | null;
  const cap = document.getElementById("hero-caption");
  if (!canvas) return;
  const renderer = makeRenderer(canvas);
  if (!renderer) { canvas.parentElement?.classList.add("no-gl"); return; }
  const pr = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(pr);
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(28, 1, 0.1, 50);
  const colors = Object.fromEntries(DATASETS.map((d) => [d.key, d.color])) as Record<MontageKey, string>;
  const order: MontageKey[] = ["tol", "chisco", "karaone", "feis"];
  const h = makeHead(order, colors, pr, 2.5, 12.5);
  setRef(h, 5.4);
  scene.add(h.group);

  const resize = () => {
    const r = canvas.getBoundingClientRect();
    renderer.setSize(r.width, r.height, false);
    cam.aspect = r.width / Math.max(1, r.height);
    cam.updateProjectionMatrix();
  };
  resize();
  new ResizeObserver(resize).observe(canvas);

  const pointer = { x: 0, y: 0, tx: 0, ty: 0 };
  window.addEventListener("pointermove", (e) => { pointer.tx = e.clientX / window.innerWidth - 0.5; pointer.ty = e.clientY / window.innerHeight - 0.5; });

  const ASSEMBLE = 2.2, SLOT = 3.6, REVEAL = 1.2, FADE = 0.6;
  const label = (k: MontageKey) => { const d = DATASETS.find((x) => x.key === k)!; return `${d.name} · ${d.channels}`; };
  let lastSlot = -1;
  const setCap = (txt: string, color: string) => {
    if (!cap) return;
    cap.classList.add("out");
    window.setTimeout(() => { cap.textContent = txt; cap.style.color = color; cap.classList.remove("out"); }, 300);
  };

  const frame = (t: number) => {
    h.scalp.uniforms.uTime.value = t;
    h.scalp.uniforms.uAssemble.value = smooth(t / ASSEMBLE) * 1.0;
    const tc = t - ASSEMBLE * 0.8;
    const slot = tc < 0 ? -1 : Math.floor(tc / SLOT);
    const local = tc - slot * SLOT;
    order.forEach((k, i) => {
      const m = h.elec[k]!;
      m.uniforms.uTime.value = t;
      const on = slot >= 0 && slot % order.length === i;
      m.uniforms.uReveal.value = on ? smooth(local / REVEAL) : 0;
      m.uniforms.uFade.value = on ? smooth((local - (SLOT - FADE)) / FADE) : 1;
    });
    if (slot !== lastSlot && slot >= 0) {
      const k = order[slot % order.length];
      setCap(label(k), colors[k]);
      lastSlot = slot;
    }
    pointer.x += (pointer.tx - pointer.x) * 0.04; pointer.y += (pointer.ty - pointer.y) * 0.04;
    const az = -58 + 20 * Math.sin((t * 2 * Math.PI) / 19) + pointer.x * 14;
    const el = 9 + 4 * Math.sin((t * 2 * Math.PI) / 23) - pointer.y * 8;
    setCamera(cam, az, el, 5.4);
    renderer.render(scene, cam);
  };

  if (reducedMotion()) {
    h.scalp.uniforms.uAssemble.value = 1;
    h.elec.tol!.uniforms.uReveal.value = 1; h.elec.tol!.uniforms.uFade.value = 0;
    order.slice(1).forEach((k) => (h.elec[k]!.uniforms.uFade.value = 1));
    if (cap) { cap.textContent = label("tol"); cap.style.color = colors.tol; }
    setCamera(cam, -58, 9, 5.4); renderer.render(scene, cam);
    new ResizeObserver(() => renderer.render(scene, cam)).observe(canvas);
    return;
  }
  runWhileVisible(canvas, frame);
}

/* ===================== section 01: four heads merge into one ===================== */
export function initDatasetRow(): void {
  const wrap = document.getElementById("datasets-merge");
  const canvas = document.getElementById("row-canvas") as HTMLCanvasElement | null;
  const caps = Array.from(document.querySelectorAll<HTMLElement>("#row-captions .rc"));
  const after = document.getElementById("merge-after");
  if (!wrap || !canvas) return;
  const renderer = makeRenderer(canvas);
  if (!renderer) { wrap.classList.add("no-gl"); return; }
  const pr = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(pr);
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(24, 1, 0.1, 80);
  const heads = DATASETS.map((d) => {
    const h = makeHead([d.key], { [d.key]: d.color }, pr, 1.7, 9);
    scene.add(h.group);
    return h;
  });
  let narrow = false, W = 1, Hh = 1, dist = 10;
  const slots: THREE.Vector3[] = [];
  const resize = () => {
    const r = canvas.getBoundingClientRect();
    W = r.width; Hh = r.height;
    renderer.setSize(W, Hh, false);
    cam.aspect = W / Math.max(1, Hh);
    narrow = W < 720;
    slots.length = 0;
    if (narrow) {
      [[-1.2, 1.95], [1.2, 1.95], [-1.2, -0.85], [1.2, -0.85]].forEach(([x, y]) => slots.push(new THREE.Vector3(x, y, 0)));
    } else {
      [-3.9, -1.3, 1.3, 3.9].forEach((x) => slots.push(new THREE.Vector3(x, 0.35, 0)));
    }
    const vfov = (cam.fov * Math.PI) / 180;
    const needW = narrow ? 5.2 : 10.6, needH = narrow ? 7.6 : 3.4;
    const dW = needW / 2 / (Math.tan(vfov / 2) * cam.aspect), dH = needH / 2 / Math.tan(vfov / 2);
    dist = Math.max(dW, dH);
    cam.updateProjectionMatrix();
  };
  resize();
  new ResizeObserver(resize).observe(canvas);

  const progress = () => {
    const r = wrap.getBoundingClientRect();
    const span = r.height - window.innerHeight;
    return clamp(-r.top / Math.max(1, span));
  };

  const project = (v: THREE.Vector3) => {
    const p = v.clone().project(cam);
    return { x: (p.x * 0.5 + 0.5) * W, y: (-p.y * 0.5 + 0.5) * Hh };
  };

  const frame = (t: number) => {
    const p = reducedMotion() ? 0.3 : progress();
    const appear = smooth(p / 0.12);
    const merge = smooth((p - 0.45) / 0.33);
    setCamera(cam, 0, 4, dist, new THREE.Vector3(0, 0.1, 0));
    heads.forEach((h, i) => {
      const s = slots[i];
      const target = new THREE.Vector3(0, narrow ? 0.55 : 0.6, 0);
      h.group.position.lerpVectors(s, target, merge);
      const sc = 1 + merge * (narrow ? 0.75 : 0.45);
      h.group.scale.setScalar(sc);
      setRef(h, dist * sc);
      h.group.rotation.y = (-0.95 + 0.25 * Math.sin(t * 0.35 + i * 0.8) + p * 0.6) * (1 - merge) + merge * (-0.75 + 0.3 * Math.sin(t * 0.3));
      h.group.rotation.x = 0.12;
      h.scalp.uniforms.uTime.value = t;
      h.scalp.uniforms.uAssemble.value = appear * (1 + i * 0.0);
      // when merged, four overlaid heads would quadruple brightness: keep one at full, fade the rest
      h.scalp.uniforms.uOpacity.value = i === 3 ? 1 : 1 - merge;
      const m = h.elec[DATASETS[i].key]!;
      m.uniforms.uTime.value = t;
      m.uniforms.uReveal.value = smooth((p - 0.06 - i * 0.03) / 0.16);
      m.uniforms.uFade.value = merge;
    });
    renderer.render(scene, cam);
    // captions follow their heads, then fade as the heads merge
    caps.forEach((c, i) => {
      const below = heads[i].group.position.clone().add(new THREE.Vector3(0, -1.05 * heads[i].group.scale.x, 0));
      const q = project(below);
      c.style.transform = `translate(${q.x}px, ${q.y}px) translate(-50%, 0)`;
      c.style.opacity = String(appear * (1 - smooth(merge * 2.2)));
    });
    if (after) after.style.opacity = String(smooth((p - 0.72) / 0.14));
    if (after) after.style.transform = `translateY(${(1 - smooth((p - 0.72) / 0.14)) * 16}px)`;
  };
  runWhileVisible(canvas, frame);
}

/* render loop that pauses off-screen and in hidden tabs */
function runWhileVisible(canvas: HTMLCanvasElement, frame: (t: number) => void): void {
  let raf = 0, running = false, t0 = performance.now(), paused = 0, pauseAt = 0;
  const loop = (now: number) => { frame((now - t0 - paused) / 1000); raf = requestAnimationFrame(loop); };
  const start = () => { if (running) return; running = true; if (pauseAt) paused += performance.now() - pauseAt; raf = requestAnimationFrame(loop); };
  const stop = () => { if (!running) return; running = false; pauseAt = performance.now(); cancelAnimationFrame(raf); };
  let onscreen = false;
  new IntersectionObserver((es) => { for (const e of es) { onscreen = e.isIntersecting; (onscreen && !document.hidden ? start : stop)(); } }).observe(canvas);
  document.addEventListener("visibilitychange", () => (document.hidden || !onscreen ? stop() : start()));
  frame(0);
}
