"""
Zoho Desk Integration — Auto-Responder
Polls Zoho Desk for new tickets, classifies them using the AI engine,
and posts automated responses back to the tickets.
"""

import requests
import time
import json
import sys
from datetime import datetime

from ai_engine import process_ticket
from config import (
    ZOHO_CLIENT_ID,
    ZOHO_CLIENT_SECRET,
    ZOHO_REFRESH_TOKEN,
    ZOHO_ORG_ID,
    ZOHO_DOMAIN,
    POLL_INTERVAL,
    RESPOND_TO_STATUSES,
    SKIP_ESCALATED_REPLY,
)

# ─── Zoho API URLs ──────────────────────────────────────────────────────────
ACCOUNTS_URL = f"https://accounts.zoho.{ZOHO_DOMAIN}/oauth/v2/token"
DESK_API_URL = f"https://desk.zoho.{ZOHO_DOMAIN}/api/v1"

# ─── State ───────────────────────────────────────────────────────────────────
access_token = None
processed_ticket_ids = set()


def get_access_token():
    """Refresh the OAuth2 access token using the refresh token."""
    global access_token

    params = {
        "refresh_token": ZOHO_REFRESH_TOKEN,
        "client_id": ZOHO_CLIENT_ID,
        "client_secret": ZOHO_CLIENT_SECRET,
        "grant_type": "refresh_token",
    }

    try:
        res = requests.post(ACCOUNTS_URL, params=params)
        res.raise_for_status()
        data = res.json()

        if "access_token" in data:
            access_token = data["access_token"]
            log("✅ Access token refreshed successfully")
            return True
        else:
            log(f"❌ Token refresh failed: {data}")
            return False

    except requests.RequestException as e:
        log(f"❌ Token refresh error: {e}")
        return False


def get_headers():
    """Return authorization headers for Zoho Desk API."""
    return {
        "Authorization": f"Zoho-oauthtoken {access_token}",
        "orgId": ZOHO_ORG_ID,
        "Content-Type": "application/json",
    }


def fetch_open_tickets():
    """Fetch tickets with 'Open' status from Zoho Desk."""
    try:
        params = {
            "status": ",".join(RESPOND_TO_STATUSES),
            "limit": 20,
            "sortBy": "createdTime",
        }

        res = requests.get(
            f"{DESK_API_URL}/tickets",
            headers=get_headers(),
            params=params,
        )

        if res.status_code == 401:
            log("🔄 Token expired, refreshing...")
            if get_access_token():
                return fetch_open_tickets()
            return []

        res.raise_for_status()
        data = res.json()
        return data.get("data", [])

    except requests.RequestException as e:
        log(f"❌ Error fetching tickets: {e}")
        return []


def get_ticket_detail(ticket_id):
    """Fetch full ticket details including description."""
    try:
        res = requests.get(
            f"{DESK_API_URL}/tickets/{ticket_id}",
            headers=get_headers(),
        )
        res.raise_for_status()
        return res.json()

    except requests.RequestException as e:
        log(f"❌ Error fetching ticket {ticket_id}: {e}")
        return None


def post_reply(ticket_id, content):
    """Post an AI-generated reply to a Zoho Desk ticket."""
    try:
        payload = {
            "content": content.replace("\n", "<br>"),
            "isPublic": True,
            "contentType": "html",
        }

        res = requests.post(
            f"{DESK_API_URL}/tickets/{ticket_id}/comments",
            headers=get_headers(),
            json=payload,
        )

        if res.status_code == 401:
            log("🔄 Token expired, refreshing...")
            if get_access_token():
                return post_reply(ticket_id, content)
            return False

        res.raise_for_status()
        log(f"   💬 Reply posted successfully to ticket #{ticket_id}")
        return True

    except requests.RequestException as e:
        log(f"   ❌ Error posting reply to ticket #{ticket_id}: {e}")
        return False


def update_ticket_status(ticket_id, status="Open"):
    """Update ticket status or add classification as a tag."""
    # We don't change status automatically — just log it
    pass


def add_ticket_tag(ticket_id, category, urgency):
    """Add AI classification tags to the ticket for agent visibility."""
    try:
        # Zoho Desk doesn't have a direct tag API on Standard,
        # but we can update the ticket's classification field
        payload = {
            "cf": {
                "cf_ai_category": category,
                "cf_ai_urgency": urgency,
            }
        }

        # This may fail if custom fields aren't set up — that's OK
        res = requests.patch(
            f"{DESK_API_URL}/tickets/{ticket_id}",
            headers=get_headers(),
            json=payload,
        )
        # Silently ignore errors for custom fields
    except Exception:
        pass


def process_zoho_ticket(ticket):
    """Process a single Zoho Desk ticket through the AI engine."""
    ticket_id = ticket.get("id")
    subject = ticket.get("subject", "")

    # Skip already processed tickets
    if ticket_id in processed_ticket_ids:
        return

    log(f"\n📩 New ticket detected: #{ticket_id}")
    log(f"   Subject: {subject}")

    # Get full ticket details for description
    detail = get_ticket_detail(ticket_id)
    if not detail:
        log(f"   ⚠️ Could not fetch details, skipping")
        return

    description = detail.get("description", "") or ""
    # Strip HTML tags from description
    import re
    description = re.sub(r'<[^>]+>', '', description).strip()

    contact_name = ""
    contact = detail.get("contact", {})
    if contact:
        contact_name = contact.get("firstName", "") or contact.get("lastName", "") or ""

    log(f"   Description: {description[:100]}...")
    log(f"   Contact: {contact_name or 'Unknown'}")

    # Process through AI engine
    result = process_ticket(subject, description, contact_name)

    log(f"   📊 Category: {result['category']}")
    log(f"   🔴 Urgency: {result['urgency']}")
    log(f"   🔒 Escalated: {result['is_escalated']}")

    # Post reply (skip auto-reply for escalated if configured)
    if result['is_escalated'] and SKIP_ESCALATED_REPLY:
        log(f"   ⚠️ Ticket requires escalation — skipping auto-reply")
        log(f"   📌 Flagged for human agent review")
    else:
        post_reply(ticket_id, result['response'])

    # Mark as processed
    processed_ticket_ids.add(ticket_id)
    log(f"   ✅ Ticket #{ticket_id} processed")


def log(message):
    """Print timestamped log message."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")


def validate_config():
    """Check that all required config values are set."""
    placeholders = ["YOUR_CLIENT_ID_HERE", "YOUR_CLIENT_SECRET_HERE",
                     "YOUR_REFRESH_TOKEN_HERE", "YOUR_ORG_ID_HERE"]

    issues = []
    if ZOHO_CLIENT_ID in placeholders:
        issues.append("ZOHO_CLIENT_ID")
    if ZOHO_CLIENT_SECRET in placeholders:
        issues.append("ZOHO_CLIENT_SECRET")
    if ZOHO_REFRESH_TOKEN in placeholders:
        issues.append("ZOHO_REFRESH_TOKEN")
    if ZOHO_ORG_ID in placeholders:
        issues.append("ZOHO_ORG_ID")

    if issues:
        log("❌ Configuration incomplete! Please fill in these values in config.py:")
        for item in issues:
            log(f"   → {item}")
        log("")
        log("📖 See setup_guide.md for step-by-step instructions.")
        return False

    return True


def main():
    """Main loop — polls Zoho Desk and processes new tickets."""
    print("=" * 60)
    print("  🤖 Antigravity AI — Zoho Desk Auto-Responder")
    print("=" * 60)
    print()

    # Validate configuration
    if not validate_config():
        sys.exit(1)

    # Get initial access token
    log("🔐 Authenticating with Zoho...")
    if not get_access_token():
        log("❌ Failed to authenticate. Check your credentials in config.py")
        sys.exit(1)

    log(f"⏱️  Polling every {POLL_INTERVAL} seconds for new tickets...")
    log("   Press Ctrl+C to stop\n")

    try:
        while True:
            tickets = fetch_open_tickets()

            if tickets:
                new_count = sum(1 for t in tickets if t.get("id") not in processed_ticket_ids)
                if new_count > 0:
                    log(f"📬 Found {new_count} new ticket(s) to process")

                for ticket in tickets:
                    process_zoho_ticket(ticket)
            else:
                log("📭 No new tickets")

            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\n")
        log("🛑 Auto-responder stopped.")
        log(f"📊 Total tickets processed this session: {len(processed_ticket_ids)}")


if __name__ == "__main__":
    main()
