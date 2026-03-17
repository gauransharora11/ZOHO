"""
Zoho Desk Configuration
Fill in your credentials below. See setup_guide.md for instructions.
"""

# ─── Zoho OAuth2 Credentials ────────────────────────────────────────────────
# Get these from https://api-console.zoho.com/
ZOHO_CLIENT_ID = "1000.UBPPBA21UBDAGOKT4HOC3XBXGCI6XP"
ZOHO_CLIENT_SECRET = "4b1ab394a4e497ecde34d777b932b480ab187566da"
ZOHO_REFRESH_TOKEN = "1000.1809b829ecdb6298dc199ccf047e57d2.71f569cc260b10bb71cf282c9491729c"

# ─── Zoho Desk Settings ─────────────────────────────────────────────────────
# Find your Org ID: Zoho Desk → Setup → Developer Space → API
ZOHO_ORG_ID = "60067489958"

# Your Zoho data center region
# Options: "com" (US), "eu" (Europe), "in" (India), "com.au" (Australia), "jp" (Japan)
ZOHO_DOMAIN = "in"

# ─── Polling Settings ───────────────────────────────────────────────────────
# How often to check for new tickets (in seconds)
POLL_INTERVAL = 30

# Only auto-respond to tickets with these statuses
RESPOND_TO_STATUSES = ["Open"]

# If True, escalated tickets get flagged but NOT auto-replied
SKIP_ESCALATED_REPLY = True
