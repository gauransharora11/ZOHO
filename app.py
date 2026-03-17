"""
AI Customer Support Agent — Flask Server
"""

from flask import Flask, render_template, request, jsonify, redirect
from ai_engine import process_ticket
from datetime import datetime
import uuid
import requests as http_requests

app = Flask(__name__)

# ─── In-Memory Ticket Store ──────────────────────────────────────────────────
tickets = []

# ─── Zoho OAuth Config ───────────────────────────────────────────────────────
ZOHO_CLIENT_ID = "1000.UBPPBA21UBDAGOKT4HOC3XBXGCI6XP"
ZOHO_CLIENT_SECRET = "4b1ab394a4e497ecde34d777b932b480ab187566da"
ZOHO_REDIRECT_URI = "http://localhost:5000/callback"
ZOHO_DOMAIN = "in"


@app.route("/")
def index():
    """Serve the main UI."""
    return render_template("index.html")


@app.route("/auth")
def zoho_auth():
    """Redirect user to Zoho authorization page."""
    auth_url = (
        f"https://accounts.zoho.{ZOHO_DOMAIN}/oauth/v2/auth"
        f"?scope=Desk.tickets.ALL,Desk.contacts.READ"
        f"&client_id={ZOHO_CLIENT_ID}"
        f"&response_type=code"
        f"&access_type=offline"
        f"&redirect_uri={ZOHO_REDIRECT_URI}"
        f"&prompt=consent"
    )
    return redirect(auth_url)


@app.route("/callback")
def zoho_callback():
    """Handle OAuth callback — exchange code for refresh token."""
    code = request.args.get("code")
    if not code:
        return "<h2>❌ No authorization code received</h2>", 400

    # Exchange code for tokens
    token_url = f"https://accounts.zoho.{ZOHO_DOMAIN}/oauth/v2/token"
    data = {
        "code": code,
        "client_id": ZOHO_CLIENT_ID,
        "client_secret": ZOHO_CLIENT_SECRET,
        "redirect_uri": ZOHO_REDIRECT_URI,
        "grant_type": "authorization_code",
    }

    res = http_requests.post(token_url, data=data)
    token_data = res.json()

    if "refresh_token" in token_data:
        refresh_token = token_data["refresh_token"]

        # Save to config.py
        import re
        config_path = "config.py"
        with open(config_path, "r") as f:
            content = f.read()
        content = re.sub(
            r'ZOHO_REFRESH_TOKEN = ".*?"',
            f'ZOHO_REFRESH_TOKEN = "{refresh_token}"',
            content
        )
        with open(config_path, "w") as f:
            f.write(content)

        return f"""
        <div style="font-family: Inter, sans-serif; max-width: 600px; margin: 80px auto;
                    background: #111827; color: #f1f5f9; padding: 40px; border-radius: 16px;
                    text-align: center;">
            <h1 style="color: #10b981;">✅ Connected to Zoho Desk!</h1>
            <p style="color: #94a3b8; margin: 16px 0;">Refresh token has been saved to <code>config.py</code></p>
            <p style="color: #64748b; font-size: 14px;">You can now close this tab and run:</p>
            <code style="display: block; background: #0a0e17; padding: 12px; border-radius: 8px;
                         margin: 16px 0; color: #3b82f6;">python3 zoho_integration.py</code>
        </div>
        """
    else:
        error = token_data.get("error", "Unknown error")
        return f"""
        <div style="font-family: Inter, sans-serif; max-width: 600px; margin: 80px auto;
                    background: #111827; color: #f1f5f9; padding: 40px; border-radius: 16px;
                    text-align: center;">
            <h1 style="color: #ef4444;">❌ Authorization Failed</h1>
            <p style="color: #94a3b8;">{error}</p>
            <p style="color: #64748b;">Please try again: <a href="/auth" style="color: #3b82f6;">Retry</a></p>
        </div>
        """


@app.route("/api/tickets", methods=["POST"])
def create_ticket():
    """Submit a new ticket and get an auto-generated AI response."""
    data = request.get_json()

    subject = data.get("subject", "").strip()
    description = data.get("description", "").strip()
    user_name = data.get("user_name", "").strip()

    # Process through AI engine
    result = process_ticket(subject, description, user_name)

    ticket = {
        "id": str(uuid.uuid4())[:8],
        "subject": subject,
        "description": description,
        "user_name": user_name,
        "category": result["category"],
        "urgency": result["urgency"],
        "response": result["response"],
        "is_escalated": result["is_escalated"],
        "is_incomplete": result["is_incomplete"],
        "status": "escalated" if result["is_escalated"] else "resolved",
        "created_at": datetime.now().strftime("%b %d, %Y %I:%M %p"),
        "processed_at": result["processed_at"]
    }

    tickets.insert(0, ticket)  # newest first
    return jsonify(ticket), 201


@app.route("/api/tickets", methods=["GET"])
def get_tickets():
    """Retrieve all tickets."""
    return jsonify(tickets)


@app.route("/api/tickets/<ticket_id>", methods=["GET"])
def get_ticket(ticket_id):
    """Retrieve a single ticket by ID."""
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            return jsonify(ticket)
    return jsonify({"error": "Ticket not found"}), 404


if __name__ == "__main__":
    app.run(debug=True, port=5000)
