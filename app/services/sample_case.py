"""A fixed sample matter and its analysis, shown on the public /sample page and when a free trial cannot run.

Names and facts are invented. The analysis was prepared for demonstration with the same JSON contract as live
analyses. Its authorities are well-established, but they were not retrieved by live search for this sample, so
the citation check marks them "no source" and the page tells readers to verify them.
"""
import copy

from .normalize import normalize_output
from .verifier import verify

SAMPLE_AS_OF = "14 December 2026"

SAMPLE_INPUT = {
    "title": "Ravi v. Suresh: recovery of Rs 4,00,000 after a bounced cheque",
    "side": "complainant",
    "state": "Telangana",
    "court_level": "Magistrate court / city civil court",
    "offence_date": "2026-12-03",
    "narrative": (
        "My client Ravi lent Rs 4,50,000 to Suresh, a business acquaintance in Hyderabad: Rs 3,00,000 by bank "
        "transfer on 10 March 2026 and Rs 1,50,000 in cash on 12 March 2026, to be repaid within six months. There "
        "is no written agreement. Suresh repaid Rs 50,000 by UPI on 20 August 2026. On 25 November 2026 he gave Ravi "
        "a cheque for Rs 4,00,000. Ravi deposited it in his bank in Hyderabad on 1 December 2026; it was returned "
        "on 3 December 2026 marked 'Funds insufficient', and Ravi received the return memo on 4 December 2026. "
        "Ravi has WhatsApp chats in which Suresh admits the loan and promises to repay, and a recording of a phone "
        "call on 8 December 2026 in which Suresh says he will return the money after Sankranti. Suresh has now "
        "stopped answering calls. Ravi wants his money back."
    ),
}

_ANALYSIS = {
    "case_snapshot": {
        "summary": (
            "Ravi lent Rs 4,50,000 to Suresh in March 2026 (Rs 3,00,000 by bank transfer, Rs 1,50,000 in cash) "
            "without a written agreement. After a part repayment of Rs 50,000, Suresh issued a cheque for exactly "
            "the balance of Rs 4,00,000, which was dishonoured for insufficient funds on 3 December 2026. Suresh's "
            "own messages and a recorded call acknowledge the debt. This is primarily a money-recovery matter with a "
            "strong cheque-dishonour remedy; the cheating route is weak on present facts."
        ),
        "parties": [
            {"name": "Ravi", "role": "complainant"},
            {"name": "Suresh", "role": "accused"},
        ],
        "fir": {"number": "", "police_station": "", "district": "Hyderabad", "date": "", "sections_invoked": []},
        "stage": "notice stage",
        "key_dates": [
            {"date": "2026-03-10", "event": "Rs 3,00,000 transferred from Ravi's bank account to Suresh"},
            {"date": "2026-03-12", "event": "Rs 1,50,000 paid in cash (no receipt)"},
            {"date": "2026-08-20", "event": "Suresh repays Rs 50,000 by UPI"},
            {"date": "2026-11-25", "event": "Suresh issues cheque for Rs 4,00,000"},
            {"date": "2026-12-03", "event": "Cheque returned: 'Funds insufficient'"},
            {"date": "2026-12-04", "event": "Ravi receives the return memo; 30 days to send notice start"},
            {"date": "2026-12-08", "event": "Recorded call: Suresh promises to pay after Sankranti"},
            {"date": "2027-01-03", "event": "Last day to send the NI Act s.138 demand notice"},
        ],
    },
    "law_era": {
        "substantive": "NI Act 1881 and civil law (CPC 1908, Limitation Act 1963); BNS 2023 only if cheating is shown",
        "procedure": "BNSS 2023 for the cheque complaint; CPC 1908 for a recovery suit",
        "evidence": "BSA 2023",
        "reason": "Every transaction and the dishonour took place after 1 July 2024, so the new codes govern any "
                  "criminal proceeding; the money claim itself is civil.",
    },
    "applicable_law": [
        {
            "act": "NI Act 1881", "section": "138", "title": "Dishonour of cheque for insufficiency of funds",
            "ingredients": [
                "Cheque drawn by Suresh on an account maintained by him",
                "Issued for the discharge, in whole or part, of a legally enforceable debt",
                "Presented within its validity and returned unpaid for insufficient funds",
                "Written demand notice sent within 30 days of receiving the return memo",
                "Suresh fails to pay within 15 days of receiving the notice",
            ],
            "punishment": "Imprisonment up to two years, or fine up to twice the cheque amount, or both",
            "cognizable": "no", "bailable": "yes", "compoundable": "yes",
            "triable_by": "Judicial Magistrate First Class / Metropolitan Magistrate where Ravi's bank branch is (s.142(2)(a))",
            "old_equivalent": "",
            "state_amendment": "",
            "applies_because": "The cheque for the exact balance was dishonoured for insufficient funds; the notice "
                               "window is still open until 3 January 2027.",
            "sources": [],
        },
        {
            "act": "NI Act 1881", "section": "139", "title": "Presumption in favour of the holder",
            "ingredients": ["Cheque and signature admitted or proved", "Burden then shifts to Suresh to rebut the debt"],
            "punishment": "n/a (evidentiary presumption)",
            "cognizable": "n/a", "bailable": "n/a", "compoundable": "n/a",
            "triable_by": "Applied by the trial court in the s.138 complaint",
            "old_equivalent": "", "state_amendment": "",
            "applies_because": "Once the cheque is proved, the court presumes it was issued for a legally enforceable "
                               "debt; Suresh must rebut it on a preponderance of probabilities.",
            "sources": [],
        },
        {
            "act": "CPC 1908", "section": "Order XXXVII", "title": "Summary suit on a negotiable instrument",
            "ingredients": ["Suit founded on the dishonoured cheque", "Liquidated money demand",
                            "Court notified to try summary suits"],
            "punishment": "Decree for Rs 4,00,000 with interest and costs; the defendant needs leave to defend",
            "cognizable": "n/a", "bailable": "n/a", "compoundable": "n/a",
            "triable_by": "City Civil Court, Hyderabad (pecuniary jurisdiction to be confirmed)",
            "old_equivalent": "",
            "state_amendment": "Confirm that the chosen court is notified for Order XXXVII suits by the Telangana High Court.",
            "applies_because": "The cheque gives a written, liquidated claim, which suits the summary procedure.",
            "sources": [],
        },
        {
            "act": "Limitation Act 1963", "section": "Article 19, ss.18-19", "title": "Money lent; acknowledgment and part payment",
            "ingredients": ["Three years for money payable for money lent",
                            "Written acknowledgment (s.18) or part payment (s.19) gives a fresh period"],
            "punishment": "n/a",
            "cognizable": "n/a", "bailable": "n/a", "compoundable": "n/a",
            "triable_by": "n/a",
            "old_equivalent": "", "state_amendment": "",
            "applies_because": "The loan dates from March 2026, so a money suit is well within time; the August 2026 "
                               "part payment and the WhatsApp admissions push the date further.",
            "sources": [],
        },
        {
            "act": "BNS", "section": "318(4)", "title": "Cheating and dishonestly inducing delivery of property",
            "ingredients": ["Deception of Ravi", "Dishonest or fraudulent intention at the time money was taken",
                            "Ravi induced to part with money because of that deception"],
            "punishment": "Imprisonment up to seven years and fine",
            "cognizable": "yes", "bailable": "no", "compoundable": "with court permission",
            "triable_by": "Magistrate of the first class",
            "old_equivalent": "IPC 420",
            "state_amendment": "",
            "applies_because": "Only if evidence shows Suresh never meant to repay when he took the money. The part "
                               "repayment and repeated promises point the other way.",
            "sources": [],
        },
        {
            "act": "BSA", "section": "63", "title": "Admissibility of electronic records",
            "ingredients": ["Certificate identifying the device and the record", "Statement of how the record was produced",
                            "Integrity shown (hash value, unaltered copy)"],
            "punishment": "n/a",
            "cognizable": "n/a", "bailable": "n/a", "compoundable": "n/a",
            "triable_by": "Applies in every court",
            "old_equivalent": "Indian Evidence Act 65B",
            "state_amendment": "",
            "applies_because": "The WhatsApp chats and the call recording are Ravi's best proof of the cash part and of "
                               "the admission of debt.",
            "sources": [],
        },
    ],
    "ingredient_matrix": [
        {"section": "NI Act 138", "ingredient": "Legally enforceable debt",
         "supporting_facts": ["Bank transfer of Rs 3,00,000", "UPI part repayment of Rs 50,000",
                              "Cheque amount equals Rs 4,50,000 minus Rs 50,000", "WhatsApp and call admissions"],
         "weakening_facts": ["Rs 1,50,000 paid in cash without receipt", "No written loan agreement"],
         "evidence": ["Bank statement (March 2026)", "UPI statement (August 2026)", "WhatsApp export", "Call recording"]},
        {"section": "NI Act 138", "ingredient": "Dishonour for insufficient funds",
         "supporting_facts": ["Return memo dated 3 December 2026 states 'Funds insufficient'"],
         "weakening_facts": [], "evidence": ["Original cheque", "Bank return memo"]},
        {"section": "NI Act 138", "ingredient": "Demand notice within 30 days",
         "supporting_facts": ["Memo received 4 December 2026; deadline 3 January 2027"],
         "weakening_facts": ["Notice not yet sent: missing the deadline ends the s.138 remedy on this cheque"],
         "evidence": ["Notice copy, postal receipts and tracking (to be created)"]},
        {"section": "BNS 318(4)", "ingredient": "Dishonest intention at the start",
         "supporting_facts": ["Cheque issued without funds", "Suresh now avoids calls"],
         "weakening_facts": ["Part repayment in August 2026", "Repeated promises to repay"],
         "evidence": ["narrative", "WhatsApp export"]},
    ],
    "opponent_view": {
        "theory": "The money was a business investment or a friendly arrangement, the cheque was only security, the "
                  "cash part is unproved, and the dispute is purely civil.",
        "arguments": [
            {"id": "O1", "point": "The cheque was a blank or security cheque, not issued to discharge a debt then due.",
             "strength": "moderate", "evidence_relied_on": ["Suresh's oral account"], "sources": []},
            {"id": "O2", "point": "Rs 1,50,000 in cash is unproved; a cash loan of that size also breaches Income Tax "
                                  "Act s.269SS.", "strength": "moderate", "evidence_relied_on": ["No receipt"], "sources": []},
            {"id": "O3", "point": "At most a civil dispute: a failed promise to repay is not cheating, so any criminal "
                                  "complaint for cheating should be quashed.", "strength": "strong",
             "evidence_relied_on": ["Part repayment", "Promises to pay"], "sources": []},
            {"id": "O4", "point": "The call recording was made without consent and cannot be relied on.",
             "strength": "weak", "evidence_relied_on": [], "sources": []},
        ],
        "likely_added_sections": [],
        "bail_or_relief_opposition": ["Seek more time to pay to stall the complaint",
                                      "Seek leave to defend in a summary suit by disputing the cash part"],
        "likely_next_steps": ["Ignore the demand notice or reply denying liability",
                              "Offer instalments once summons issue"],
    },
    "client_view": {
        "theory": "A documented loan, admitted in writing and on a recorded call, with a cheque for the exact balance "
                  "that bounced for insufficient funds: a clear s.138 case and a strong summary money claim.",
        "arguments": [
            {"answers": "O1", "point": "Even a cheque given as security attracts s.138 when the debt has fallen due on "
                                       "the date of presentation; the debt here was overdue since September 2026.",
             "strength": "strong", "sources": []},
            {"answers": "O2", "point": "The cheque for Rs 4,00,000 matches the full loan less the part payment, and the "
                                       "admissions corroborate the cash. Section 269SS carries a penalty for the person "
                                       "who accepted cash; it does not erase the debt (verify the current position).",
             "strength": "moderate", "sources": []},
            {"answers": "O3", "point": "Agreed in part: lead with s.138 and a civil suit, not a cheating case, so this "
                                       "argument loses its force.", "strength": "strong", "sources": []},
            {"answers": "O4", "point": "A relevant recording is admissible even if made without the speaker's "
                                       "knowledge, subject to proof of accuracy and a BSA s.63 certificate.",
             "strength": "strong", "sources": []},
        ],
        "procedural_lapses": [],
        "defences_available": [
            "Criminal complaint under NI Act s.138, with interim compensation up to 20% under s.143A",
            "Summary suit under CPC Order XXXVII for Rs 4,00,000 with interest",
            "Attachment before judgment under Order XXXVIII Rule 5 if Suresh starts disposing of assets",
            "Pre-litigation settlement or Lok Adalat",
        ],
    },
    "precedents": [
        {"name": "Rangappa v. Sri Mohan", "citation": "(2010) 11 SCC 441", "court": "Supreme Court of India", "year": "2010",
         "holding": "The s.139 presumption includes the existence of a legally enforceable debt; the accused must rebut "
                    "it on a preponderance of probabilities.", "helps": "client", "decided_under": "NI Act", "sources": []},
        {"name": "Sripati Singh v. State of Jharkhand", "citation": "2021 SCC OnLine SC 1002", "court": "Supreme Court of India",
         "year": "2021", "holding": "A cheque given as security can found a s.138 case if the debt is due when the "
                                    "cheque is presented.", "helps": "client", "decided_under": "NI Act", "sources": []},
        {"name": "Hridaya Ranjan Prasad Verma v. State of Bihar", "citation": "(2000) 4 SCC 168",
         "court": "Supreme Court of India", "year": "2000",
         "holding": "Cheating needs a dishonest intention at the time of the promise; failure to keep a promise later "
                    "is not enough.", "helps": "opponent", "decided_under": "IPC/CrPC", "sources": []},
        {"name": "Indian Oil Corporation v. NEPC India Ltd.", "citation": "(2006) 6 SCC 736",
         "court": "Supreme Court of India", "year": "2006",
         "holding": "Courts discourage giving purely civil disputes a criminal colour to pressure the other side.",
         "helps": "opponent", "decided_under": "IPC/CrPC", "sources": []},
        {"name": "R.M. Malkani v. State of Maharashtra", "citation": "(1973) 1 SCC 471", "court": "Supreme Court of India",
         "year": "1973", "holding": "A relevant tape-recorded conversation is admissible even if recorded without the "
                                    "speaker's knowledge, if its accuracy is proved.", "helps": "client",
         "decided_under": "Indian Evidence Act", "sources": []},
        {"name": "Arjun Panditrao Khotkar v. Kailash Kushanrao Gorantyal", "citation": "(2020) 7 SCC 1",
         "court": "Supreme Court of India", "year": "2020",
         "holding": "A certificate is required for secondary electronic evidence (s.65B, now BSA s.63).",
         "helps": "client", "decided_under": "Indian Evidence Act", "sources": []},
    ],
    "strategy": {
        "immediate_actions": [
            {"action": "Send the statutory demand notice under NI Act s.138(b) through an advocate, by registered "
                       "post with acknowledgment and also by email and WhatsApp",
             "legal_basis": "NI Act s.138 proviso (b)",
             "deadline_or_timing": "On or before 3 January 2027 (send by 20 December 2026 to be safe)",
             "risk": "Missing the date ends the s.138 remedy on this cheque"},
            {"action": "Preserve the electronic evidence: keep the phone, export the chats with media, copy the "
                       "recording, record hash values, prepare the BSA s.63 certificate and a transcript",
             "legal_basis": "BSA s.63", "deadline_or_timing": "Now",
             "risk": "Loss or alteration of the phone or recording weakens the cash claim"},
            {"action": "If Suresh does not pay within 15 days of receiving notice, file the s.138 complaint and ask "
                       "for interim compensation",
             "legal_basis": "NI Act ss.138, 142(2)(a), 143A",
             "deadline_or_timing": "Within one month after the 15 days expire",
             "risk": "A late complaint needs condonation of delay"},
            {"action": "In parallel, file a summary suit for Rs 4,00,000 with interest, and apply for attachment "
                       "before judgment if he is moving assets",
             "legal_basis": "CPC Order XXXVII; Order XXXVIII Rule 5",
             "deadline_or_timing": "After the notice period; well within limitation",
             "risk": "Court fee is payable; leave to defend may be sought on the cash part"},
        ],
        "evidence_to_preserve": ["Original dishonoured cheque and return memo", "Phone with WhatsApp chats and the recording",
                                 "Bank and UPI statements", "Proof of cash withdrawal for Rs 1,50,000, if any"],
        "documents_to_obtain": ["Certified bank statements for March and August 2026",
                                "Suresh's current residential and business address",
                                "Postal receipts and delivery proof of the notice"],
        "options_compared": [
            {"option": "NI Act s.138 complaint", "pros": ["Statutory presumption", "Strong pressure to pay",
                                                          "Interim compensation possible", "Compoundable"],
             "cons": ["Criminal courts can be slow", "Recovery is indirect, through compensation"]},
            {"option": "Order XXXVII summary suit", "pros": ["Defendant needs leave to defend",
                                                             "Decree directly enforceable"],
             "cons": ["Court fee", "Needs a notified court"]},
            {"option": "Cheating complaint (BNS 318(4))", "pros": ["Police involvement"],
             "cons": ["Weak on intention at the start", "High risk of quashing under BNSS s.528",
                      "May be seen as pressure tactics"]},
            {"option": "Settlement or Lok Adalat", "pros": ["Fast and cheap"], "cons": ["Needs Suresh's willingness"]},
        ],
    },
    "clarifying_questions": [
        "Is there a bank record of Ravi withdrawing Rs 1,50,000 in cash around 12 March 2026, or a witness to the payment?",
        "Did Suresh ever describe the cheque as security, in writing or otherwise?",
        "Was any interest agreed?",
        "At which bank branch did Ravi deposit the cheque (this fixes the court for the s.138 complaint)?",
        "Does Suresh own property or run a business that could be attached?",
    ],
    "confidence": {
        "level": "medium",
        "gaps": ["The cash component rests on admissions, not a receipt", "Suresh's account of the cheque is not yet known"],
        "must_verify": ["Every section and citation above against the official text and the reported judgment",
                        "Whether the chosen court is notified for Order XXXVII suits",
                        "The current position on Income Tax Act s.269SS and enforceability of cash loans"],
    },
    "client_explainer": (
        "Your strongest step is the cheque that bounced. The law gives you 30 days from the day you got the bank's "
        "return slip to send Suresh a formal legal notice, so it must go out before 3 January 2027. If he still does "
        "not pay within 15 days of getting it, we can file a cheque-bounce case, where the court presumes the money "
        "was owed. At the same time we can file a fast-track civil case to recover the Rs 4,00,000 with interest. "
        "Your WhatsApp chats and the call recording are valuable: keep the phone safe and do not delete anything. "
        "We do not recommend a police complaint for cheating right now, because he repaid part of the money and "
        "keeps promising to pay, which courts usually treat as a civil matter."
    ),
}

SAMPLE_NOTE = ("SAMPLE ANALYSIS: invented facts, prepared to show how NyayaSathi works. The authorities are well "
               "established but were not retrieved by live search for this sample, so each is marked for "
               "verification. Verify everything before relying on it.")


def sample_analysis() -> tuple[dict, dict]:
    """Return (output, verification) for the sample, freshly copied."""
    output = normalize_output(copy.deepcopy(_ANALYSIS))
    verification = verify(output, [], SAMPLE_INPUT["offence_date"])
    verification["warnings"].insert(0, SAMPLE_NOTE)
    return output, verification
