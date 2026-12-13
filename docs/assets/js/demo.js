/* Interactive, fully static demo of a NyayaSathi analysis. No network calls, no AI: sample data only. */
(() => {
  "use strict";
  const mount = document.getElementById("demo");
  if (!mount) return;

  const SCENARIOS = [
    {
      id: "deal",
      label: "Failed business deal",
      state: "Telangana", offence_date: "2026-03-10", court: "Magistrate court",
      narrative: "My client Ramesh took ₹4,50,000 from the complainant in March 2026 to supply steel. His supplier failed and he returned ₹1,50,000 in June. On 1 Sept 2026 an FIR was registered at Madhapur PS for cheating and criminal breach of trust. Police have sent a notice asking him to appear on Monday.",
      docs: [["PDF", "FIR_212_2026.pdf"], ["IMG", "whatsapp_chat.png"], ["PDF", "bank_statement_june.pdf"]],
      output: {
        case_snapshot: {
          summary: "The complainant paid the client ₹4,50,000 for steel that was never supplied. The client repaid ₹1,50,000 and says the supplier defaulted. An FIR alleges cheating and criminal breach of trust; the client has a notice to appear.",
          stage: "investigation", fir: { number: "212/2026", police_station: "Madhapur", date: "2026-09-01", sections_invoked: ["BNS 318(4)", "BNS 316(2)"] },
          key_dates: [["2026-03-10", "₹4,50,000 paid"], ["2026-06-18", "₹1,50,000 repaid"], ["2026-09-01", "FIR registered"]],
        },
        law_era: { substantive: "BNS 2023", procedure: "BNSS 2023", evidence: "BSA 2023", reason: "Offence on 10 March 2026, after 1 July 2024, so the new codes apply." },
        applicable_law: [
          { act: "BNS", section: "318(4)", title: "Cheating and dishonestly inducing delivery of property", old: "IPC 420", cognizable: "yes", bailable: "no", compoundable: "with court permission", punishment: "Up to 7 years and fine",
            ingredients: ["Deception of the complainant", "Fraudulent or dishonest inducement", "Delivery of property as a result", "Dishonest intention at the time of the promise"], why: "Money was paid on a promise to supply steel that was not kept.", check: "verified" },
          { act: "BNS", section: "316(2)", title: "Criminal breach of trust", old: "IPC 406", cognizable: "yes", bailable: "no", compoundable: "verify", punishment: "Up to 5 years, or fine, or both",
            ingredients: ["Entrustment of property", "Dishonest misappropriation or conversion", "In violation of law or contract"], why: "Complainant says the money was entrusted only for buying steel.", check: "verified" },
        ],
        ingredient_matrix: [
          ["BNS 318(4)", "Dishonest intention at the start", "Steel never supplied", "Part repayment; three earlier deals completed", "Bank statement p.2; chat 12 Apr"],
          ["BNS 316(2)", "Entrustment for a specific purpose", "Chat says “for steel only”", "Advance under a trading deal, not a trust", "whatsapp_chat.png"],
        ],
        opponent: { theory: "The client never meant to supply steel and used the deal to get money.", args: [
          { id: "O1", point: "No steel was supplied despite full payment.", strength: "strong", relies: "Payment receipt" },
          { id: "O2", point: "The client stopped taking calls after receiving the money.", strength: "moderate", relies: "Call log screenshots" },
          { id: "O3", point: "₹3,00,000 is still outstanding, so the loss is continuing.", strength: "moderate", relies: "Complaint" } ],
          added: ["BNS 61 (criminal conspiracy), if the supplier is shown to be in league"], oppose: ["Amount not recovered", "Risk of absconding"] },
        client: { theory: "A commercial deal failed. There was no dishonest intent at the start, so this is a civil recovery dispute.", args: [
          { answers: "O1", point: "Failing to perform a promise is not cheating unless dishonest intent existed when it was made. Repayment and past dealings show good faith.", strength: "strong" },
          { answers: "O2", point: "Chats show the client told the complainant about the supplier delay on 12 April.", strength: "moderate" },
          { answers: "O3", point: "A repayment plan can be offered; settlement is possible with court permission.", strength: "moderate" } ],
          lapses: ["Check whether a preliminary enquiry was done before registering a commercial dispute as an FIR."], defences: ["Civil nature of dispute", "No dishonest intent at inception"] },
        precedents: [
          { name: "Hridaya Ranjan Prasad Verma v. State of Bihar", cite: "(2000) 4 SCC 168", court: "Supreme Court", helps: "client", holding: "For cheating, dishonest intention must exist when the promise is made; a later breach of contract is not enough.", check: "verified" },
          { name: "Arnesh Kumar v. State of Bihar", cite: "(2014) 8 SCC 273", court: "Supreme Court", helps: "client", holding: "Arrest is not automatic for offences punishable up to seven years; police must follow the notice-of-appearance procedure.", check: "unverified" },
        ],
        strategy: [
          { action: "Attend the police notice with documents", basis: "BNSS s.35 (earlier CrPC s.41A)", timing: "Date in the notice", risk: "Not attending can justify arrest" },
          { action: "Prepare an anticipatory bail application", basis: "BNSS s.482 (earlier CrPC s.438)", timing: "Before arrest", risk: "Keep repayment proof ready first" },
          { action: "Consider quashing as a civil dispute", basis: "BNSS s.528 (earlier CrPC s.482)", timing: "After collecting documents", risk: "Courts are cautious at investigation stage" } ],
        preserve: ["WhatsApp chats with complainant", "Bank statements showing repayment", "Supplier correspondence and invoices"],
        questions: ["Is there a written contract or invoice?", "Did the supplier take an advance from the client?"],
        confidence: "medium",
        explainer: "The police have registered this as cheating, which is serious, but cheating needs proof that you planned to deceive from the very start. Your repayment and past honest dealings help show this was a business deal that went wrong. Keep every chat and bank record safe, attend the police station when asked, and do not contact the complainant in anger.",
      },
    },
    {
      id: "scuffle",
      label: "Neighbour dispute",
      state: "Karnataka", offence_date: "2026-08-14", court: "Police station / pre-court",
      narrative: "We act for the complainant, Lakshmi. On 14 Aug 2026 her neighbour pushed her during an argument over parking, causing a bruised arm, and threatened to “finish” her family. She has a medical certificate from the government hospital and a video from her phone. The police gave her a receipt but have not registered an FIR.",
      docs: [["PDF", "medical_certificate.pdf"], ["IMG", "police_receipt.jpg"], ["IMG", "video_still.png"]],
      side: "complainant",
      output: {
        case_snapshot: {
          summary: "The neighbour allegedly pushed the complainant, causing a bruise, and threatened her family. A medical certificate and video exist. Police recorded the complaint but did not register an FIR.",
          stage: "pre-FIR", fir: { number: "", police_station: "Jayanagar", date: "", sections_invoked: [] },
          key_dates: [["2026-08-14", "Incident and complaint"], ["2026-08-15", "Medical examination"]],
        },
        law_era: { substantive: "BNS 2023", procedure: "BNSS 2023", evidence: "BSA 2023", reason: "Incident on 14 Aug 2026, after 1 July 2024." },
        applicable_law: [
          { act: "BNS", section: "115(2)", title: "Voluntarily causing hurt", old: "IPC 323", cognizable: "no", bailable: "yes", compoundable: "yes", punishment: "Up to 1 year, or fine up to ₹10,000, or both",
            ingredients: ["Act causing bodily pain or injury", "Done voluntarily"], why: "Push caused a bruised arm, supported by the medical certificate.", check: "verified" },
          { act: "BNS", section: "351(2)", title: "Criminal intimidation", old: "IPC 506", cognizable: "no", bailable: "yes", compoundable: "yes", punishment: "Up to 2 years, or fine, or both",
            ingredients: ["Threat of injury to person, reputation or property", "Intent to cause alarm"], why: "Threat to “finish” the family, captured on video.", check: "verified" },
        ],
        ingredient_matrix: [
          ["BNS 115(2)", "Bodily pain or injury", "Medical certificate: contusion, left arm", "No independent eyewitness named yet", "medical_certificate.pdf p.1"],
          ["BNS 351(2)", "Intent to cause alarm", "Video shows threat words", "Opponent may call it words said in anger", "video_still.png"],
        ],
        opponent: { theory: "A heated parking argument with no real injury or real threat; a civil neighbour dispute.", args: [
          { id: "O1", point: "The injury is minor and could have happened in a mutual scuffle.", strength: "moderate", relies: "Nature of injury" },
          { id: "O2", point: "The words were said in anger, without intent to carry them out.", strength: "moderate", relies: "Context of argument" } ],
          added: [], oppose: ["Offences are non-cognizable and compoundable"] },
        client: { theory: "An unprovoked push causing injury, followed by a serious threat, both on record.", args: [
          { answers: "O1", point: "The medical certificate was issued the next day and matches the video timing.", strength: "strong" },
          { answers: "O2", point: "The threat named the family and was repeated; intent is judged from words and context.", strength: "moderate" } ],
          lapses: ["Police treated it as non-cognizable: complainant can approach the Magistrate for an order to investigate."], defences: [] },
        precedents: [
          { name: "Lalita Kumari v. Government of Uttar Pradesh", cite: "(2014) 2 SCC 1", court: "Supreme Court", helps: "client", holding: "Registration of an FIR is mandatory when information discloses a cognizable offence; relevant if facts later disclose a cognizable offence.", check: "verified" },
        ],
        strategy: [
          { action: "Ask the Magistrate for permission to investigate the non-cognizable offences", basis: "BNSS s.174 (earlier CrPC s.155)", timing: "Now", risk: "Delay weakens evidence" },
          { action: "Preserve the original video with metadata", basis: "BSA electronic evidence provisions", timing: "Immediately", risk: "Edited copies may be challenged" } ],
        preserve: ["Original phone video file", "Medical certificate and OPD slip", "Names of neighbours present"],
        questions: ["Were there earlier threats or complaints?", "Is anyone else willing to give a statement?"],
        confidence: "medium",
        explainer: "What happened to you is a crime under the new law: hurting someone and threatening them. These are treated as less serious offences, so the police need a court's permission to investigate. Your advocate can ask the court for this. Keep the original video on your phone, and your medical papers, safe.",
      },
    },
    {
      id: "old",
      label: "Offence before July 2024",
      state: "Maharashtra", offence_date: "2023-11-20", court: "Magistrate court",
      narrative: "Our client is accused of selling a phone online in November 2023, taking ₹38,000 by UPI and never shipping it. The complainant filed an FIR in September 2024 at the Cyber Police Station, Pune. Our client says his account was used by someone else.",
      docs: [["PDF", "FIR_cyber_pune.pdf"], ["IMG", "upi_screenshot.jpg"]],
      output: {
        case_snapshot: {
          summary: "Online sale fraud alleged from November 2023, with a UPI payment to the client's account. The FIR was registered in September 2024. The client denies involvement and says his account was misused.",
          stage: "investigation", fir: { number: "Cyber/45/2024", police_station: "Cyber PS, Pune", date: "2024-09-12", sections_invoked: ["IPC 420", "IT Act 66D"] },
          key_dates: [["2023-11-20", "Alleged sale and payment"], ["2024-07-01", "BNS/BNSS in force"], ["2024-09-12", "FIR registered"]],
        },
        law_era: { substantive: "IPC 1860", procedure: "BNSS 2023", evidence: "BSA 2023", reason: "Offence on 20 Nov 2023 is governed by the IPC. The FIR was registered after 1 July 2024, so procedure follows the BNSS. Verify the savings clause for your facts." },
        applicable_law: [
          { act: "IPC", section: "420", title: "Cheating and dishonestly inducing delivery of property", old: "Now BNS 318(4)", cognizable: "yes", bailable: "no", compoundable: "with court permission", punishment: "Up to 7 years and fine",
            ingredients: ["Deception", "Dishonest inducement", "Delivery of property", "Intent at the time of inducement"], why: "Payment taken for a phone that was never shipped.", check: "verified" },
          { act: "IT Act", section: "66D", title: "Cheating by personation using a computer resource", old: "", cognizable: "verify", bailable: "verify", compoundable: "verify", punishment: "Verify on India Code",
            ingredients: ["Cheating", "By personation", "Using a computer resource or communication device"], why: "Online listing under a false identity is alleged.", check: "no_source" },
        ],
        ingredient_matrix: [
          ["IPC 420", "Client did the deceiving", "Money reached client's UPI account", "Client says account misused; no device link shown", "upi_screenshot.jpg"],
        ],
        opponent: { theory: "The money landed in the client's account, so he is the beneficiary of the fraud.", args: [
          { id: "O1", point: "UPI records show the payment went to the client's account.", strength: "strong", relies: "Bank and UPI records" } ],
          added: ["IT Act 66C (identity theft), if another person's identity was used"], oppose: ["Digital evidence can be tampered with", "Possible other victims"] },
        client: { theory: "Receiving money is not proof of deceiving; the listing and device must be linked to the client.", args: [
          { answers: "O1", point: "Ask for the listing account, IP and device records; if they do not match the client, the link fails.", strength: "moderate" } ],
          lapses: ["Check that the electronic evidence certificate is produced in the right form."], defences: ["Account misuse", "No device or IP link"] },
        precedents: [
          { name: "Satender Kumar Antil v. CBI", cite: "(2022) 10 SCC 51", court: "Supreme Court", helps: "client", holding: "Guidelines on bail and arrest, including for offences where the accused cooperated with investigation.", check: "verified" },
        ],
        strategy: [
          { action: "Seek anticipatory bail", basis: "BNSS s.482 (earlier CrPC s.438)", timing: "Now", risk: "Strong money trail against the client" },
          { action: "Request the platform's listing, IP and device logs", basis: "Investigation request / BNSS s.94", timing: "Early", risk: "Platforms keep logs for limited periods" } ],
        preserve: ["Client's phone and SIM history", "Bank login alerts from Nov 2023"],
        questions: ["Did anyone else have access to the UPI app or SIM?", "Was the money withdrawn, and by whom?"],
        confidence: "low",
        explainer: "Because this happened in 2023, the old Indian Penal Code applies to the offence, even though the case is being handled under the new procedure law. The main question is whether you created the fake listing. Keep your phone and bank alerts, and do not delete any apps or messages.",
      },
    },
  ];

  const STEPS = ["Reading the story and 3 documents", "Choosing the law in force (BNS or IPC)", "Researching sections and precedents", "Building the other side's strongest case", "Answering it point by point", "Verifying every citation"];
  const TABS = [["overview", "Overview"], ["law", "Applicable law"], ["matrix", "Ingredients"], ["opp", "Opponent"], ["cli", "Our side"], ["precedents", "Precedents"], ["strategy", "Strategy"], ["json", "JSON"]];

  let sc = SCENARIOS[0], side = "defence", tab = "overview", ran = false, timer = null;

  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const list = (a) => (a && a.length ? `<ul>${a.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : `<p class="muted">None identified.</p>`);
  const badge = (c) => ({ verified: `<span class="badge ok">verified</span>`, unverified: `<span class="badge warn">check source</span>`, no_source: `<span class="badge bad">no source</span>` }[c] || "");
  const labels = () => (side === "defence" ? { opp: "Prosecution view", cli: "Defence view" } : { opp: "Defence view", cli: "Complainant view" });

  function counts(o) {
    const items = [...o.applicable_law, ...o.precedents];
    const c = { verified: 0, unverified: 0, no_source: 0 };
    items.forEach((i) => c[i.check]++);
    return c;
  }

  function shell() {
    mount.innerHTML = `
      <div class="demo-bar"><span class="d"></span><span class="d"></span><span class="d"></span><span class="url">nyayasathi.app/app</span><span class="note" style="margin-left:auto">Interactive sample · no data leaves your browser</span></div>
      <div class="demo-body">
        <div class="scenario-picker" role="group" aria-label="Sample case">${SCENARIOS.map((s) => `<button type="button" data-sc="${s.id}" aria-pressed="${s.id === sc.id}">${esc(s.label)}</button>`).join("")}</div>
        <div class="demo-grid">
          <div class="demo-meta">
            <div class="seg" role="radiogroup" aria-label="We act for">
              <button type="button" role="radio" data-side="defence" aria-checked="${side === "defence"}">Accused · Defence</button>
              <button type="button" role="radio" data-side="complainant" aria-checked="${side === "complainant"}">Complainant</button>
            </div>
            <span class="pill">${esc(sc.state)}</span><span class="pill">${esc(sc.court)}</span><span class="pill">Offence date ${esc(sc.offence_date)}</span>
          </div>
          <textarea class="narrative" aria-label="Case details" readonly>${esc(sc.narrative)}</textarea>
          <div class="doc-chips">${sc.docs.map(([k, n]) => `<span class="doc-chip"><b>${k}</b>${esc(n)}</span>`).join("")}</div>
          <div class="demo-actions">
            <span class="muted" style="font-size:.86rem">In the app you can type, dictate, paste screenshots or drop files here.</span>
            <button class="btn primary" type="button" id="demo-run">${ran ? "Run again" : "Analyse case"}</button>
          </div>
          <div id="demo-stage"></div>
        </div>
      </div>`;
    mount.querySelectorAll("[data-sc]").forEach((b) => b.addEventListener("click", () => {
      sc = SCENARIOS.find((s) => s.id === b.dataset.sc); side = sc.side || "defence"; ran = false; tab = "overview"; clearTimeout(timer); shell();
    }));
    mount.querySelectorAll("[data-side]").forEach((b) => b.addEventListener("click", () => { side = b.dataset.side; shell(); if (ran) results(); }));
    mount.querySelector("#demo-run").addEventListener("click", run);
    if (ran) results();
  }

  function run() {
    clearTimeout(timer);
    const stage = mount.querySelector("#demo-stage");
    stage.innerHTML = `<div class="demo-progress" aria-live="polite"><strong>Analysing the case…</strong><ol>${STEPS.map((s) => `<li>${esc(s)}</li>`).join("")}</ol><div class="bar"><span></span></div></div>`;
    const lis = stage.querySelectorAll("li"), bar = stage.querySelector(".bar span");
    let i = 0;
    const tick = () => {
      lis.forEach((li, j) => (li.className = j < i ? "done" : j === i ? "on" : ""));
      bar.style.width = `${Math.round((i / STEPS.length) * 100)}%`;
      if (i++ < STEPS.length) timer = setTimeout(tick, 520);
      else { ran = true; tab = "overview"; mount.querySelector("#demo-run").textContent = "Run again"; results(); }
    };
    tick();
  }

  function results() {
    const o = sc.output, c = counts(o), L = labels();
    const stage = mount.querySelector("#demo-stage");
    stage.innerHTML = `
      <div class="verify-strip"><strong>Citation check</strong>${badge("verified")} ${c.verified} &nbsp;${badge("unverified")} ${c.unverified} &nbsp;${badge("no_source")} ${c.no_source}<span class="muted">· confidence: ${esc(o.confidence)} · sample badges, no live research in this demo</span></div>
      <div class="out-tabs" role="tablist">${TABS.map(([k, l]) => `<button role="tab" data-tab="${k}" aria-selected="${tab === k}">${esc(k === "opp" ? L.opp : k === "cli" ? L.cli : l)}</button>`).join("")}</div>
      <div class="out-panel" role="tabpanel">${panel(o, L)}</div>`;
    stage.querySelectorAll("[data-tab]").forEach((b) => b.addEventListener("click", () => { tab = b.dataset.tab; results(); }));
  }

  function panel(o, L) {
    const s = o.case_snapshot;
    if (tab === "overview") return `
      <h4>Case snapshot</h4><p>${esc(s.summary)}</p>
      <div class="facts"><span>Stage: ${esc(s.stage)}</span>${s.fir.number ? `<span>FIR ${esc(s.fir.number)}</span>` : ""}<span>PS: ${esc(s.fir.police_station)}</span>${s.fir.sections_invoked.length ? `<span>FIR sections: ${esc(s.fir.sections_invoked.join(", "))}</span>` : ""}</div>
      <h4>Law in force</h4><p><strong>${esc(o.law_era.substantive)} · ${esc(o.law_era.procedure)} · ${esc(o.law_era.evidence)}</strong><br>${esc(o.law_era.reason)}</p>
      <h4>Key dates</h4><div class="table-wrap"><table><tbody>${s.key_dates.map(([d, e]) => `<tr><td style="white-space:nowrap">${esc(d)}</td><td>${esc(e)}</td></tr>`).join("")}</tbody></table></div>
      <h4>For the client, in plain words</h4><div class="callout tip"><p>${esc(o.explainer)}</p></div>
      <h4>Questions that could change the analysis</h4>${list(o.questions)}`;
    if (tab === "law") return o.applicable_law.map((l) => `
      <div class="law-card"><div class="law-head"><span class="badge gold">${esc(l.act)} ${esc(l.section)}</span><strong>${esc(l.title)}</strong>${badge(l.check)}</div>
      ${l.old ? `<p class="muted" style="font-size:.86rem">${l.act === "IPC" ? "" : "Earlier: "}${esc(l.old)}</p>` : ""}
      <div class="facts"><span>Cognizable: ${esc(l.cognizable)}</span><span>Bailable: ${esc(l.bailable)}</span><span>Compoundable: ${esc(l.compoundable)}</span></div>
      <p><strong>Punishment:</strong> ${esc(l.punishment)}</p><p><strong>Why it applies:</strong> ${esc(l.why)}</p>
      <p class="muted" style="font-size:.86rem;margin-bottom:4px">Ingredients the prosecution must prove</p>${list(l.ingredients)}</div>`).join("");
    if (tab === "matrix") return `<div class="table-wrap"><table><thead><tr><th>Section</th><th>Ingredient</th><th>Supports</th><th>Weakens</th><th>Evidence</th></tr></thead><tbody>${o.ingredient_matrix.map((r) => `<tr>${r.map((x, i) => `<td${i === 2 ? ' style="color:var(--green)"' : i === 3 ? ' style="color:var(--red)"' : ""}>${esc(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
    if (tab === "opp") return `
      <div class="callout"><p><strong>${esc(L.opp)} theory:</strong> ${esc(o.opponent.theory)}</p></div>
      ${o.opponent.args.map((a) => { const ans = o.client.args.find((x) => x.answers === a.id); return `
        <div class="duel"><div class="arg-card opp"><span class="badge info">${a.id}</span> <span class="str ${a.strength}">${a.strength}</span><p>${esc(a.point)}</p><p class="muted" style="font-size:.84rem">Relies on: ${esc(a.relies)}</p></div>
        <div class="arg-card cli"><span class="badge ok">Our answer</span> ${ans ? `<span class="str ${ans.strength}">${ans.strength}</span><p>${esc(ans.point)}</p>` : `<p class="muted">No direct answer: treat as a risk.</p>`}</div></div>`; }).join("")}
      <h4>Likely added sections</h4>${list(o.opponent.added)}<h4>How they will oppose bail or relief</h4>${list(o.opponent.oppose)}`;
    if (tab === "cli") return `
      <div class="callout tip"><p><strong>${esc(L.cli)} theory:</strong> ${esc(o.client.theory)}</p></div>
      ${o.client.args.map((a) => `<div class="arg-card cli"><span class="badge info">answers ${a.answers}</span> <span class="str ${a.strength}">${a.strength}</span><p>${esc(a.point)}</p></div>`).join("")}
      <h4>Procedural lapses to check</h4>${list(o.client.lapses)}<h4>Defences available</h4>${list(o.client.defences)}`;
    if (tab === "precedents") return o.precedents.map((p) => `
      <div class="law-card"><div class="law-head"><strong>${esc(p.name)}</strong><span class="badge ${p.helps === "client" ? "ok" : "bad"}">${p.helps === "client" ? "helps us" : "helps opponent"}</span>${badge(p.check)}</div>
      <p class="muted" style="font-size:.86rem">${esc(p.cite)} · ${esc(p.court)}</p><p>${esc(p.holding)}</p></div>`).join("") +
      `<div class="callout warn"><p>In the app, any precedent without a source retrieved during research is listed as a warning above the results.</p></div>`;
    if (tab === "strategy") return o.strategy.map((x) => `
      <div class="law-card"><div class="law-head"><strong>${esc(x.action)}</strong><span class="badge gold">${esc(x.basis)}</span></div><p><strong>Timing:</strong> ${esc(x.timing)}</p><p class="muted"><strong>Risk:</strong> ${esc(x.risk)}</p></div>`).join("") +
      `<h4>Evidence to preserve</h4>${list(o.preserve)}`;
    if (tab === "json") {
      const contract = {
        case_snapshot: { summary: s.summary, stage: s.stage, fir: s.fir },
        law_era: o.law_era,
        applicable_law: o.applicable_law.map((l) => ({ act: l.act, section: l.section, title: l.title, ingredients: l.ingredients, punishment: l.punishment, cognizable: l.cognizable, bailable: l.bailable, compoundable: l.compoundable, old_equivalent: l.old, sources: ["https://…"], _check: { status: l.check } })),
        opponent_view: { theory: o.opponent.theory, arguments: o.opponent.args.map((a) => ({ id: a.id, point: a.point, strength: a.strength })) },
        client_view: { theory: o.client.theory, arguments: o.client.args },
        confidence: { level: o.confidence },
      };
      return `<p class="muted" style="font-size:.88rem">The API returns this structure (trimmed). The UI, the Markdown export and the verifier all read the same contract.</p><pre class="json-view"><code>${esc(JSON.stringify(contract, null, 2))}</code></pre>`;
    }
    return "";
  }

  shell();
})();
