/*
 * Section 02: sticky scrollytelling timeline of one Chisco trial.
 * Event times are from the released stimulus program; the trace is the measured
 * global field power of the trial-averaged epochs (experiments/p0_step4_chisco/results/nested_gfp.csv),
 * binned to 40 ms and scaled to each participant's maximum.
 */
import gfpData from "./data/chisco_gfp.json";
import { svg, showTip, hideTip, reducedMotion } from "./util";

type Sub = "sub-01" | "sub-02" | "sub-03";
const GFP = gfpData as Record<Sub, { t: number[]; v: number[]; n: number }>;

const W = 720, T0 = -5.6, T1 = 8.6, XL = 70, XR = 706;
const x = (t: number) => XL + ((t - T0) / (T1 - T0)) * (XR - XL);
const LANE1 = 46, LANE2 = 128, LANE_H = 36;
const G_TOP = 200, G_BOT = 340;
const gy = (v: number) => G_BOT - v * (G_BOT - G_TOP);

export function initTimeline(): void {
  const root = document.getElementById("timeline") as SVGSVGElement | null;
  if (!root) return;

  const defs = svg("defs", {}, root);
  const pat = svg("pattern", { id: "hatch", width: 7, height: 7, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" }, defs);
  svg("rect", { width: 7, height: 7, fill: "rgba(231,102,36,0.10)" }, pat);
  svg("line", { x1: 0, y1: 0, x2: 0, y2: 7, stroke: "rgba(231,102,36,0.55)", "stroke-width": 2.2 }, pat);

  /* axis */
  const axis = svg("g", {}, root);
  for (let s = -5; s <= 8; s++) {
    svg("line", { x1: x(s), x2: x(s), y1: 360, y2: 365, class: "base" }, axis);
    if (s % 1 === 0) svg("text", { x: x(s), y: 381, "text-anchor": "middle", class: "t-small" }, axis, s === 0 ? "0" : `${s > 0 ? "+" : "−"}${Math.abs(s)}`);
  }
  svg("line", { x1: XL, x2: XR, y1: 360, y2: 360, class: "base" }, axis);
  svg("text", { x: XR, y: 397, "text-anchor": "end", class: "t-small" }, axis, "seconds from the recorded trigger");

  /* trigger line */
  const trig = svg("g", {}, root);
  svg("line", { x1: x(0), x2: x(0), y1: 22, y2: 360, stroke: "#fff", "stroke-width": 1.5 }, trig);
  svg("rect", { x: x(0) - 30, y: 6, width: 60, height: 20, rx: 10, fill: "#fff" }, trig);
  svg("text", { x: x(0), y: 20, "text-anchor": "middle", style: "fill:#000;font-weight:600;font-size:11.5px" }, trig, "Trigger");

  /* lane 1: published description */
  const l1 = svg("g", { class: "layer" }, root);
  svg("text", { x: XL, y: LANE1 - 10, class: "t-soft t-small lbl" }, l1, "PUBLISHED DESCRIPTION  ·  trigger = sentence onset");
  const box = (g: SVGGElement, t0: number, t1: number, y: number, fill: string, stroke: string, label: string, ink = "t-ink") => {
    const r = svg("rect", { x: x(t0), y, width: x(t1) - x(t0), height: LANE_H, rx: 7, fill, stroke, "stroke-width": 1.2, class: "lane-box" }, g);
    svg("text", { x: (x(t0) + x(t1)) / 2, y: y + LANE_H / 2 + 4.5, "text-anchor": "middle", class: ink }, g, label);
    return r;
  };
  box(l1, 0, 5, LANE1, "rgba(51,140,237,0.16)", "rgba(51,140,237,0.6)", "Reading  0–5 s");
  box(l1, 5, 8.3, LANE1, "rgba(51,140,237,0.42)", "#338ced", "“Imagery”  5–8.3 s");

  /* lane 2: stimulus program */
  const l2 = svg("g", { class: "layer" }, root);
  svg("text", { x: XL, y: LANE2 - 10, class: "t-soft t-small lbl" }, l2, "RELEASED STIMULUS PROGRAM  ·  trigger = sentence offset");
  box(l2, -5, 0, LANE2, "rgba(255,255,255,0.10)", "rgba(255,255,255,0.35)", "Sentence on screen");
  box(l2, 0, 3.3, LANE2, "rgba(0,168,136,0.25)", "#00a888", "Recall");
  box(l2, 3.3, 5.08, LANE2, "rgba(255,255,255,0.05)", "rgba(255,255,255,0.25)", "Fixation", "t-soft");
  box(l2, 5.08, T1 - 0.02, LANE2, "rgba(255,255,255,0.10)", "rgba(255,255,255,0.35)", "Next sentence");

  /* overlap of published imagery with the next sentence */
  const ov = svg("g", { class: "layer" }, root);
  svg("rect", { x: x(5.08), y: LANE1 - 4, width: x(8.3) - x(5.08), height: LANE2 + LANE_H - LANE1 + 8, rx: 9, fill: "url(#hatch)", stroke: "#e76624", "stroke-width": 1.5 }, ov);
  const ovLab = svg("g", {}, ov);
  svg("rect", { x: x(5.08) - 6, y: LANE1 + LANE_H + 8, width: x(8.3) - x(5.08) + 12, height: 34, rx: 8, fill: "#0c0e12" }, ovLab);
  svg("text", { x: (x(5.08) + x(8.3)) / 2, y: LANE1 + LANE_H + 22, "text-anchor": "middle", class: "t-ink t-small" }, ovLab, "3.2 s of the next sentence");
  svg("text", { x: (x(5.08) + x(8.3)) / 2, y: LANE1 + LANE_H + 36, "text-anchor": "middle", class: "t-small" }, ovLab, "inside “imagery”");

  /* GFP layer */
  const gl = svg("g", { class: "layer" }, root);
  svg("text", { x: XL, y: G_TOP - 12, class: "t-soft t-small lbl" }, gl, "MEASURED VISUAL RESPONSES  ·  global field power, all trials averaged");
  svg("line", { x1: XL, x2: XR, y1: G_BOT, y2: G_BOT, class: "grid" }, gl);
  const ev = [
    { t: -5, lab: "sentence on" }, { t: 3.3, lab: "fixation" }, { t: 5.08, lab: "next sentence" },
  ];
  for (const e of ev) {
    svg("line", { x1: x(e.t), x2: x(e.t), y1: G_TOP - 2, y2: G_BOT, stroke: "rgba(255,255,255,0.35)", "stroke-dasharray": "3 4" }, gl);
  }
  svg("line", { x1: x(8.3), x2: x(8.3), y1: G_TOP - 2, y2: G_BOT, stroke: "#e76624", "stroke-width": 1.6, "stroke-dasharray": "1.5 4", "stroke-linecap": "round" }, gl);
  svg("text", { x: x(8.3) - 6, y: G_TOP + 14, "text-anchor": "end", class: "t-small", style: "fill:#f08a52" }, gl, "+8.3 s: expected if");
  svg("text", { x: x(8.3) - 6, y: G_TOP + 28, "text-anchor": "end", class: "t-small", style: "fill:#f08a52" }, gl, "trigger = onset");
  svg("text", { x: x(3.3) + 4, y: G_BOT + 14, class: "t-small" }, gl, "+3.3");
  const area = svg("path", { fill: "rgba(0,168,136,0.12)" }, gl);
  const path = svg("path", { fill: "none", stroke: "#2fd1ac", "stroke-width": 2, "stroke-linejoin": "round", class: "gfp-path" }, gl);
  const nLab = svg("text", { x: XR, y: G_BOT + 14, "text-anchor": "end", class: "t-small" }, gl);
  const hit = svg("rect", { x: XL, y: G_TOP, width: XR - XL, height: G_BOT - G_TOP, class: "hit" }, gl);

  let sub: Sub = "sub-01";
  let shown = false;
  const build = () => {
    const d = GFP[sub];
    let p = "";
    d.t.forEach((t, i) => { p += `${i ? "L" : "M"}${x(t).toFixed(1)},${gy(d.v[i]).toFixed(1)}`; });
    path.setAttribute("d", p);
    area.setAttribute("d", `${p}L${x(d.t[d.t.length - 1]).toFixed(1)},${G_BOT}L${x(d.t[0]).toFixed(1)},${G_BOT}Z`);
    nLab.textContent = `${d.n.toLocaleString("en-US")} trials · ${sub.replace("sub-0", "S")}`;
    const len = path.getTotalLength();
    path.style.strokeDasharray = `${len}`;
    if (reducedMotion()) { path.style.strokeDashoffset = "0"; return; }
    path.style.transition = "none";
    path.style.strokeDashoffset = `${len}`;
    void path.getBoundingClientRect();
    path.style.transition = "";
    if (shown) requestAnimationFrame(() => { path.style.strokeDashoffset = "0"; });
  };
  build();
  hit.addEventListener("pointermove", (e) => {
    const r = root.getBoundingClientRect();
    const sx = ((e.clientX - r.left) / r.width) * W;
    const t = T0 + ((sx - XL) / (XR - XL)) * (T1 - T0);
    const d = GFP[sub];
    let best = 0;
    for (let i = 0; i < d.t.length; i++) if (Math.abs(d.t[i] - t) < Math.abs(d.t[best] - t)) best = i;
    showTip(e, `<b>${d.t[best] >= 0 ? "+" : "−"}${Math.abs(d.t[best]).toFixed(2)} s</b>Field power ${(d.v[best] * 100).toFixed(0)}% of this participant's peak`);
  });
  hit.addEventListener("pointerleave", hideTip);

  /* participant toggle */
  const seg = document.getElementById("tl-subject");
  seg?.querySelectorAll("button").forEach((b) => {
    b.addEventListener("click", () => {
      sub = b.dataset.sub as Sub;
      seg.querySelectorAll("button").forEach((o) => o.setAttribute("aria-pressed", String(o === b)));
      build();
    });
  });

  /* step states */
  const layers = { l2, ov, gl };
  const setStep = (s: number) => {
    layers.l2.style.opacity = s >= 1 ? "1" : "0";
    layers.ov.style.opacity = s >= 1 ? "1" : "0";
    layers.gl.style.opacity = s >= 2 ? "1" : "0";
    (seg as HTMLElement).style.visibility = s >= 2 ? "visible" : "hidden";
    if (s >= 2 && !shown) { shown = true; requestAnimationFrame(() => { path.style.strokeDashoffset = "0"; }); }
  };
  setStep(0);

  const steps = Array.from(document.querySelectorAll<HTMLElement>("#scrolly .step"));
  const io = new IntersectionObserver((entries) => {
    for (const en of entries) {
      if (!en.isIntersecting) continue;
      steps.forEach((s) => s.classList.toggle("active", s === en.target));
      setStep(Number((en.target as HTMLElement).dataset.step));
    }
  }, { rootMargin: "-45% 0px -45% 0px" });
  steps.forEach((s) => io.observe(s));
}
