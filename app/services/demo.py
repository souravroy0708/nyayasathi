"""Sample output used only when no ANTHROPIC_API_KEY is set, so the UI can be tried end to end.

Everything here is illustrative and flagged as DEMO in the UI. It is not legal advice and is not
generated from the user's input.
"""

DEMO_ANALYSIS = {
    "case_snapshot": {
        "summary": "DEMO SAMPLE. The complainant alleges that the client took money on a promise to supply goods and did not supply them or return the money. The client says it was a business deal that failed and that part of the amount was repaid. An FIR has been registered and the police have issued a notice to appear.",
        "parties": [
            {"name": "Client", "role": "accused"},
            {"name": "Complainant", "role": "complainant"},
        ],
        "fir": {"number": "Sample/2026", "police_station": "Sample PS", "district": "", "date": "", "sections_invoked": ["BNS 318(4)", "BNS 316(2)"]},
        "stage": "investigation",
        "key_dates": [{"date": "2026-03-10", "event": "Payment made (sample)"}, {"date": "2026-09-01", "event": "FIR registered (sample)"}],
    },
    "law_era": {
        "substantive": "BNS 2023",
        "procedure": "BNSS 2023",
        "evidence": "BSA 2023",
        "reason": "Sample: the alleged offence is after 1 July 2024, so the new codes apply.",
    },
    "applicable_law": [
        {
            "act": "BNS", "section": "318(4)", "title": "Cheating and dishonestly inducing delivery of property",
            "ingredients": ["Deception of the person", "Fraudulent or dishonest inducement", "Delivery of property as a result", "Dishonest intention present at the time of the promise"],
            "punishment": "Verify on India Code", "cognizable": "yes", "bailable": "no", "compoundable": "with court permission",
            "triable_by": "Verify", "old_equivalent": "IPC 420", "state_amendment": "",
            "applies_because": "Money was paid on a promise that was not kept.", "sources": [],
        },
        {
            "act": "BNS", "section": "316(2)", "title": "Criminal breach of trust",
            "ingredients": ["Entrustment of property", "Dishonest misappropriation or conversion", "In violation of law or a contract"],
            "punishment": "Verify on India Code", "cognizable": "yes", "bailable": "no", "compoundable": "verify",
            "triable_by": "Verify", "old_equivalent": "IPC 406", "state_amendment": "",
            "applies_because": "Complainant says the money was entrusted for a specific purpose.", "sources": [],
        },
    ],
    "ingredient_matrix": [
        {"section": "BNS 318(4)", "ingredient": "Dishonest intention at the time of the promise",
         "supporting_facts": ["Goods never supplied"], "weakening_facts": ["Part repayment made", "Earlier deals were completed"],
         "evidence": ["narrative", "Bank statement p.2 (sample)"]},
    ],
    "opponent_view": {
        "theory": "The client never intended to supply the goods and used the deal to obtain money.",
        "arguments": [
            {"id": "O1", "point": "No goods were supplied despite full payment.", "strength": "strong", "evidence_relied_on": ["Payment receipt"], "sources": []},
            {"id": "O2", "point": "The client stopped answering calls after payment.", "strength": "moderate", "evidence_relied_on": ["Call log screenshots"], "sources": []},
        ],
        "likely_added_sections": ["BNS 61 (criminal conspiracy), if more people are involved"],
        "bail_or_relief_opposition": ["Risk of absconding", "Amount not yet recovered"],
        "likely_next_steps": ["Notice to appear", "Recording statements", "Bank record requisition"],
    },
    "client_view": {
        "theory": "A commercial transaction failed; there was no dishonest intention at the start, so this is a civil dispute.",
        "arguments": [
            {"answers": "O1", "point": "Non-performance of a promise is not cheating unless dishonest intent existed at the start; part repayment and past dealings show good faith.", "strength": "strong", "sources": []},
            {"answers": "O2", "point": "Messages show the client informed the complainant of the supplier delay.", "strength": "moderate", "sources": []},
        ],
        "procedural_lapses": ["Check whether a preliminary enquiry was done before registering a commercial dispute as an FIR."],
        "defences_available": ["Civil nature of dispute", "Absence of mens rea at inception"],
    },
    "precedents": [
        {"name": "Hridaya Ranjan Prasad Verma v. State of Bihar", "citation": "(2000) 4 SCC 168", "court": "Supreme Court", "year": "2000",
         "holding": "For cheating, dishonest intention must exist at the time of the promise; mere breach of contract is not enough.",
         "helps": "client", "decided_under": "IPC/CrPC", "sources": []},
        {"name": "Arnesh Kumar v. State of Bihar", "citation": "(2014) 8 SCC 273", "court": "Supreme Court", "year": "2014",
         "holding": "Arrest is not automatic for offences punishable up to seven years; police must record reasons and follow the notice-of-appearance procedure.",
         "helps": "client", "decided_under": "IPC/CrPC", "sources": []},
    ],
    "strategy": {
        "immediate_actions": [
            {"action": "Respond to the notice to appear and attend with documents", "legal_basis": "BNSS s.35 (earlier CrPC s.41A)", "deadline_or_timing": "As stated in the notice", "risk": "Non-compliance can justify arrest"},
            {"action": "Consider anticipatory bail", "legal_basis": "BNSS s.482 (earlier CrPC s.438)", "deadline_or_timing": "Before arrest", "risk": "Rejection is recorded; prepare repayment evidence first"},
            {"action": "Evaluate quashing as a civil dispute", "legal_basis": "BNSS s.528 (earlier CrPC s.482)", "deadline_or_timing": "After documents are collected", "risk": "Courts are slow to quash at the investigation stage"},
        ],
        "evidence_to_preserve": ["WhatsApp chats with complainant", "Bank statements showing repayment", "Supplier correspondence"],
        "documents_to_obtain": ["Certified copy of FIR", "Earlier invoices between the parties"],
        "options_compared": [
            {"option": "Settlement and compounding", "pros": ["Fast closure"], "cons": ["Requires payment", "Court permission needed"]},
            {"option": "Contest and seek quashing", "pros": ["Clears record"], "cons": ["Slower, uncertain"]},
        ],
    },
    "clarifying_questions": ["How much was repaid, and when?", "Is there a written contract or invoice?", "Has the client received a notice to appear?"],
    "confidence": {"level": "low", "gaps": ["This is a DEMO sample, not an analysis of your input."], "must_verify": ["Every section, punishment and precedent above."]},
    "client_explainer": "This is a sample explanation. Your case looks like a business deal that went wrong. The police have registered it as cheating, which is a serious charge, but cheating needs proof that you planned to deceive from the very start. Proof that you repaid part of the money and dealt honestly before can help. Keep all chats and bank records safe, do not contact the complainant in anger, and follow your advocate's advice on bail and attending the police station.",
}

DEMO_CHAT_REPLY = (
    "**Demo mode** is on because no AI key is set, so this is a placeholder reply.\n\n"
    "Add `GEMINI_API_KEY` (free tier) or `ANTHROPIC_API_KEY` to `.env` and restart the server to get real, researched answers."
)
