export const NS = "http://www.w3.org/2000/svg";

export const reducedMotion = (): boolean =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;

type Attrs = Record<string, string | number>;

export function svg<K extends keyof SVGElementTagNameMap>(
  name: K,
  attrs: Attrs = {},
  parent?: Element,
  text?: string,
): SVGElementTagNameMap[K] {
  const n = document.createElementNS(NS, name);
  for (const k in attrs) n.setAttribute(k, String(attrs[k]));
  if (text !== undefined) n.textContent = text;
  if (parent) parent.appendChild(n);
  return n;
}

export function $(sel: string, root: ParentNode = document): HTMLElement {
  const n = root.querySelector<HTMLElement>(sel);
  if (!n) throw new Error(`missing element ${sel}`);
  return n;
}

/* tooltip */
const tipEl = (): HTMLElement => $("#tip");
export function showTip(e: MouseEvent | PointerEvent, html: string): void {
  const tip = tipEl();
  tip.innerHTML = html;
  tip.style.opacity = "1";
  const w = tip.offsetWidth, h = tip.offsetHeight;
  let x = e.clientX + 16, y = e.clientY - h - 14;
  if (x + w > window.innerWidth - 8) x = e.clientX - w - 16;
  if (y < 72) y = e.clientY + 18;
  tip.style.left = `${Math.max(8, x)}px`;
  tip.style.top = `${y}px`;
}
export function hideTip(): void {
  tipEl().style.opacity = "0";
}
export function bindTip(el: Element, html: string | (() => string)): void {
  el.addEventListener("pointermove", (e) => showTip(e as PointerEvent, typeof html === "string" ? html : html()));
  el.addEventListener("pointerleave", hideTip);
}

/* run once when an element first scrolls into view */
export function onceInView(el: Element, fn: () => void, threshold = 0.3): void {
  if (!("IntersectionObserver" in window)) { fn(); return; }
  const io = new IntersectionObserver((entries) => {
    for (const en of entries) {
      if (en.isIntersecting) { io.disconnect(); fn(); }
    }
  }, { threshold });
  io.observe(el);
}

export const easeOut = (t: number): number => 1 - Math.pow(1 - t, 3);
export const easeInOut = (t: number): number => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

/* tween a number; returns a cancel function */
export function tween(from: number, to: number, ms: number, step: (v: number) => void, done?: () => void): () => void {
  if (reducedMotion() || ms <= 0) { step(to); done?.(); return () => {}; }
  let raf = 0;
  const t0 = performance.now();
  const frame = (now: number) => {
    const p = Math.min(1, (now - t0) / ms);
    step(from + (to - from) * easeOut(p));
    if (p < 1) raf = requestAnimationFrame(frame);
    else done?.();
  };
  raf = requestAnimationFrame(frame);
  return () => cancelAnimationFrame(raf);
}

/* rounded data-end bars anchored to the baseline (4px radius) */
export function vbarPath(x: number, y: number, w: number, h: number, r = 4): string {
  r = Math.max(0, Math.min(r, w / 2, h));
  return `M${x},${y + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h}Z`;
}
export function hbarPath(x: number, y: number, w: number, h: number, r = 4): string {
  r = Math.max(0, Math.min(r, h / 2, w));
  return `M${x},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h - r}Q${x + w},${y + h} ${x + w - r},${y + h}H${x}Z`;
}

export const fmtInt = (n: number): string => n.toLocaleString("en-US");

/* deterministic PRNG for reproducible shuffles */
export function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
