import json
import os
from sanitizer import sanitizeTicketText
from notifier import sendDiscordAlert

VALID_CATEGORIES = {
    "Access/IAM",
    "Network/VPN",
    "Hardware",
    "Software/SaaS",
    "Security/Phishing",
}


def applyEscalationRules(ticketText: str, aiResult: dict) -> dict:
    """Enforces hard-coded ITIL 4 safety overrides on top of AI predictions."""
    lowerText = ticketText.lower()
    forceP1Keywords = [
        "phishing",
        "credential",
        "ransomware",
        "malware",
        "stolen",
        "lost my company laptop",
        "left my company laptop",
        "entire floor",
        "entire 3rd floor",
        "org-wide",
        "outage",
    ]

    if any(keyword in lowerText for keyword in forceP1Keywords):
        aiResult["priority"] = "P1"
        aiResult["escalation_flag"] = True
        aiResult["human_review_required"] = True

    if aiResult.get("confidence_score", 0.0) < 0.70:
        aiResult["human_review_required"] = True

    return aiResult


def classifyWithLlm(cleanedText: str, ticketId: str) -> dict:
    """
    Placeholder for LLM API call (e.g., Gemini API).
    Returns a schema-compliant mock classification for offline testing.
    """
    lowerText = cleanedText.lower()

    if "phish" in lowerText or "verify" in lowerText or "laptop" in lowerText:
        category, impact, urgency, priority, confidence = "Security/Phishing", "High", "High", "P1", 0.95
    elif "wi-fi" in lowerText or "vpn" in lowerText:
        category, impact, urgency, priority, confidence = "Network/VPN", "Medium", "High", "P2", 0.91
    elif "mfa" in lowerText or "access" in lowerText or "password" in lowerText:
        category, impact, urgency, priority, confidence = "Access/IAM", "Low", "High", "P3", 0.90
    elif "printer" in lowerText or "dock" in lowerText or "screen" in lowerText:
        category, impact, urgency, priority, confidence = "Hardware", "Low", "Low", "P4", 0.88
    elif "broken" in lowerText and len(cleanedText.split()) < 8:
        category, impact, urgency, priority, confidence = "Software/SaaS", "Low", "Low", "P4", 0.52
    else:
        category, impact, urgency, priority, confidence = "Software/SaaS", "Low", "Low", "P4", 0.80

    return {
        "ticket_id": ticketId,
        "category": category,
        "impact": impact,
        "urgency": urgency,
        "priority": priority,
        "confidence_score": confidence,
        "escalation_flag": False,
        "human_review_required": False,
        "summary": cleanedText[:120],
        "missing_info_questions": ["Could you share any exact error message or screenshot?"],
        "draft_reply": (
            f"Hi there, thank you for contacting IT Support. Your ticket ({ticketId}) has been "
            f"logged under {category} ({priority}). A technician is reviewing this and will follow up shortly."
        ),
    }


def processTickets(datasetPath: str = "data/synthetic_tickets.json") -> list[dict]:
    """Loads synthetic tickets, sanitizes PII, classifies, applies rules, and notifies."""
    with open(datasetPath, "r", encoding="utf-8") as fileHandle:
        tickets = json.load(fileHandle)

    results = []
    for ticket in tickets:
        ticketId = ticket["ticket_id"]
        cleanedText, redactions = sanitizeTicketText(ticket["raw_text"])

        aiResult = classifyWithLlm(cleanedText, ticketId)
        finalResult = applyEscalationRules(cleanedText, aiResult)
        finalResult["redactions_applied"] = redactions

        results.append(finalResult)
        if finalResult["escalation_flag"] or finalResult["priority"] == "P1":
            sendDiscordAlert(finalResult)

    os.makedirs("output", exist_ok=True)
    with open("output/triaged_results.json", "w", encoding="utf-8") as outFile:
        json.dump(results, outFile, indent=2)

    print(f"[DONE] Processed {len(results)} tickets -> output/triaged_results.json")
    return results


if __name__ == "__main__":
    processTickets()