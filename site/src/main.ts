import "@fontsource-variable/inter";
import "./style.css";
import { initHeroHead, initDatasetRow } from "./heads";
import { initTimeline } from "./timeline";
import { initStrip } from "./strip";
import { chiscoBars, lodoBars, splitDiagram, karaBars, hazardMatrix, sensitivity } from "./charts";
import { onceInView, tween } from "./util";

/* reveal on scroll */
function initReveal(): void {
  const els = document.querySelectorAll<HTMLElement>(".reveal");
  if (!("IntersectionObserver" in window)) { els.forEach((e) => e.classList.add("in")); return; }
  const io = new IntersectionObserver((entries) => {
    for (const en of entries) if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
  }, { threshold: 0.12, rootMargin: "0px 0px -6% 0px" });
  els.forEach((e) => io.observe(e));
}

/* count-up numbers */
function initCounts(): void {
  document.querySelectorAll<HTMLElement>("[data-count]").forEach((el) => {
    const to = Number(el.dataset.count), dec = Number(el.dataset.dec || 0);
    const host = el.closest(".tile") ?? el;
    el.textContent = (0).toFixed(dec);
    onceInView(host, () => tween(0, to, 1400, (v) => { el.textContent = v.toFixed(dec); }), 0.5);
  });
}

/* tabs (KaraOne / FEIS / Thinking Out Loud) */
function initTabs(): void {
  const tabs = Array.from(document.querySelectorAll<HTMLButtonElement>('[role="tab"]'));
  const select = (tab: HTMLButtonElement) => {
    tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      const p = document.getElementById(t.getAttribute("aria-controls") || "");
      if (p) p.hidden = !on;
    });
  };
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => select(t));
    t.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      const n = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
      select(n); n.focus();
    });
  });
}

/* "Show as table" toggles */
function initButtons(): void {
  document.querySelectorAll<HTMLButtonElement>("button[data-table]").forEach((b) => {
    b.addEventListener("click", () => {
      const t = document.getElementById(b.dataset.table || "");
      if (!t) return;
      const open = t.hidden;
      t.hidden = !open;
      b.setAttribute("aria-expanded", String(open));
      b.textContent = open ? "Hide table" : "Show as table";
    });
  });
}

initReveal();
initCounts();
initHeroHead();
initDatasetRow();
initTimeline();
initStrip();
chiscoBars();
lodoBars();
splitDiagram();
karaBars();
hazardMatrix();
sensitivity();
initTabs();
initButtons();
