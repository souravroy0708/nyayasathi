// Free trial form: submit to /api/trial and go to the result page, which refreshes until the analysis is ready.
(function () {
  const form = document.getElementById("try-form");
  if (!form) return;
  const ta = document.getElementById("try-narrative");
  const count = document.getElementById("try-count");
  const err = document.getElementById("try-error");
  const btn = document.getElementById("try-btn");
  const update = () => { count.textContent = ta.value.length; };
  ta.addEventListener("input", update); update();

  function showError(msg, sampleUrl) {
    err.replaceChildren(document.createTextNode(msg + " "));
    if (sampleUrl) {
      const a = document.createElement("a"); a.href = sampleUrl; a.textContent = "Read the sample analysis";
      err.append(a);
    }
    err.hidden = false;
  }

  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    err.hidden = true;
    const data = new FormData(form);
    const narrative = (data.get("narrative") || "").trim();
    if (narrative.length < 40) { showError("Describe the case in a few sentences (at least 40 characters)."); ta.focus(); return; }
    btn.disabled = true; btn.classList.add("loading");
    try {
      const res = await fetch("/api/trial", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Requested-With": "fetch" },
        body: JSON.stringify({ narrative, side: data.get("side"), state: data.get("state") || "", offence_date: data.get("offence_date") || "" }),
      });
      const body = await res.json().catch(() => ({}));
      if (!res.ok) {
        let msg = body.detail || `Request failed (${res.status})`;
        if (Array.isArray(msg)) msg = msg.map((d) => d.msg).join("; ");
        showError(msg, body.sample_url);
        return;
      }
      location.href = body.url;
    } catch (e) {
      showError("Could not reach the server. Check your connection and try again.");
    } finally {
      btn.disabled = false; btn.classList.remove("loading");
    }
  });
})();
