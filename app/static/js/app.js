/* NyayaSathi workspace: single page for matters, input (type/speak/paste/upload), analysis and chat. */
(() => {
  "use strict";

  const STATES = ["Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana",
    "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"];

  const $ = (sel) => document.querySelector(sel);
  const state = { matters: [], current: null, activeTab: "overview", saving: null };

  // ---------- helpers ----------
  function h(tag, attrs = {}, ...children) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k === "class") el.className = v;
      else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? "" : v);
    }
    for (const c of children.flat()) {
      if (c === null || c === undefined || c === false || c === "") continue;
      el.append(c instanceof Node ? c : document.createTextNode(String(c)));
    }
    return el;
  }
  const arr = (x) => (Array.isArray(x) ? x.filter((i) => i !== null && i !== undefined && i !== "") : []);
  const ul = (items, empty = "None identified.") => {
    const a = arr(items);
    return a.length ? h("ul", {}, a.map((i) => h("li", {}, typeof i === "string" ? i : JSON.stringify(i)))) : h("p", { class: "muted" }, empty);
  };

  async function api(method, path, body, isForm = false) {
    const opts = { method, headers: { "X-Requested-With": "fetch" }, credentials: "same-origin" };
    if (body !== undefined) {
      if (isForm) opts.body = body;
      else { opts.headers["Content-Type"] = "application/json"; opts.body = JSON.stringify(body); }
    }
    const res = await fetch(path, opts);
    if (res.status === 401) { window.location.href = "/login"; throw new Error("Please log in."); }
    if (res.status === 204) return null;
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      let msg = data.detail || `Request failed (${res.status})`;
      if (Array.isArray(msg)) msg = msg.map((d) => d.msg).join(" · ");
      throw new Error(msg);
    }
    return data;
  }

  // Copyable error report: the message plus when and where it happened, for bug reports.
  function errorReport(msg, extra = {}) {
    const when = new Date().toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "medium" });
    const where = [state.current ? `matter ${state.current.id}` : "", extra.job ? `job ${extra.job}` : ""].filter(Boolean).join(", ");
    return `NyayaSathi error · ${when}${where ? ` · ${where}` : ""}\n${msg}\nPage: ${location.href}`;
  }

  async function copyText(text, btn) {
    let ok = false;
    try { await navigator.clipboard.writeText(text); ok = true; }
    catch {
      const ta = h("textarea", { class: "sr-only", "aria-hidden": "true" }); ta.value = text;
      document.body.append(ta); ta.select();
      try { ok = document.execCommand("copy"); } catch { ok = false; }
      ta.remove();
    }
    if (btn) {
      const label = btn.textContent;
      btn.textContent = ok ? "Copied" : "Select and copy";
      setTimeout(() => (btn.textContent = label), 1600);
    }
    return ok;
  }

  // Success messages fade; errors stay until closed, with Copy, so they can be read and reported.
  let toastTimer;
  function toast(msg, isError = false, extra = {}) {
    const t = $("#toast");
    clearTimeout(toastTimer);
    t.className = "toast" + (isError ? " error" : "");
    t.setAttribute("role", isError ? "alert" : "status");
    if (!isError) {
      t.replaceChildren(h("span", { class: "toast-msg" }, msg));
      t.hidden = false;
      toastTimer = setTimeout(() => (t.hidden = true), 3000);
      return;
    }
    const report = errorReport(msg, extra);
    const copyBtn = h("button", { type: "button", class: "toast-btn", onclick: (ev) => copyText(report, ev.currentTarget) }, "Copy");
    const closeBtn = h("button", { type: "button", class: "toast-close", "aria-label": "Close message", onclick: () => (t.hidden = true) }, "✕");
    t.replaceChildren(h("span", { class: "toast-msg" }, msg), copyBtn, closeBtn);
    t.hidden = false;
  }

  // A failed analysis also leaves a box above the case details until it is closed or the analysis is rerun.
  function showJobError(msg, jobId) {
    const box = $("#job-error");
    if (!msg) { box.hidden = true; box.replaceChildren(); return; }
    const report = errorReport(msg, { job: jobId });
    box.replaceChildren(
      h("div", { class: "job-error-head" },
        h("strong", {}, "The analysis failed"),
        h("div", { class: "job-error-actions" },
          h("button", { type: "button", class: "btn ghost sm", onclick: (ev) => copyText(report, ev.currentTarget) }, "Copy error"),
          h("button", { type: "button", class: "toast-close", "aria-label": "Close", onclick: () => showJobError("") }, "✕"))),
      h("pre", { class: "job-error-text" }, report));
    box.hidden = false;
  }

  const fmtDate = (iso) => {
    // The server stores UTC; SQLite drops the zone, so treat a bare timestamp as UTC before showing local time.
    const utc = typeof iso === "string" && !/(Z|[+-]\d\d:?\d\d)$/.test(iso) ? `${iso}Z` : iso;
    try { return new Date(utc).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" }); }
    catch { return ""; }
  };
  const fmtSize = (b) => (b > 1048576 ? `${(b / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`);

  // Safe mini-markdown: escape everything, then add a few formats. Links only http(s).
  function md(text) {
    const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    const inline = (s) => esc(s)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/(^|[^*])\*([^*\n]+)\*/g, "$1<em>$2</em>")
      .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
    const out = [];
    let list = null;
    const close = () => { if (list) { out.push(`</${list}>`); list = null; } };
    for (const raw of String(text || "").split("\n")) {
      const line = raw.trimEnd();
      let m;
      if ((m = line.match(/^\s*[-*•]\s+(.*)/))) { if (list !== "ul") { close(); out.push("<ul>"); list = "ul"; } out.push(`<li>${inline(m[1])}</li>`); }
      else if ((m = line.match(/^\s*\d+[.)]\s+(.*)/))) { if (list !== "ol") { close(); out.push("<ol>"); list = "ol"; } out.push(`<li>${inline(m[1])}</li>`); }
      else if ((m = line.match(/^#{1,6}\s+(.*)/))) { close(); out.push(`<h4>${inline(m[1])}</h4>`); }
      else if (!line.trim()) { close(); }
      else { close(); out.push(`<p>${inline(line)}</p>`); }
    }
    close();
    return out.join("");
  }

  // ---------- matters list ----------
  async function loadMatters() {
    state.matters = await api("GET", "/api/matters");
    renderList();
  }

  function renderList() {
    const q = $("#matter-search").value.trim().toLowerCase();
    const list = $("#matter-list");
    list.replaceChildren();
    const items = state.matters.filter((m) => !q || m.title.toLowerCase().includes(q));
    if (!items.length) {
      list.append(h("li", { class: "list-empty" }, state.matters.length ? "No matching matters." : "No matters yet."));
      return;
    }
    for (const m of items) {
      list.append(h("li", {},
        h("button", { class: state.current && state.current.id === m.id ? "active" : "", onclick: () => openMatter(m.id) },
          h("span", { class: "ml-title" }, m.title || "Untitled matter"),
          h("span", { class: "ml-meta" },
            h("span", { class: "ml-side" }, m.side === "defence" ? "Defence" : "Complainant"),
            h("span", { class: `ml-status ${m.status}` }, m.status === "analysed" ? "● analysed" : "draft"),
            h("span", {}, fmtDate(m.updated_at))))));
    }
  }

  async function createMatter() {
    try {
      const m = await api("POST", "/api/matters", { title: `New matter · ${new Date().toLocaleDateString("en-IN")}` });
      state.matters.unshift(m);
      await openMatter(m.id);
      $("#m-narrative").focus();
      closeSidebar();
    } catch (e) { toast(e.message, true); }
  }

  async function openMatter(id) {
    try {
      state.current = await api("GET", `/api/matters/${id}`);
      state.activeTab = "overview";
      renderMatter();
      renderList();
      closeSidebar();
      history.replaceState(null, "", `/app#m${id}`);
    } catch (e) { toast(e.message, true); }
  }

  // ---------- matter view ----------
  function renderMatter() {
    const m = state.current;
    $("#empty-state").hidden = !!m;
    $("#matter-view").hidden = !m;
    if (!m) return;
    $("#m-title").value = m.title;
    $("#m-state").value = m.state || "";
    $("#m-court").value = m.court_level || "";
    $("#m-date").value = m.offence_date || "";
    $("#m-narrative").value = m.narrative || "";
    document.querySelectorAll(".seg button").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.side === m.side)));
    updateCount();
    renderFiles();
    renderResults();
    renderChat();
    $("#save-state").textContent = "";
    pollToken++; // stop polling a previously open matter
    setBusy(false);
    if (m.active_job) { // an analysis is still running (e.g. the page was reloaded): resume watching it
      setBusy(true);
      waitForJob(m, m.active_job).catch((e) => { toast(e.message, true); setBusy(false); });
    }
  }

  function scheduleSave(patch) {
    if (!state.current) return;
    Object.assign(state.current, patch);
    state.pending = { ...(state.pending || {}), ...patch };
    $("#save-state").textContent = "Saving…";
    clearTimeout(state.saving);
    state.saving = setTimeout(flushSave, 700);
  }

  async function flushSave() {
    clearTimeout(state.saving);
    if (!state.current || !state.pending) return;
    const patch = state.pending;
    state.pending = null;
    try {
      const updated = await api("PATCH", `/api/matters/${state.current.id}`, patch);
      const item = state.matters.find((x) => x.id === updated.id);
      if (item) Object.assign(item, { title: updated.title, side: updated.side, updated_at: updated.updated_at });
      renderList();
      $("#save-state").textContent = "Saved";
    } catch (e) {
      $("#save-state").textContent = "Not saved";
      toast(e.message, true);
    }
  }

  function updateCount() {
    const n = $("#m-narrative").value.trim().split(/\s+/).filter(Boolean).length;
    $("#char-count").textContent = n ? `${n} words` : "";
  }

  // ---------- files ----------
  function renderFiles(pending = []) {
    const list = $("#file-list");
    list.replaceChildren();
    for (const d of state.current.documents) {
      list.append(h("li", {},
        h("span", { class: "fkind" }, d.kind),
        h("span", { class: "fname", title: d.filename }, d.filename),
        h("span", { class: "muted" }, fmtSize(d.size_bytes)),
        h("button", { "aria-label": `Remove ${d.filename}`, title: "Remove", onclick: () => removeFile(d.id) }, "×")));
    }
    for (const name of pending) list.append(h("li", { class: "uploading" }, h("span", { class: "fname" }, name), h("span", { class: "muted" }, "uploading…")));
  }

  async function uploadFiles(fileList) {
    if (!state.current) { toast("Open or create a matter first.", true); return; }
    const files = Array.from(fileList || []);
    if (!files.length) return;
    renderFiles(files.map((f) => f.name || "pasted-image"));
    const form = new FormData();
    files.forEach((f, i) => form.append("files", f, f.name || `pasted-${Date.now()}-${i}.png`));
    try {
      const docs = await api("POST", `/api/matters/${state.current.id}/documents`, form, true);
      state.current.documents.push(...docs);
      toast(`${docs.length} file${docs.length > 1 ? "s" : ""} attached`);
    } catch (e) { toast(e.message, true); }
    renderFiles();
  }

  async function removeFile(id) {
    try {
      await api("DELETE", `/api/documents/${id}`);
      state.current.documents = state.current.documents.filter((d) => d.id !== id);
      renderFiles();
    } catch (e) { toast(e.message, true); }
  }

  // ---------- voice ----------
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  let recog = null;
  function toggleMic() {
    const btn = $("#mic-btn");
    if (!SR) { toast("Voice input needs Chrome, Edge or Safari. You can still type or paste.", true); return; }
    if (recog) { recog.stop(); return; }
    recog = new SR();
    recog.lang = $("#mic-lang").value;
    recog.continuous = true;
    recog.interimResults = true;
    const ta = $("#m-narrative");
    let base = ta.value ? ta.value.replace(/\s*$/, " ") : "";
    recog.onresult = (ev) => {
      let finalText = "", interim = "";
      for (let i = ev.resultIndex; i < ev.results.length; i++) {
        const r = ev.results[i];
        if (r.isFinal) finalText += r[0].transcript + " ";
        else interim += r[0].transcript;
      }
      if (finalText) base += finalText;
      ta.value = base + interim;
      updateCount();
    };
    recog.onerror = (ev) => { if (ev.error !== "no-speech") toast(`Voice input stopped: ${ev.error}`, true); };
    recog.onend = () => {
      recog = null;
      btn.setAttribute("aria-pressed", "false");
      $("#mic-label").textContent = "Speak";
      ta.value = base.trimEnd();
      scheduleSave({ narrative: ta.value });
    };
    recog.start();
    btn.setAttribute("aria-pressed", "true");
    $("#mic-label").textContent = "Listening… tap to stop";
  }

  // ---------- analysis ----------
  let stepTimer;
  function showProgress(on) {
    $("#progress").hidden = !on;
    const steps = Array.from(document.querySelectorAll("#steps li"));
    clearInterval(stepTimer);
    steps.forEach((s) => (s.className = ""));
    if (!on) return;
    let i = 0;
    steps[0].className = "active";
    const delays = [4000, 8000, 30000, 25000, 20000, 15000];
    const advance = () => {
      if (i >= steps.length - 1) return;
      steps[i].className = "done";
      i += 1;
      steps[i].className = "active";
      clearInterval(stepTimer);
      stepTimer = setTimeout(advance, delays[i] || 15000);
    };
    stepTimer = setTimeout(advance, delays[0]);
  }

  async function analyse() {
    const m = state.current;
    if (!m) return;
    if (!$("#m-narrative").value.trim() && !m.documents.length) {
      toast("Add the case details or attach a document first.", true);
      $("#m-narrative").focus();
      return;
    }
    if (recog) recog.stop();
    state.pending = { ...(state.pending || {}), narrative: $("#m-narrative").value };
    await flushSave();
    showJobError("");
    $("#toast").hidden = true;
    setBusy(true);
    $("#progress").scrollIntoView({ behavior: "smooth", block: "center" });
    try {
      const job = await api("POST", `/api/matters/${m.id}/analyses`);
      await waitForJob(m, job);
    } catch (e) {
      toast(e.message, true);
      setBusy(false);
      renderResults();
    }
  }

  function setBusy(on) {
    $("#analyse-btn").disabled = on;
    $("#rerun-btn").disabled = on;
    if (on) $("#results").hidden = true;
    showProgress(on);
  }

  // Analyses run as background jobs on the server; poll until done or failed.
  let pollToken = 0;
  async function waitForJob(matter, job) {
    const token = ++pollToken;
    const started = Date.now();
    let current = job;
    while (current.status === "pending" || current.status === "running") {
      await new Promise((r) => setTimeout(r, 3000));
      if (token !== pollToken || !state.current || state.current.id !== matter.id) return; // user moved on
      if (Date.now() - started > 15 * 60 * 1000) throw new Error("The analysis is taking unusually long. Refresh the page in a minute to check again.");
      try { current = await api("GET", `/api/analyses/${current.id}`); }
      catch (e) { if (/log in/i.test(e.message)) throw e; /* transient network error: keep polling */ }
    }
    setBusy(false);
    if (current.status === "failed") {
      const msg = current.error || "The analysis failed. Please try again.";
      toast(msg, true, { job: current.id });
      showJobError(msg, current.id);
      renderResults();
      return;
    }
    matter.latest_analysis = current;
    matter.active_job = null;
    matter.status = "analysed";
    const item = state.matters.find((x) => x.id === matter.id);
    if (item) item.status = "analysed";
    renderList();
    state.activeTab = "overview";
    renderResults();
    renderChat();
    $("#results").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function checkBadge(item) {
    const s = item && item._check && item._check.status;
    if (s === "verified") return h("span", { class: "badge ok", title: "Source retrieved during research" }, "verified");
    if (s === "site_match") return h("span", { class: "badge warn", title: "This website was searched in this run, but the exact page could not be confirmed" }, "site seen");
    if (s === "unverified") return h("span", { class: "badge warn", title: "URL given but not retrieved in this run" }, "check source");
    if (s === "no_source") return h("span", { class: "badge bad", title: "No source found: verify manually" }, "no source");
    return null;
  }
  function sourceLinks(item) {
    const urls = arr(item && item.sources);
    if (!urls.length) return null;
    return h("div", { class: "src" }, "Sources: ",
      urls.map((u, i) => [i ? " · " : "", /^https?:\/\//.test(u) ? h("a", { href: u, target: "_blank", rel: "noopener noreferrer" }, new URL(u).hostname.replace(/^www\./, "")) : u]));
  }
  const strengthPill = (s) => (s ? h("span", { class: `pill ${String(s).toLowerCase()}` }, s) : null);

  function sideLabels() {
    return state.current.side === "defence"
      ? { opp: "Prosecution view", cli: "Defence view" }
      : { opp: "Defence view", cli: "Complainant view" };
  }

  const TABS = [
    ["overview", "Overview"], ["law", "Applicable law"], ["matrix", "Ingredients"], ["opp", "Opponent"],
    ["cli", "Our side"], ["precedents", "Precedents"], ["strategy", "Strategy"], ["sources", "Sources"],
  ];

  function renderResults() {
    const a = state.current && state.current.latest_analysis;
    $("#results").hidden = !a;
    $("#chat").hidden = !state.current;
    if (!a) return;
    const o = a.output || {};
    const v = a.verification || {};
    $("#r-version").textContent = `v${a.version}`;
    const secs = a.duration_ms ? ` · ${Math.round(a.duration_ms / 1000)}s` : "";
    $("#r-meta").textContent = `${fmtDate(a.created_at)} · ${a.model}${secs} · prompt ${a.prompt_version}`;
    $("#export-btn").href = `/api/matters/${state.current.id}/export.md`;

    const banner = $("#verify-banner");
    banner.replaceChildren();
    const c = v.counts || {};
    const conf = (o.confidence || {}).level;
    banner.append(h("div", { class: "vb-stats" },
      h("strong", {}, "Citation check"),
      h("span", { class: "badge ok" }, `${c.verified || 0} verified`),
      c.site_match ? h("span", { class: "badge warn" }, `${c.site_match} site seen`) : null,
      h("span", { class: "badge warn" }, `${c.unverified || 0} check source`),
      h("span", { class: "badge bad" }, `${c.no_source || 0} no source`),
      h("span", { class: "muted" }, `${v.retrieved_source_count || 0} sources researched`),
      conf ? h("span", { class: "muted" }, `· confidence: ${conf}`) : null));
    for (const w of arr(v.warnings)) banner.append(h("div", { class: "vb-warn" + (w.startsWith("DEMO") ? " demo" : "") }, w));

    const tabs = $("#tabs");
    tabs.replaceChildren();
    const labels = sideLabels();
    const counts = { law: arr(o.applicable_law).length, precedents: arr(o.precedents).length, sources: arr(a.sources).length };
    for (const [key, label0] of TABS) {
      const label = key === "opp" ? labels.opp : key === "cli" ? labels.cli : label0;
      tabs.append(h("button", { role: "tab", "aria-selected": String(state.activeTab === key), onclick: () => { state.activeTab = key; renderResults(); } },
        label, counts[key] ? h("span", { class: "count-dot" }, counts[key]) : null));
    }
    const panel = $("#tab-panel");
    panel.replaceChildren(renderTab(state.activeTab, o, a));
  }

  function renderTab(key, o, a) {
    const frag = document.createDocumentFragment();
    const labels = sideLabels();
    if (key === "overview") {
      const s = o.case_snapshot || {};
      const fir = s.fir || {};
      const era = o.law_era || {};
      frag.append(h("h3", {}, "Case snapshot"), h("p", {}, s.summary || "—"));
      frag.append(h("dl", { class: "kv" },
        [["Stage", s.stage], ["FIR no.", fir.number], ["Police station", fir.police_station], ["FIR date", fir.date],
         ["Offence law", era.substantive], ["Procedure", era.procedure], ["Evidence", era.evidence]]
          .filter(([, val]) => val).map(([k, val]) => h("div", {}, h("dt", {}, k), h("dd", {}, val)))));
      if (era.reason) frag.append(h("p", { class: "muted small" }, era.reason));
      if (arr(fir.sections_invoked).length) frag.append(h("p", {}, h("strong", {}, "Sections in FIR: "), arr(fir.sections_invoked).join(", ")));
      if (arr(s.key_dates).length) {
        frag.append(h("h3", {}, "Key dates"), h("div", { class: "table-wrap" }, h("table", {},
          h("tbody", {}, arr(s.key_dates).map((d) => h("tr", {}, h("td", {}, d.date || ""), h("td", {}, d.event || "")))))));
      }
      if (arr(s.parties).length) frag.append(h("h3", {}, "Parties"), ul(arr(s.parties).map((p) => `${p.name} (${p.role})`)));
      if (o.client_explainer) frag.append(h("h3", {}, "For the client, in plain words"), h("div", { class: "explainer" }, o.client_explainer));
      frag.append(h("h3", {}, "Questions that could change the analysis"), ul(o.clarifying_questions));
      const conf = o.confidence || {};
      frag.append(h("h3", {}, `Confidence: ${conf.level || "—"}`), h("p", { class: "muted small" }, "Gaps"), ul(conf.gaps), h("p", { class: "muted small" }, "Must verify"), ul(conf.must_verify));
    }
    if (key === "law") {
      const laws = arr(o.applicable_law);
      if (!laws.length) frag.append(h("p", { class: "muted" }, "No sections identified."));
      for (const l of laws) {
        frag.append(h("div", { class: "card" },
          h("div", { class: "card-head" }, h("span", { class: "chip gold" }, `${l.act || ""} ${l.section || ""}`.trim()), h("h4", {}, l.title || ""), checkBadge(l)),
          l.old_equivalent ? h("p", { class: "muted small" }, `Earlier: ${l.old_equivalent}`) : null,
          h("div", { class: "facts" },
            [["Cognizable", l.cognizable], ["Bailable", l.bailable], ["Compoundable", l.compoundable], ["Triable by", l.triable_by]]
              .filter(([, val]) => val).map(([k, val]) => h("span", {}, `${k}: ${val}`))),
          l.punishment ? h("p", {}, h("strong", {}, "Punishment: "), l.punishment) : null,
          l.applies_because ? h("p", {}, h("strong", {}, "Why it applies: "), l.applies_because) : null,
          l.state_amendment ? h("p", {}, h("strong", {}, "State amendment: "), l.state_amendment) : null,
          h("p", { class: "muted small" }, "Ingredients the prosecution must prove"), ul(l.ingredients),
          sourceLinks(l)));
      }
    }
    if (key === "matrix") {
      const rows = arr(o.ingredient_matrix);
      frag.append(h("p", { class: "muted small" }, "Each element of each offence, the facts for and against it, and the evidence."));
      frag.append(rows.length ? h("div", { class: "table-wrap" }, h("table", {},
        h("thead", {}, h("tr", {}, ["Section", "Ingredient", "Supports", "Weakens", "Evidence"].map((t) => h("th", {}, t)))),
        h("tbody", {}, rows.map((r) => h("tr", {},
          h("td", {}, r.section || ""), h("td", {}, r.ingredient || ""),
          h("td", { class: "sup" }, arr(r.supporting_facts).join("; ")), h("td", { class: "weak" }, arr(r.weakening_facts).join("; ")),
          h("td", { class: "muted" }, arr(r.evidence).join("; "))))))) : h("p", { class: "muted" }, "No matrix produced."));
    }
    if (key === "opp" || key === "cli") {
      const opp = o.opponent_view || {};
      const cli = o.client_view || {};
      const v = key === "opp" ? opp : cli;
      frag.append(h("div", { class: "theory" }, h("strong", {}, `${key === "opp" ? labels.opp : labels.cli} theory: `), v.theory || "—"));
      if (key === "opp") {
        for (const g of arr(opp.arguments)) {
          const answers = arr(cli.arguments).filter((c) => c.answers === g.id);
          frag.append(h("div", { class: "duel" },
            h("div", { class: "card opp" }, h("div", { class: "card-head" }, h("span", { class: "chip violet" }, g.id || ""), strengthPill(g.strength)),
              h("p", {}, g.point || ""), arr(g.evidence_relied_on).length ? h("p", { class: "muted small" }, `Relies on: ${arr(g.evidence_relied_on).join("; ")}`) : null, sourceLinks(g)),
            h("div", { class: "card cli" }, h("div", { class: "card-head" }, h("span", { class: "chip teal" }, "Our answer"), answers[0] ? strengthPill(answers[0].strength) : null),
              answers.length ? answers.map((x) => h("p", {}, x.point || "")) : h("p", { class: "muted" }, "No direct answer: consider this a risk."))));
        }
        frag.append(h("h3", {}, "Likely added sections"), ul(opp.likely_added_sections),
          h("h3", {}, "How they will oppose bail or relief"), ul(opp.bail_or_relief_opposition),
          h("h3", {}, "Likely next steps"), ul(opp.likely_next_steps));
      } else {
        for (const g of arr(cli.arguments)) {
          frag.append(h("div", { class: "card cli" }, h("div", { class: "card-head" },
            g.answers ? h("span", { class: "chip violet" }, `answers ${g.answers}`) : null, strengthPill(g.strength)), h("p", {}, g.point || ""), sourceLinks(g)));
        }
        frag.append(h("h3", {}, "Procedural lapses to check"), ul(cli.procedural_lapses), h("h3", {}, "Defences available"), ul(cli.defences_available));
      }
    }
    if (key === "precedents") {
      const ps = arr(o.precedents);
      if (!ps.length) frag.append(h("p", { class: "muted" }, "No precedents confirmed."));
      for (const p of ps) {
        frag.append(h("div", { class: "card" },
          h("div", { class: "card-head" }, h("h4", {}, p.name || ""), h("span", { class: `chip ${p.helps === "client" ? "teal" : "violet"}` }, p.helps === "client" ? "helps us" : "helps opponent"), checkBadge(p)),
          h("p", { class: "muted small" }, [p.citation, p.court, p.year, p.decided_under ? `decided under ${p.decided_under}` : ""].filter(Boolean).join(" · ")),
          h("p", {}, p.holding || ""), sourceLinks(p)));
      }
    }
    if (key === "strategy") {
      const s = o.strategy || {};
      frag.append(h("h3", {}, "Immediate actions"));
      for (const x of arr(s.immediate_actions)) {
        frag.append(h("div", { class: "card" }, h("div", { class: "card-head" }, h("h4", {}, x.action || ""), x.legal_basis ? h("span", { class: "chip gold" }, x.legal_basis) : null),
          x.deadline_or_timing ? h("p", {}, h("strong", {}, "Timing: "), x.deadline_or_timing) : null,
          x.risk ? h("p", { class: "muted" }, h("strong", {}, "Risk: "), x.risk) : null));
      }
      if (arr(s.options_compared).length) {
        frag.append(h("h3", {}, "Options compared"), h("div", { class: "table-wrap" }, h("table", {},
          h("thead", {}, h("tr", {}, h("th", {}, "Option"), h("th", {}, "Pros"), h("th", {}, "Cons"))),
          h("tbody", {}, arr(s.options_compared).map((x) => h("tr", {}, h("td", {}, x.option || ""), h("td", { class: "sup" }, arr(x.pros).join("; ")), h("td", { class: "weak" }, arr(x.cons).join("; "))))))));
      }
      frag.append(h("h3", {}, "Evidence to preserve"), ul(s.evidence_to_preserve), h("h3", {}, "Documents to obtain"), ul(s.documents_to_obtain));
    }
    if (key === "sources") {
      const srcs = arr(a.sources);
      frag.append(h("p", { class: "muted small" }, "Pages retrieved by live web research during this analysis. Only these count as verified."));
      frag.append(srcs.length ? h("ul", {}, srcs.map((s) => h("li", {}, h("a", { href: s.url, target: "_blank", rel: "noopener noreferrer" }, s.title || s.url), s.page_age ? h("span", { class: "muted small" }, ` · ${s.page_age}`) : null)))
        : h("p", { class: "muted" }, a.is_demo ? "Demo mode: no research was run." : "No sources were retrieved."));
    }
    return frag;
  }

  function printBrief() {
    const a = state.current && state.current.latest_analysis;
    if (!a) return;
    const panel = $("#tab-panel");
    const prev = state.activeTab;
    const all = h("div", { class: "print-all" });
    for (const [key, label] of TABS) all.append(h("section", {}, h("h2", {}, label), renderTab(key, a.output || {}, a)));
    panel.replaceChildren(all);
    setTimeout(() => { window.print(); state.activeTab = prev; renderResults(); }, 50);
  }

  // ---------- chat ----------
  function renderChat() {
    const box = $("#messages");
    box.replaceChildren();
    const msgs = (state.current && state.current.messages) || [];
    if (!msgs.length) {
      box.append(h("p", { class: "muted small" }, state.current && state.current.latest_analysis
        ? "Ask follow-ups: change a fact, test an argument, or ask for draft grounds."
        : "You can ask questions now, but answers are better after you run the analysis."));
    }
    for (const m of msgs) box.append(renderMsg(m));
    box.scrollTop = box.scrollHeight;
  }
  function renderMsg(m) {
    const el = h("div", { class: `msg ${m.role}` });
    if (m.role === "assistant") {
      el.innerHTML = md(m.content); // md() escapes all HTML first
      const srcs = arr(m.sources);
      if (srcs.length) el.append(h("div", { class: "srcs" }, srcs.slice(0, 8).map((s) =>
        h("a", { href: s.url, target: "_blank", rel: "noopener noreferrer", title: s.cited_text || s.title }, (s.title || s.url).slice(0, 48)))));
    } else {
      el.textContent = m.content;
    }
    return el;
  }
  async function sendChat(e) {
    e.preventDefault();
    const input = $("#chat-input");
    const q = input.value.trim();
    if (!q || !state.current) return;
    input.value = "";
    autoGrow(input);
    const box = $("#messages");
    if (!state.current.messages.length) box.replaceChildren();
    box.append(renderMsg({ role: "user", content: q }));
    const thinking = h("div", { class: "msg assistant thinking" }, "Researching…");
    box.append(thinking);
    box.scrollTop = box.scrollHeight;
    const btn = $("#chat-form button");
    btn.disabled = true;
    try {
      const msgs = await api("POST", `/api/matters/${state.current.id}/chat`, { question: q });
      state.current.messages.push(...msgs);
      renderChat();
    } catch (err) {
      thinking.remove();
      input.value = q;
      toast(err.message, true);
    } finally { btn.disabled = false; }
  }
  function autoGrow(el) { el.style.height = "auto"; el.style.height = Math.min(el.scrollHeight, 180) + "px"; }

  // ---------- sidebar (mobile) ----------
  function openSidebar() { $("#sidebar").classList.add("open"); $("#scrim").hidden = false; }
  function closeSidebar() { $("#sidebar").classList.remove("open"); $("#scrim").hidden = true; }

  // ---------- wire up ----------
  function init() {
    const sel = $("#m-state");
    sel.append(h("option", { value: "" }, "State / UT"), ...STATES.map((s) => h("option", { value: s }, s)));

    $("#new-matter-btn").addEventListener("click", createMatter);
    $("#empty-new-btn").addEventListener("click", createMatter);
    $("#matter-search").addEventListener("input", renderList);
    $("#m-title").addEventListener("input", (e) => scheduleSave({ title: e.target.value || "Untitled matter" }));
    $("#m-state").addEventListener("change", (e) => scheduleSave({ state: e.target.value }));
    $("#m-court").addEventListener("change", (e) => scheduleSave({ court_level: e.target.value }));
    $("#m-date").addEventListener("change", (e) => scheduleSave({ offence_date: e.target.value }));
    $("#m-narrative").addEventListener("input", (e) => { updateCount(); scheduleSave({ narrative: e.target.value }); });
    document.querySelectorAll(".seg button").forEach((b) => b.addEventListener("click", () => {
      document.querySelectorAll(".seg button").forEach((x) => x.setAttribute("aria-checked", String(x === b)));
      scheduleSave({ side: b.dataset.side });
      if (state.current && state.current.latest_analysis) renderResults();
    }));

    $("#file-input").addEventListener("change", (e) => { uploadFiles(e.target.files); e.target.value = ""; });
    $("#mic-btn").addEventListener("click", toggleMic);
    $("#analyse-btn").addEventListener("click", analyse);
    $("#rerun-btn").addEventListener("click", analyse);
    $("#print-btn").addEventListener("click", printBrief);
    $("#chat-form").addEventListener("submit", sendChat);
    $("#chat-input").addEventListener("input", (e) => autoGrow(e.target));
    $("#chat-input").addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); $("#chat-form").requestSubmit(); } });
    $("#menu-btn").addEventListener("click", openSidebar);
    $("#scrim").addEventListener("click", closeSidebar);

    $("#delete-matter-btn").addEventListener("click", async () => {
      if (!state.current || !confirm(`Delete "${state.current.title}" and all its files and analyses? This cannot be undone.`)) return;
      try {
        await api("DELETE", `/api/matters/${state.current.id}`);
        state.matters = state.matters.filter((m) => m.id !== state.current.id);
        state.current = null;
        renderMatter(); renderList();
        history.replaceState(null, "", "/app");
        toast("Matter deleted");
      } catch (e) { toast(e.message, true); }
    });

    $("#logout-btn").addEventListener("click", async () => {
      await flushSave().catch(() => {});
      await api("POST", "/api/auth/logout").catch(() => {});
      window.location.href = "/login";
    });

    // Paste screenshots / files anywhere while a matter is open
    document.addEventListener("paste", (e) => {
      if (!state.current) return;
      const files = Array.from(e.clipboardData?.files || []);
      if (files.length) { e.preventDefault(); uploadFiles(files); }
    });

    // Drag and drop anywhere on the page
    let dragDepth = 0;
    const dz = $("#dropzone");
    const hasFiles = (e) => Array.from(e.dataTransfer?.types || []).includes("Files");
    document.addEventListener("dragenter", (e) => { if (!hasFiles(e) || !state.current) return; dragDepth++; dz.hidden = false; });
    document.addEventListener("dragleave", (e) => { if (!hasFiles(e)) return; dragDepth = Math.max(0, dragDepth - 1); if (!dragDepth) dz.hidden = true; });
    document.addEventListener("dragover", (e) => { if (hasFiles(e)) e.preventDefault(); });
    document.addEventListener("drop", (e) => {
      if (!hasFiles(e)) return;
      e.preventDefault(); dragDepth = 0; dz.hidden = true;
      uploadFiles(e.dataTransfer.files);
    });

    window.addEventListener("beforeunload", () => { if (state.pending) flushSave(); });

    loadMatters().then(() => {
      const m = location.hash.match(/^#m(\d+)$/);
      if (m && state.matters.some((x) => x.id === Number(m[1]))) openMatter(Number(m[1]));
      else renderMatter();
    }).catch((e) => toast(e.message, true));
  }

  init();
})();
