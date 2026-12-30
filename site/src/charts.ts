/*
 * Static-data charts. Every number here is quoted from the paper (Results, Table 2, Table 3).
 */
import { svg, bindTip, onceInView, vbarPath, hbarPath, fmtInt, tween, showTip, hideTip } from "./util";

const C = { pub: "#338ced", clock: "#e76624", eeg: "#00a888", sensor: "#d28e05" };

/* ---------- Chisco, authors' split ---------- */
export function chiscoBars(): void {
  const root = document.getElementById("chart-chisco") as SVGSVGElement | null;
  if (!root) return;
  const W = 720, H = 320, m = { l: 48, r: 96, t: 22, b: 40 };
  const ih = H - m.t - m.b, iw = W - m.l - m.r, ymax = 22;
  const y = (v: number) => m.t + ih - (v / ymax) * ih;
  for (let t = 0; t <= 20; t += 5) {
    svg("line", { x1: m.l, x2: W - m.r, y1: y(t), y2: y(t), class: t ? "grid" : "base" }, root);
    svg("text", { x: m.l - 10, y: y(t) + 4, "text-anchor": "end" }, root, `${t}%`);
  }
  const series = [
    { name: "Published EEG decoder", c: C.pub, v: [13.9, 13.6, 14.0], label: true, note: "Reported by the dataset authors" },
    { name: "Trial position only, no EEG", c: C.clock, v: [19.1, 19.5, 19.2], label: true, note: "Its own shuffled null: 18.7–19.0%" },
    { name: "Our EEG pipeline", c: C.eeg, v: [7.5, 8.1, 6.9], nulls: [7.6, 7.3, 6.6], label: false, note: "" },
  ];
  const groups = ["S1", "S2", "S3"];
  const gw = iw / 3, bw = 48, gap = 2, total = 3 * bw + 2 * gap;
  groups.forEach((g, gi) => {
    const gx = m.l + gi * gw + (gw - total) / 2;
    series.forEach((s, si) => {
      const bx = gx + si * (bw + gap), v = s.v[gi];
      const p = svg("path", { d: vbarPath(bx, y(v), bw, y(0) - y(v)), fill: s.c, class: "bar-grow" }, root);
      p.style.transitionDelay = `${gi * 0.12 + si * 0.08}s`;
      if (s.label) svg("text", { x: bx + bw / 2, y: y(v) - 8, "text-anchor": "middle", class: "t-ink fade-late" }, root, `${v.toFixed(1)}%`);
      const hit = svg("rect", { x: bx - 1, y: m.t, width: bw + 2, height: ih, class: "hit" }, root);
      let html = `<b>${g} · ${s.name}</b>${v.toFixed(1)}%`;
      if (s.nulls) html += `<br>Circular-shift null: ${s.nulls[gi].toFixed(1)}%`;
      if (s.note) html += `<br>${s.note}`;
      bindTip(hit, html);
    });
    svg("text", { x: m.l + gi * gw + gw / 2, y: H - 14, "text-anchor": "middle", class: "t-soft" }, root, `Participant ${g}`);
  });
  svg("line", { x1: m.l, x2: W - m.r + 6, y1: y(2.56), y2: y(2.56), class: "chance" }, root);
  svg("text", { x: W - m.r + 12, y: y(2.56) + 4 }, root, "chance 2.56%");
  onceInView(root, () => root.classList.add("drawn"));
}

/* ---------- Chisco, leave one day out ---------- */
export function lodoBars(): void {
  const root = document.getElementById("chart-lodo") as SVGSVGElement | null;
  if (!root) return;
  const W = 720, H = 220, m = { l: 48, r: 96, t: 14, b: 40 };
  const ih = H - m.t - m.b, iw = W - m.l - m.r, ymax = 22;
  const y = (v: number) => m.t + ih - (v / ymax) * ih;
  for (let t = 0; t <= 20; t += 5) {
    svg("line", { x1: m.l, x2: W - m.r, y1: y(t), y2: y(t), class: t ? "grid" : "base" }, root);
    svg("text", { x: m.l - 10, y: y(t) + 4, "text-anchor": "end" }, root, `${t}%`);
  }
  // reference band: published accuracy on the authors' split
  const band = svg("g", { class: "fade-late" }, root);
  svg("rect", { x: m.l, y: y(14.0), width: iw, height: y(13.6) - y(14.0), fill: "rgba(51,140,237,0.35)" }, band);
  svg("line", { x1: m.l, x2: W - m.r + 6, y1: y(13.8), y2: y(13.8), stroke: C.pub, "stroke-width": 1.2, "stroke-dasharray": "5 4" }, band);
  svg("text", { x: W - m.r + 12, y: y(13.8) - 3 }, band, "published,");
  svg("text", { x: W - m.r + 12, y: y(13.8) + 12 }, band, "authors' split");
  const vals = [2.64, 3.0, 3.74];
  const gw = iw / 3, bw = 48;
  vals.forEach((v, gi) => {
    const bx = m.l + gi * gw + (gw - bw) / 2;
    const p = svg("path", { d: vbarPath(bx, y(v), bw, y(0) - y(v), 3), fill: C.eeg, class: "bar-grow" }, root);
    p.style.transitionDelay = `${gi * 0.12}s`;
    svg("text", { x: bx + bw / 2, y: y(v) - 8, "text-anchor": "middle", class: "t-ink fade-late" }, root, `${v.toFixed(2)}%`);
    const hit = svg("rect", { x: bx - 8, y: m.t, width: bw + 16, height: ih, class: "hit" }, root);
    bindTip(hit, `<b>S${gi + 1} · leave one day out</b>${v.toFixed(2)}% category accuracy from the imagery window (chance 2.56%)`);
    svg("text", { x: m.l + gi * gw + gw / 2, y: H - 14, "text-anchor": "middle", class: "t-soft" }, root, `Participant S${gi + 1}`);
  });
  svg("line", { x1: m.l, x2: W - m.r + 6, y1: y(2.56), y2: y(2.56), class: "chance" }, root);
  svg("text", { x: W - m.r + 12, y: y(2.56) + 4 }, root, "chance 2.56%");
  onceInView(root, () => root.classList.add("drawn"));
}

/* ---------- split diagram (schematic) ---------- */
export function splitDiagram(): void {
  const host = document.getElementById("split-diagram");
  if (!host) return;
  const make = (title: string, sub: string, isTest: (day: number, i: number) => boolean) => {
    const box = document.createElement("div");
    box.className = "sd-box";
    box.innerHTML = `<p class="sd-title">${title}</p><p class="sd-sub">${sub}</p>`;
    const days = document.createElement("div");
    days.className = "sd-days";
    for (let d = 0; d < 5; d++) {
      const row = document.createElement("div");
      row.className = "sd-day";
      row.innerHTML = `<span>Day ${d + 1}</span>`;
      const cells = document.createElement("div");
      cells.className = "sd-row";
      for (let i = 0; i < 30; i++) {
        const c = document.createElement("i");
        if (isTest(d, i)) c.className = "te";
        c.style.transitionDelay = `${(d * 30 + i) * 4}ms`;
        cells.appendChild(c);
      }
      row.appendChild(cells);
      days.appendChild(row);
    }
    box.appendChild(days);
    host.appendChild(box);
  };
  make("Authors' split", "Schematic. Every fifth trial is test (white). Each test trial is flanked by training trials.", (_d, i) => i % 5 === 1);
  make("Leave one day out", "Schematic. A whole day is test. No test trial has a neighbour in training.", (d) => d === 3);
  onceInView(host, () => host.classList.add("drawn"));
}

/* ---------- KaraOne ---------- */
export function karaBars(): void {
  const root = document.getElementById("chart-kara") as SVGSVGElement | null;
  if (!root) return;
  const W = 720, H = 250, m = { l: 200, r: 70, t: 8, b: 34 };
  const iw = W - m.l - m.r, xmax = 0.4;
  const x = (v: number) => m.l + (v / xmax) * iw;
  const rows = [
    { name: "Timing alone", sub: "random split", v: 0.298, lo: 0.256, hi: 0.342, c: C.clock },
    { name: "EEG", sub: "random split", v: 0.178, lo: 0.106, hi: 0.259, c: C.eeg },
    { name: "Screen-colour channel", sub: "random split", v: 0.129, lo: 0.07, hi: 0.199, c: C.sensor },
    { name: "EEG", sub: "within blocks", v: 0.001, lo: null as number | null, hi: 0.001, c: C.eeg, upper: true },
  ];
  for (let t = 0; t <= 0.4001; t += 0.1) {
    svg("line", { x1: x(t), x2: x(t), y1: m.t, y2: H - m.b, class: t ? "grid" : "base" }, root);
    svg("text", { x: x(t), y: H - 12, "text-anchor": "middle" }, root, t.toFixed(1));
  }
  const rh = (H - m.t - m.b) / rows.length, bh = 28;
  rows.forEach((r, i) => {
    const cy = m.t + i * rh + rh / 2, top = cy - bh / 2;
    svg("text", { x: m.l - 14, y: cy - 2, "text-anchor": "end", class: "t-ink" }, root, r.name);
    svg("text", { x: m.l - 14, y: cy + 14, "text-anchor": "end", class: "t-small" }, root, r.sub);
    const p = svg("path", { d: hbarPath(x(0), top, Math.max(x(r.v) - x(0), 2), bh), fill: r.c, class: "hbar-grow" }, root);
    p.style.transitionDelay = `${i * 0.1}s`;
    if (r.lo !== null) {
      const g = svg("g", { class: "fade-late" }, root);
      svg("line", { x1: x(r.lo), x2: x(r.hi), y1: cy, y2: cy, class: "ci" }, g);
      svg("line", { x1: x(r.lo), x2: x(r.lo), y1: cy - 5, y2: cy + 5, class: "ci" }, g);
      svg("line", { x1: x(r.hi), x2: x(r.hi), y1: cy - 5, y2: cy + 5, class: "ci" }, g);
    }
    svg("text", { x: (r.lo !== null ? x(r.hi) : x(r.v)) + 10, y: cy + 4.5, class: "t-ink fade-late" }, root, r.upper ? "≤ 0.001" : r.v.toFixed(3));
    const hit = svg("rect", { x: 0, y: m.t + i * rh, width: W, height: rh, class: "hit" }, root);
    bindTip(hit, `<b>${r.name}, ${r.sub}</b>` + (r.upper ? "Upper 95% confidence limit ≤ 0.001 bits/trial" : `${r.v.toFixed(3)} bits/trial<br>95% CI ${r.lo!.toFixed(3)}–${r.hi.toFixed(3)}`));
  });
  onceInView(root, () => root.classList.add("drawn"));
}

/* ---------- hazard x control matrix (Table 2) ---------- */
export function hazardMatrix(): void {
  const host = document.getElementById("matrix");
  if (!host) return;
  const cols = ["S", "G", "W", "U", "P", "B"];
  const rows: Array<[string, string, string, string]> = [
    ["Label determined by time (blocked design)", "Thinking Out Loud; KaraOne", "Condition from timing 0.91–0.98 bits; KaraOne prompt from timing 0.298 vs EEG 0.178", "SP"],
    ["Stimulus-channel leak", "KaraOne", "Colour-sensor channel decodes the prompt, 0.129 bits", "P"],
    ["Identical fixed trial order for everyone", "FEIS; Chisco", "FEIS 160/160 positions identical across 21 participants", "SP"],
    ["Temporal clustering plus interleaved split", "Chisco", "Position-only 19.1–19.5% vs published 13.6–14.0%", "SPB"],
    ["Trigger at sentence offset", "Chisco", "Fixation response at +3.3 s in 130/135 blocks", "W"],
    ["Cue-offset response inside the window", "Thinking Out Loud", "Offset response at 0.63/0.72 s", "W"],
    ["Training-prior artefact", "FEIS; UGR-MINDVOICE", "A flat predictor scores +0.014 to +0.050 bits", "UB"],
    ["Crop leakage (same trial in train and test)", "Thinking Out Loud; FEIS", "+0.011 and +0.022 bits", "G"],
    ["Muscle and high-frequency activity in overt speech", "Thinking Out Loud; FEIS", "High-frequency power ×2.78 in overt speech", "P"],
    ["Eye movements and mislabelled eye channels", "Thinking Out Loud", "Vertical EOG opposite to the description in 27/30 sessions", "P"],
    ["Failing mastoid channels inside the average reference", "KaraOne", "81–130 µV common mode; also fixed by re-referencing", "P"],
  ];
  let html = `<table><thead><tr><th>Hazard</th><th>Where</th>${cols.map((c) => `<th class="c">${c}</th>`).join("")}</tr></thead><tbody>`;
  rows.forEach(([h, ds, ev, ctl], ri) => {
    html += `<tr><td class="h">${h}<span class="ev">${ev}</span></td><td class="ds">${ds}</td>`;
    cols.forEach((c, ci) => {
      html += `<td class="c">${ctl.includes(c) ? `<span class="dot" style="transition-delay:${(ri * 6 + ci) * 25}ms" role="img" aria-label="caught by ${c}"></span>` : ""}</td>`;
    });
    html += "</tr>";
  });
  host.innerHTML = html + "</tbody></table>";
  onceInView(host, () => host.classList.add("drawn"), 0.15);
}

/* ---------- sensitivity (Table 3, K = 2, s = 0.5) ---------- */
type Cell = { fit: number; lo: number; hi: number; meas?: number; censored?: boolean } | null;
const INF = Infinity;
const SENS: Array<{ name: string; sub: string; cells: Record<number, Cell> }> = [
  { name: "EEG-8", sub: "ds003626 noise", cells: {
    0: { fit: 535, lo: 61, hi: INF }, 25: { fit: 1218, lo: 110, hi: INF },
    50: { fit: 5212, lo: 272, hi: INF }, 100: { fit: INF, lo: 4351, hi: INF } } },
  { name: "EEG-64", sub: "UGR-MINDVOICE noise", cells: {
    0: { fit: 303, lo: 20, hi: INF }, 25: { fit: 767, lo: 36, hi: INF },
    50: { fit: 2496, lo: 90, hi: INF }, 100: { fit: 69619, lo: 789, hi: INF } } },
  { name: "EEG-128", sub: "ds003626 noise", cells: {
    0: { fit: 29, lo: 6, hi: 398, meas: 31 }, 25: { fit: 61, lo: 14, hi: 2539, meas: 55 },
    50: { fit: 194, lo: 39, hi: 31974, meas: 94 }, 100: { fit: 1987, lo: 300, hi: INF } } },
  { name: "OPM-128", sub: "modelled noise", cells: {
    0: { fit: 35, lo: 7, hi: 272, meas: 25, censored: true }, 25: null,
    50: { fit: 203, lo: 18, hi: 3069, meas: 28 }, 100: { fit: 1621, lo: 100, hi: 87938, meas: 210 } } },
];

export function sensitivity(): void {
  const root = document.getElementById("chart-sens") as SVGSVGElement | null;
  const seg = document.getElementById("jitter");
  if (!root || !seg) return;
  const W = 720, H = 300, m = { l: 150, r: 40, t: 34, b: 40 };
  const lmin = 0.6, lmax = 5; // log10 domain: 4 .. 100,000
  const X = (v: number) => m.l + ((Math.log10(v) - lmin) / (lmax - lmin)) * (W - m.l - m.r);
  const XR = W - m.r;
  // extrapolation zone
  svg("rect", { x: X(100), y: m.t - 6, width: XR - X(100), height: H - m.b - m.t + 6, fill: "rgba(255,255,255,0.025)" }, root);
  svg("line", { x1: X(100), x2: X(100), y1: m.t - 6, y2: H - m.b, stroke: "rgba(255,255,255,0.25)", "stroke-dasharray": "3 4" }, root);
  svg("text", { x: X(100) - 8, y: m.t - 14, "text-anchor": "end", class: "t-small" }, root, "measured (≤ 100 per class)");
  svg("text", { x: X(100) + 8, y: m.t - 14, class: "t-small" }, root, "extrapolated");
  for (const t of [10, 100, 1000, 10000, 100000]) {
    svg("line", { x1: X(t), x2: X(t), y1: m.t, y2: H - m.b, class: "grid" }, root);
    svg("text", { x: X(t), y: H - m.b + 20, "text-anchor": "middle" }, root, t >= 1000 ? `${t / 1000}k` : String(t));
  }
  svg("text", { x: XR, y: H - 6, "text-anchor": "end", class: "t-small" }, root, "training trials per class (log scale)");

  const rh = (H - m.t - m.b) / SENS.length;
  const rowEls = SENS.map((r, i) => {
    const cy = m.t + i * rh + rh / 2;
    svg("text", { x: m.l - 16, y: cy - 2, "text-anchor": "end", class: "t-ink" }, root, r.name);
    svg("text", { x: m.l - 16, y: cy + 14, "text-anchor": "end", class: "t-small" }, root, r.sub);
    const g = svg("g", {}, root);
    const range = svg("line", { y1: cy, y2: cy, stroke: "rgba(203,213,225,0.55)", "stroke-width": 2, "stroke-linecap": "round" }, g);
    const arrow = svg("path", { fill: "rgba(203,213,225,0.55)" }, g);
    const fitDot = svg("circle", { cy, r: 6.5, fill: "#0c0e12", stroke: "#2fd1ac", "stroke-width": 2 }, g);
    const measDot = svg("circle", { cy, r: 7, fill: "#00a888", stroke: "#0c0e12", "stroke-width": 2 }, g);
    const lab = svg("text", { y: cy - 13, "text-anchor": "middle", class: "t-ink" }, g);
    const na = svg("text", { x: m.l + 8, y: cy + 4.5, class: "t-small" }, g, "not simulated at this jitter");
    const hit = svg("rect", { x: m.l, y: cy - rh / 2, width: XR - m.l, height: rh, class: "hit" }, g);
    return { cy, range, arrow, fitDot, measDot, lab, na, hit, cur: { fit: 100, meas: 100, lo: 100, hi: 100 } };
  });

  const clampX = (v: number) => (v === INF ? XR : Math.min(XR, X(Math.max(v, 4))));
  const show = (j: number, animate: boolean) => {
    SENS.forEach((r, i) => {
      const el = rowEls[i];
      const c = r.cells[j];
      const vis = (n: Element, on: boolean) => ((n as SVGElement).style.opacity = on ? "1" : "0");
      vis(el.na, !c);
      [el.range, el.arrow, el.fitDot, el.measDot, el.lab].forEach((n) => vis(n, !!c));
      if (!c) { el.hit.onpointermove = null; return; }
      const to = { fit: clampX(c.fit), meas: c.meas ? clampX(c.meas) : clampX(c.fit), lo: clampX(c.lo), hi: clampX(c.hi) };
      const from = { ...el.cur };
      const apply = (p: number) => {
        const f = (k: keyof typeof to) => from[k] + (to[k] - from[k]) * p;
        el.range.setAttribute("x1", String(f("lo"))); el.range.setAttribute("x2", String(f("hi")));
        el.fitDot.setAttribute("cx", String(f("fit")));
        el.measDot.setAttribute("cx", String(f("meas")));
        const lx = c.meas ? f("meas") : f("fit");
        el.lab.setAttribute("x", String(Math.min(lx, XR - 30)));
        el.cur = { fit: f("fit"), meas: f("meas"), lo: f("lo"), hi: f("hi") };
      };
      if (animate) tween(0, 1, 700, apply); else apply(1);
      el.measDot.style.opacity = c.meas ? "1" : "0";
      el.arrow.setAttribute("d", c.hi === INF ? `M${XR},${el.cy - 5}L${XR + 9},${el.cy}L${XR},${el.cy + 5}Z` : "");
      const best = c.meas ?? c.fit;
      el.lab.textContent = best === INF ? "unreachable" : `${c.censored ? "≤ " : ""}${fmtInt(best)}`;
      const range = `${fmtInt(c.lo)}–${c.hi === INF ? "unreachable" : fmtInt(c.hi)}`;
      el.hit.onpointermove = (e) => {
        const lines = [`<b>${r.name}, ${j} ms jitter</b>`];
        if (c.meas) lines.push(`Measured: ${c.censored ? "≤ " : ""}${fmtInt(c.meas)} trials per class`);
        lines.push(`Fitted model: ${c.fit === INF ? "unreachable" : fmtInt(c.fit)} (range ${range})`);
        showTip(e, lines.join("<br>"));
      };
      el.hit.onpointerleave = hideTip;
    });
  };
  show(25, false);
  seg.querySelectorAll<HTMLButtonElement>("button").forEach((b) => {
    b.addEventListener("click", () => {
      seg.querySelectorAll("button").forEach((o) => o.setAttribute("aria-pressed", String(o === b)));
      show(Number(b.dataset.j), true);
    });
  });
}
