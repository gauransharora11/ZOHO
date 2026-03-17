"""
AI Customer Support Engine
Classifies tickets, detects urgency, and generates professional responses.
"""

import re
from datetime import datetime

# ─── Category Keyword Mappings ───────────────────────────────────────────────

CATEGORY_KEYWORDS = {
    "Technical Issue": [
        "error", "crash", "bug", "not working", "broken", "fails", "failure",
        "glitch", "issue", "problem", "slow", "loading", "timeout", "freeze",
        "unresponsive", "down", "outage", "server", "api", "integration",
        "install", "update", "upgrade", "compatibility", "performance",
        "lag", "latency", "404", "500", "connection", "sync", "data loss",
        "corrupted", "display", "render", "mobile", "desktop", "browser"
    ],
    "Account Issue": [
        "login", "log in", "sign in", "signin", "password", "reset",
        "account", "locked", "access", "permission", "profile", "username",
        "email", "verify", "verification", "two-factor", "2fa", "mfa",
        "authentication", "deactivated", "suspended", "blocked", "register",
        "signup", "sign up", "forgot", "recover", "recovery", "credential"
    ],
    "Billing Issue": [
        "bill", "billing", "charge", "charged", "payment", "invoice",
        "refund", "subscription", "plan", "pricing", "price", "cost",
        "fee", "overcharged", "double charged", "credit card", "debit",
        "transaction", "receipt", "renewal", "cancel", "cancellation",
        "upgrade plan", "downgrade", "trial", "expired", "due", "overdue"
    ],
    "Bug Report": [
        "bug", "defect", "unexpected behavior", "reproduce", "steps to reproduce",
        "regression", "edge case", "inconsistent", "incorrect", "wrong output",
        "wrong result", "misaligned", "overflow", "truncated", "missing",
        "disappear", "phantom", "duplicate entry", "ui bug", "visual bug",
        "layout broken", "css issue", "javascript error", "console error"
    ],
    "General Inquiry": [
        "how to", "how do", "can i", "what is", "where is", "when",
        "question", "help", "guide", "tutorial", "documentation", "info",
        "information", "feature", "request", "suggestion", "feedback",
        "recommend", "support", "contact", "availability", "hours",
        "policy", "terms", "about", "learn", "explain"
    ]
}

# ─── Urgency Keyword Mappings ────────────────────────────────────────────────

URGENCY_KEYWORDS = {
    "high": [
        "urgent", "asap", "immediately", "critical", "emergency", "down",
        "outage", "blocked", "cannot access", "can't access", "locked out",
        "data loss", "security breach", "hacked", "compromised", "production",
        "live site", "customers affected", "revenue", "deadline", "legal"
    ],
    "medium": [
        "soon", "important", "need help", "frustrated", "annoying",
        "inconvenient", "workaround", "affecting", "multiple users",
        "recurring", "keeps happening", "several times", "days", "waiting"
    ],
    "low": [
        "question", "wondering", "curious", "when you get a chance",
        "no rush", "minor", "small", "suggestion", "feedback",
        "nice to have", "feature request", "cosmetic", "typo"
    ]
}

# ─── Escalation Triggers ─────────────────────────────────────────────────────

ESCALATION_KEYWORDS = [
    "payment", "refund", "charged", "billing dispute", "legal",
    "lawsuit", "attorney", "lawyer", "security breach", "hacked",
    "compromised", "fraud", "stolen", "identity theft", "gdpr",
    "data breach", "compliance", "regulatory", "credit card",
    "bank account", "financial", "unauthorized transaction"
]

# ─── Response Templates ──────────────────────────────────────────────────────

RESPONSE_TEMPLATES = {
    "Technical Issue": {
        "greeting": "Hello{name_part},\n\nThank you for reaching out to our technical support team.",
        "solutions": [
            "Please try the following steps to resolve the issue:\n\n1. Clear your browser cache and cookies\n2. Try using an incognito/private browsing window\n3. Ensure your browser is updated to the latest version\n4. Disable any browser extensions temporarily",
            "Here are some troubleshooting steps:\n\n1. Restart the application completely\n2. Check your internet connection stability\n3. Try accessing the service from a different device\n4. If the issue persists, please share any error messages you see",
        ],
        "closing": "If the problem continues after trying these steps, please reply with any error messages or screenshots so we can investigate further."
    },
    "Account Issue": {
        "greeting": "Hi{name_part},\n\nThank you for contacting us regarding your account.",
        "solutions": [
            "To resolve this, please try the following:\n\n1. Go to our login page and click \"Forgot Password\"\n2. Enter the email address associated with your account\n3. Check your inbox (and spam/junk folder) for the reset email\n4. Follow the link to create a new password",
            "Here's what you can do:\n\n1. Verify you're using the correct email address to log in\n2. Try resetting your password using the \"Forgot Password\" link\n3. Make sure Caps Lock is not enabled when entering your password",
        ],
        "closing": "If you're still unable to access your account, please provide your registered email address and we'll help you regain access right away."
    },
    "Billing Issue": {
        "greeting": "Hi{name_part},\n\nThank you for reaching out about your billing concern.",
        "solutions": [
            "This issue requires further review. I am escalating it to our support team. They will review your account and billing history to ensure everything is resolved accurately.",
        ],
        "closing": "A billing specialist will follow up with you within 24-48 hours. We appreciate your patience."
    },
    "Bug Report": {
        "greeting": "Hello{name_part},\n\nThank you for reporting this issue — your feedback helps us improve!",
        "solutions": [
            "We've logged this as a bug report and our development team will investigate. To help us resolve this faster, could you please confirm:\n\n1. The device/browser you're using\n2. Steps to reproduce the issue\n3. Any screenshots or screen recordings if possible",
        ],
        "closing": "We'll keep you updated on the progress. Thank you for helping us make our product better!"
    },
    "General Inquiry": {
        "greeting": "Hi{name_part},\n\nThanks for reaching out! We're happy to help.",
        "solutions": [
            "We'd love to assist you with your question. Based on your inquiry, here's some information that may help. If you need more specific details, feel free to ask!",
        ],
        "closing": "Don't hesitate to reach out if you have any more questions. We're always here to help!"
    }
}


def classify_ticket(subject: str, description: str) -> str:
    """Classify a support ticket into a category based on keyword matching."""
    text = f"{subject} {description}".lower()
    scores = {}

    for category, keywords in CATEGORY_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            # Use word boundary matching for more accurate results
            pattern = re.compile(r'\b' + re.escape(keyword) + r'\b', re.IGNORECASE)
            matches = pattern.findall(text)
            score += len(matches)
        scores[category] = score

    if all(v == 0 for v in scores.values()):
        return "General Inquiry"

    return max(scores, key=scores.get)


def detect_urgency(subject: str, description: str) -> str:
    """Detect the urgency level of a ticket."""
    text = f"{subject} {description}".lower()

    for level in ["high", "medium", "low"]:
        for keyword in URGENCY_KEYWORDS[level]:
            if keyword in text:
                return level

    return "medium"  # Default urgency


def _needs_escalation(subject: str, description: str) -> bool:
    """Check if the ticket involves payment, legal, or security issues."""
    text = f"{subject} {description}".lower()
    for keyword in ESCALATION_KEYWORDS:
        if keyword in text:
            return True
    return False


def _is_incomplete(subject: str, description: str) -> bool:
    """Check if the ticket has insufficient information."""
    subject = subject.strip()
    description = description.strip()

    if not subject and not description:
        return True
    if not description:
        return True
    if len(description.split()) < 3:
        return True

    return False


def generate_response(subject: str, description: str, category: str, urgency: str, user_name: str = "") -> str:
    """Generate an AI response based on ticket classification and urgency."""

    name_part = f" {user_name}" if user_name.strip() else ""

    # Handle incomplete tickets
    if _is_incomplete(subject, description):
        return (
            f"Hi{name_part},\n\n"
            "Thank you for reaching out! We'd love to help, but we need a bit more "
            "information to assist you effectively.\n\n"
            "Could you please provide:\n"
            "1. A detailed description of the issue you're experiencing\n"
            "2. Any error messages or screenshots if applicable\n"
            "3. When the issue started occurring\n\n"
            "This will help us resolve your concern as quickly as possible!"
        )

    # Handle escalation cases (billing, legal, security)
    if _needs_escalation(subject, description):
        return (
            f"Hi{name_part},\n\n"
            "Thank you for reaching out about this matter. "
            "This issue requires further review. I am escalating it to our "
            "specialized support team for careful handling.\n\n"
            "A team member will reach out to you within 24-48 hours with a "
            "resolution. If this is urgent, please call our support hotline "
            "for immediate assistance.\n\n"
            "We appreciate your patience and understanding."
        )

    # Standard response generation
    template = RESPONSE_TEMPLATES.get(category, RESPONSE_TEMPLATES["General Inquiry"])

    greeting = template["greeting"].format(name_part=name_part)
    solution = template["solutions"][0]
    closing = template["closing"]

    # Add urgency acknowledgment for high-priority tickets
    urgency_note = ""
    if urgency == "high":
        urgency_note = "\n\nWe understand this is urgent and are prioritizing your request."

    response = f"{greeting}{urgency_note}\n\n{solution}\n\n{closing}"

    return response


def process_ticket(subject: str, description: str, user_name: str = "") -> dict:
    """
    Process a support ticket end-to-end.
    Returns a dict with category, urgency, response, and metadata.
    """
    category = classify_ticket(subject, description)
    urgency = detect_urgency(subject, description)
    response = generate_response(subject, description, category, urgency, user_name)

    return {
        "category": category,
        "urgency": urgency,
        "response": response,
        "is_escalated": _needs_escalation(subject, description),
        "is_incomplete": _is_incomplete(subject, description),
        "processed_at": datetime.now().isoformat()
    }
