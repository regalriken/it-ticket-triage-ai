import re

PATTERNS = {
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "PHONE": r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b",
    "IPV4": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "PASSWORD_HINT": r"(?i)(?:password|passwd|pwd|pass)\s*[:=]\s*\S+",
    "CREDIT_CARD": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
}


def sanitizeTicketText(rawText: str) -> tuple[str, list[str]]:
    """Redacts sensitive PII and credential patterns before LLM API calls."""
    cleanedText = rawText
    redactionsApplied = []

    for label, pattern in PATTERNS.items():
        if re.search(pattern, cleanedText):
            if label == "PASSWORD_HINT":
                cleanedText = re.sub(
                    r"(?i)(password|passwd|pwd|pass)\s*[:=]\s*\S+",
                    r"\1: [REDACTED_SECRET]",
                    cleanedText,
                )
            else:
                cleanedText = re.sub(pattern, f"[REDACTED_{label}]", cleanedText)
            redactionsApplied.append(label)

    return cleanedText, redactionsApplied


if __name__ == "__main__":
    sampleTicket = (
        "Hi IT, I can't connect to VPN from 192.168.10.45. "
        "My email is jane.doe@example.com, phone 705-555-0199, "
        "and my password: SuperSecret123!"
    )
    sanitized, found = sanitizeTicketText(sampleTicket)
    print("Redactions applied:", found)
    print("Sanitized text:", sanitized)