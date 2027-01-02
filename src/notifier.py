import os
import requests
from dotenv import load_dotenv

load_dotenv()


def sendDiscordAlert(triagedTicket: dict) -> bool:
    """Sends a formatted triage summary to the configured Discord webhook."""
    webhookUrl = os.getenv("DISCORD_WEBHOOK_URL")
    dryRun = os.getenv("DRY_RUN", "true").lower() == "true"

    priority = triagedTicket.get("priority", "P4")
    category = triagedTicket.get("category", "Unknown")
    ticketId = triagedTicket.get("ticket_id", "N/A")
    summary = triagedTicket.get("summary", "No summary provided.")
    escalationFlag = triagedTicket.get("escalation_flag", False)
    draftReply = triagedTicket.get("draft_reply", "")

    header = "🚨 **P1 ESCALATION**" if escalationFlag or priority == "P1" else f"🎫 **Ticket Triaged ({priority})**"
    messageContent = (
        f"{header}\n"
        f"**Ticket ID:** `{ticketId}` | **Category:** `{category}`\n"
        f"**Summary:** {summary}\n"
        f"**Human Review Required:** `{triagedTicket.get('human_review_required', False)}`\n"
        f"**Draft Reply:**\n> {draftReply}"
    )

    if dryRun or not webhookUrl:
        print(f"[DRY RUN] Would send to Discord:\n{messageContent}\n")
        return True

    payload = {"username": "IT Triage Bot", "content": messageContent}
    response = requests.post(webhookUrl, json=payload, timeout=10)
    if response.status_code == 204:
        print(f"[OK] Sent Discord alert for {ticketId}")
        return True

    print(f"[ERROR] Discord webhook failed ({response.status_code}): {response.text}")
    return False