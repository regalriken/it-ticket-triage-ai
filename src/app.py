import streamlit as st
from sanitizer import sanitizeTicketText
from classifier import classifyWithLlm, applyEscalationRules, processTickets
from notifier import sendDiscordAlert

st.set_page_config(page_title="IT Ticket Triage AI", page_icon="🎫", layout="wide")

st.title("🎫 AI-Powered IT Help Desk Triage")
st.caption("ITIL 4 Classification • PII Redaction • Automated P1 Discord Escalation")

tabSingle, tabBatch = st.tabs(["Single Ticket Triage", "Batch Dataset Runner"])

# --- TAB 1: Interactive Single Ticket ---
with tabSingle:
    ticketId = st.text_input("Ticket ID", value="TKT-2027-0001")
    rawText = st.text_area(
        "Paste incoming user ticket:",
        height=150,
        placeholder="Example: Hi IT, I left my company laptop on the GO Train. My phone is 705-555-0199.",
    )
    sendAlert = st.checkbox("Send Discord alert if P1 Escalation is triggered", value=False)

    if st.button("Triage Ticket", type="primary"):
        if not rawText.strip():
            st.warning("Please enter a ticket description first.")
        else:
            cleanedText, redactions = sanitizeTicketText(rawText)
            aiResult = classifyWithLlm(cleanedText, ticketId)
            finalResult = applyEscalationRules(cleanedText, aiResult)
            finalResult["redactions_applied"] = redactions

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Category", finalResult["category"])
            col2.metric("Priority", finalResult["priority"])
            col3.metric("Confidence", f"{finalResult['confidence_score']:.0%}")
            col4.metric("P1 Escalation", "YES 🚨" if finalResult["escalation_flag"] else "No")

            if redactions:
                st.info(f"**PII Redacted:** {', '.join(redactions)}")
                st.code(cleanedText, language="text")

            if finalResult["human_review_required"]:
                st.warning("⚠️ **Human Review Required:** Flagged for Tier 1 technician approval.")

            st.subheader("Draft Reply (Human-in-the-Loop)")
            st.text_area("Edit before sending:", value=finalResult["draft_reply"], height=100)

            with st.expander("View Raw JSON Data Contract"):
                st.json(finalResult)

            if sendAlert and (finalResult["escalation_flag"] or finalResult["priority"] == "P1"):
                if sendDiscordAlert(finalResult):
                    st.success("Discord alert sent (or logged in DRY_RUN mode).")

# --- TAB 2: Batch Run from data/synthetic_tickets.json ---
with tabBatch:
    st.write("Run the full pipeline against `data/synthetic_tickets.json` and inspect results.")
    if st.button("Run Batch Triage"):
        results = processTickets("data/synthetic_tickets.json")
        st.success(f"Processed {len(results)} tickets -> saved to `output/triaged_results.json`")
        st.dataframe(
            [
                {
                    "Ticket ID": r["ticket_id"],
                    "Category": r["category"],
                    "Priority": r["priority"],
                    "Escalated": r["escalation_flag"],
                    "Human Review": r["human_review_required"],
                    "PII Redacted": ", ".join(r.get("redactions_applied", [])) or "None",
                }
                for r in results
            ],
            use_container_width=True,
        )