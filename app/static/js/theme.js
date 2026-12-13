/* Theme (light default, dark optional) and small popup menus. Shared by every page.
   The initial theme is applied by an inline script in <head> before first paint, so there is no flash. */
(() => {
  "use strict";
  const KEY = "ns-theme";
  const root = document.documentElement;
  const META = { light: "#f7f7f4", dark: "#07090e" };

  const read = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
  const write = (v) => { try { localStorage.setItem(KEY, v); } catch { /* private mode: theme still applies for this page */ } };
  const current = () => (root.dataset.theme === "dark" ? "dark" : "light");

  function apply(theme, persist = true) {
    const t = theme === "dark" ? "dark" : "light";
    root.dataset.theme = t;
    if (persist) write(t);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", META[t]);
    document.querySelectorAll("[data-theme-toggle]").forEach((b) => {
      b.setAttribute("aria-pressed", String(t === "dark"));
      const label = t === "dark" ? "Switch to light theme" : "Switch to dark theme";
      b.setAttribute("aria-label", label);
      b.title = label;
    });
    document.querySelectorAll("[data-theme-set]").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.themeSet === t)));
  }

  document.addEventListener("click", (e) => {
    const toggle = e.target.closest("[data-theme-toggle]");
    if (toggle) { apply(current() === "dark" ? "light" : "dark"); return; }
    const set = e.target.closest("[data-theme-set]");
    if (set) apply(set.dataset.themeSet);
  });

  // Keep several open tabs in sync
  window.addEventListener("storage", (e) => { if (e.key === KEY && e.newValue) apply(e.newValue, false); });

  apply(read() === "dark" ? "dark" : "light", false);

  // ---- Popup menus: <button data-menu="id"> controls <div id="id" class="menu" hidden>
  let open = null;
  function close(focusButton = false) {
    if (!open) return;
    open.menu.hidden = true;
    open.btn.setAttribute("aria-expanded", "false");
    if (focusButton) open.btn.focus();
    open = null;
  }
  document.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-menu]");
    if (btn) {
      const menu = document.getElementById(btn.dataset.menu);
      const wasOpen = open && open.menu === menu;
      close();
      if (!wasOpen && menu) {
        menu.hidden = false;
        btn.setAttribute("aria-expanded", "true");
        open = { btn, menu };
        menu.querySelector("[role=menuitem], button")?.focus({ preventScroll: true });
      }
      return;
    }
    if (open && !open.menu.contains(e.target)) close();
  });
  document.addEventListener("keydown", (e) => {
    if (!open) return;
    if (e.key === "Escape") { e.preventDefault(); close(true); }
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      const items = Array.from(open.menu.querySelectorAll("button, a[href]"));
      const i = items.indexOf(document.activeElement);
      const next = items[(i + (e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length];
      e.preventDefault();
      next?.focus();
    }
  });
})();
