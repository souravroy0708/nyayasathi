/* Docs site behaviour: theme, mobile nav, on-this-page TOC with scroll spy, anchors, copy buttons, search. */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch { /* storage unavailable */ } },
  };

  // Theme
  const root = document.documentElement;
  const setTheme = (t) => { root.dataset.theme = t; store.set("ns-docs-theme", t); };
  $("#theme-btn")?.addEventListener("click", () => setTheme(root.dataset.theme === "dark" ? "light" : "dark"));

  // Mobile nav
  const sidebar = $("#sidebar"), scrim = $("#scrim");
  const openNav = () => { sidebar?.classList.add("open"); if (scrim) scrim.hidden = false; };
  const closeNav = () => { sidebar?.classList.remove("open"); if (scrim) scrim.hidden = true; };
  $("#menu-btn")?.addEventListener("click", openNav);
  scrim?.addEventListener("click", closeNav);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") { closeNav(); closeSearch(); } });

  // Heading anchors + TOC
  const slug = (t) => t.toLowerCase().replace(/[^\w\s-]/g, "").trim().replace(/\s+/g, "-").slice(0, 60);
  const headings = $$(".content-inner h2, .content-inner h3").filter((h) => !h.closest(".demo-shell"));
  const used = new Set();
  headings.forEach((h) => {
    if (!h.id) { let id = slug(h.textContent); while (used.has(id)) id += "-x"; h.id = id; }
    used.add(h.id);
    const a = document.createElement("a");
    a.href = `#${h.id}`; a.className = "anchor"; a.textContent = "#"; a.setAttribute("aria-label", "Link to this section");
    h.append(a);
  });
  const tocList = $("#toc-list");
  if (tocList) {
    if (headings.length < 2) { $("#toc")?.setAttribute("hidden", ""); }
    headings.forEach((h) => {
      const li = document.createElement("li");
      li.className = h.tagName.toLowerCase();
      const a = document.createElement("a");
      a.href = `#${h.id}`;
      a.textContent = h.childNodes[0]?.textContent?.trim() || h.textContent.replace(/#$/, "");
      li.append(a); tocList.append(li);
    });
    const links = $$("a", tocList);
    const spy = () => {
      let current = headings[0];
      for (const h of headings) { if (h.getBoundingClientRect().top < 120) current = h; }
      links.forEach((l) => l.classList.toggle("active", current && l.getAttribute("href") === `#${current.id}`));
    };
    document.addEventListener("scroll", spy, { passive: true });
    spy();
  }

  // Copy buttons on code blocks
  $$("pre").forEach((pre) => {
    const btn = document.createElement("button");
    btn.className = "copy"; btn.type = "button"; btn.textContent = "Copy";
    btn.addEventListener("click", async () => {
      const code = pre.querySelector("code")?.innerText ?? pre.innerText;
      try { await navigator.clipboard.writeText(code); btn.textContent = "Copied"; }
      catch { btn.textContent = "Select & copy"; }
      setTimeout(() => (btn.textContent = "Copy"), 1600);
    });
    pre.append(btn);
  });

  // Search
  const dialog = $("#search-dialog"), input = $("#search-input"), results = $("#search-results");
  const index = window.NS_SEARCH_INDEX || [];
  let sel = 0;
  function openSearch() { if (!dialog) return; dialog.hidden = false; input.value = ""; render(""); setTimeout(() => input.focus(), 0); }
  function closeSearch() { if (dialog) dialog.hidden = true; }
  function render(q) {
    const terms = q.toLowerCase().split(/\s+/).filter(Boolean);
    const hits = (terms.length ? index.filter((e) => terms.every((t) => (e.t + " " + e.p + " " + e.k).toLowerCase().includes(t))) : index.filter((e) => !e.h)).slice(0, 12);
    results.replaceChildren();
    sel = 0;
    if (!hits.length) { const li = document.createElement("li"); li.className = "search-empty"; li.textContent = "No results. Try “API”, “BNS”, “deploy” or “citation”."; results.append(li); return; }
    hits.forEach((e, i) => {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = e.u; if (i === 0) a.className = "sel";
      a.append(document.createTextNode(e.t));
      const s = document.createElement("small"); s.textContent = e.h ? `${e.p} › section` : e.k.slice(0, 90);
      a.append(s); li.append(a); results.append(li);
    });
  }
  $("#search-btn")?.addEventListener("click", openSearch);
  dialog?.addEventListener("click", (e) => { if (e.target === dialog) closeSearch(); });
  input?.addEventListener("input", () => render(input.value));
  input?.addEventListener("keydown", (e) => {
    const items = $$("a", results);
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length;
      items.forEach((a, i) => a.classList.toggle("sel", i === sel));
      items[sel]?.scrollIntoView({ block: "nearest" });
    }
    if (e.key === "Enter" && items[sel]) { window.location.href = items[sel].href; }
  });
  document.addEventListener("keydown", (e) => {
    const typing = /INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || "");
    if ((e.key === "/" && !typing) || (e.key.toLowerCase() === "k" && (e.metaKey || e.ctrlKey))) { e.preventDefault(); openSearch(); }
  });
})();
