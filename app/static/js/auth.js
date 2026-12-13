(() => {
  const form = document.getElementById("auth-form");
  if (!form) return;
  const errorEl = form.querySelector(".form-error");

  // Show / hide password
  const toggle = form.querySelector(".pw-toggle");
  const pw = form.querySelector("input[name=password]");
  toggle?.addEventListener("click", () => {
    const show = pw.type === "password";
    pw.type = show ? "text" : "password";
    toggle.setAttribute("aria-label", show ? "Hide password" : "Show password");
    toggle.title = toggle.getAttribute("aria-label");
    toggle.style.color = show ? "var(--brass)" : "";
    pw.focus();
  });

  const showError = (msg) => { errorEl.textContent = msg; errorEl.hidden = false; };

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorEl.hidden = true;
    const mode = form.dataset.mode;
    const body = Object.fromEntries(new FormData(form).entries());

    // Friendly client-side checks before calling the API
    if (mode === "register" && (body.name || "").trim().length < 2) return showError("Please enter your full name.");
    if (!/^\S+@\S+\.\S+$/.test(body.email || "")) return showError("Please enter a valid email address.");
    if (mode === "register" && (body.password || "").length < 8) return showError("Password must be at least 8 characters.");
    if (!body.password) return showError("Please enter your password.");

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
        let msg = data.detail || "Something went wrong. Please try again.";
        if (Array.isArray(msg)) msg = msg.map((d) => d.msg).join(" · ");
        throw new Error(msg);
      }
      window.location.href = "/app";
    } catch (err) {
      showError(err.message);
    } finally {
      btn.disabled = false;
      btn.classList.remove("loading");
    }
  });
})();
