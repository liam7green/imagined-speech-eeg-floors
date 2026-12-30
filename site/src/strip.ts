/*
 * Section 03: one real Chisco block (block 38 of the released split_data lists, 150 sentences)
 * in presentation order. Same-category neighbours are linked. "Shuffled" permutes within the
 * block; "Authors' split" marks every fifth trial as test (illustrative offset).
 */
import block from "./data/chisco_block38.json";
import { showTip, hideTip, mulberry32, tween } from "./util";

interface Trial { c: number; label: string; s: string }
const TRIALS = (block as { trials: Trial[] }).trials;
const N = TRIALS.length;
const esc = (v: string) => v.replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch] as string);
type Mode = "order" | "shuffle" | "split";

export function initStrip(): void {
  const host = document.getElementById("strip");
  const num = document.getElementById("strip-num");
  const txt = document.getElementById("strip-txt");
  const sub = document.getElementById("strip-sub");
  const seg = document.getElementById("strip-mode");
  if (!host || !num || !txt || !sub || !seg) return;

  const cells: HTMLDivElement[] = [];
  for (let i = 0; i < N; i++) {
    const d = document.createElement("div");
    d.className = "cell";
    host.appendChild(d);
    cells.push(d);
  }
  const links: HTMLDivElement[] = [];
  for (let i = 0; i < N - 1; i++) {
    const l = document.createElement("div");
    l.className = "link";
    host.appendChild(l);
    links.push(l);
  }

  // slotOf[trial] = position in the displayed sequence
  let slotOf = TRIALS.map((_, i) => i);
  let mode: Mode = "order";
  let seed = 7;
  let cols = 25, size = 24, gap = 4;

  const layout = () => {
    const w = host.clientWidth;
    cols = w > 720 ? 25 : w > 460 ? 15 : 10;
    gap = w > 720 ? 5 : 4;
    size = Math.floor((w - gap * (cols - 1)) / cols);
    const rows = Math.ceil(N / cols);
    host.style.height = `${rows * (size + gap) - gap}px`;
    render(false);
  };

  const pos = (slot: number) => ({ x: (slot % cols) * (size + gap), y: Math.floor(slot / cols) * (size + gap) });

  const render = (animateCount = true) => {
    host.dataset.mode = mode;
    const trialAt: number[] = new Array(N);
    slotOf.forEach((s, t) => { trialAt[s] = t; });
    const same = (s: number) => s >= 0 && s + 1 < N && TRIALS[trialAt[s]].c === TRIALS[trialAt[s + 1]].c;
    let pairs = 0;
    for (let s = 0; s < N - 1; s++) if (same(s)) pairs++;

    let testHits = 0, nTest = 0;
    for (let t = 0; t < N; t++) {
      const s = slotOf[t];
      const c = cells[t];
      const { x, y } = pos(s);
      c.style.width = `${size}px`; c.style.height = `${size}px`;
      c.style.transform = `translate(${x}px, ${y}px)`;
      const inRun = same(s) || same(s - 1);
      const isTest = mode === "split" && s % 5 === 1;
      const hitN = isTest && inRun;
      if (isTest) nTest++;
      if (hitN) testHits++;
      c.classList.toggle("run", mode !== "split" && inRun);
      c.classList.toggle("test", isTest);
      c.classList.toggle("hitn", hitN);
      c.dataset.slot = String(s);
    }
    for (let s = 0; s < N - 1; s++) {
      const l = links[s];
      const a = pos(s), b = pos(s + 1);
      const sameRow = a.y === b.y;
      l.style.width = `${gap + 6}px`;
      l.style.transform = `translate(${a.x + size - 3}px, ${a.y + size / 2 - 1.5}px)`;
      l.classList.toggle("on", sameRow && same(s) && mode !== "split");
    }

    const prev = Number(num.textContent) || 0;
    const target = mode === "split" ? testHits : pairs;
    if (animateCount) tween(prev, target, 700, (v) => { num.textContent = String(Math.round(v)); });
    else num.textContent = String(target);
    if (mode === "order") {
      txt.innerHTML = `of 149 neighbouring pairs share a category in this block. Across all 45 blocks: <b>0.199</b>`;
      sub.textContent = "Orange links join neighbouring sentences from the same category.";
    } else if (mode === "shuffle") {
      txt.innerHTML = `of 149 pairs after shuffling within the block. Expected across all blocks: <b>0.060</b>`;
      sub.textContent = "The same 150 sentences, randomly reordered within the block. Click again to reshuffle.";
    } else {
      txt.innerHTML = `of ${nTest} test trials sit next to a training trial with the same label`;
      sub.textContent = "Outlined: test trials. Orange: a neighbour in training shares the label, so copying a neighbour's label would be right.";
    }
  };

  const shuffle = () => {
    const rnd = mulberry32(seed++);
    const perm = TRIALS.map((_, i) => i);
    for (let i = N - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [perm[i], perm[j]] = [perm[j], perm[i]]; }
    slotOf = perm;
  };

  seg.querySelectorAll<HTMLButtonElement>("button").forEach((b) => {
    b.addEventListener("click", () => {
      const m = b.dataset.mode as Mode;
      if (m === "shuffle") shuffle();
      else slotOf = TRIALS.map((_, i) => i);
      mode = m;
      seg.querySelectorAll("button").forEach((o) => o.setAttribute("aria-pressed", String(o === b)));
      render();
    });
  });

  cells.forEach((c, t) => {
    c.addEventListener("pointermove", (e) => {
      const tr = TRIALS[t];
      showTip(e, `<b>Sentence ${t + 1} of 150 · category ${tr.c + 1} of 39</b><span class="zh" lang="zh">${esc(tr.s)}</span><span lang="zh">${esc(tr.label)}</span>`);
    });
    c.addEventListener("pointerleave", hideTip);
  });

  new ResizeObserver(() => layout()).observe(host);
  layout();
}
