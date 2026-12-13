(() => {
  const form = document.getElementById("auth-form");
  if (!form) return;
  const errorEl = form.querySelector(".form-error");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorEl.hidden = true;
    const mode = form.dataset.mode;
    const body = Object.fromEntries(new FormData(form).entries());
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    btn.classList.add("loading");
    try {
      const res = await fetch(`/api/auth/${mode}`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Requested-With": "fetch" },
        body: JSON.stringify(body),
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        let msg = data.detail || "Something went wrong.";
        if (Array.isArray(msg)) msg = msg.map((d) => `${d.loc?.slice(-1)[0] || "field"}: ${d.msg}`).join(" · ");
        throw new Error(msg);
      }
      window.location.href = "/app";
    } catch (err) {
      errorEl.textContent = err.message;
      errorEl.hidden = false;
    } finally {
      btn.disabled = false;
      btn.classList.remove("loading");
    }
  });
})();
