# 🤖 Zoho Desk Integration — Setup Guide

## Step 1: Create a Zoho API Client

1. Go to **[Zoho API Console](https://api-console.zoho.in/)** (use `.in` since you're in India)
2. Click **"Add Client"** → Choose **"Server-based Applications"**
3. Fill in:
   - **Client Name**: `Antigravity AI Agent`
   - **Homepage URL**: `http://localhost:5000`
   - **Redirect URI**: `http://localhost:5000/callback`
4. Click **Create** → Copy your **Client ID** and **Client Secret**

## Step 2: Get Your Org ID

1. Log in to **[Zoho Desk](https://desk.zoho.in/)**
2. Go to **Setup** (⚙️ gear icon) → **Developer Space** → **API**
3. Copy your **Org ID** from the top of the page

## Step 3: Generate a Refresh Token

Open this URL in your browser (replace `YOUR_CLIENT_ID`):

```
https://accounts.zoho.in/oauth/v2/auth?scope=Desk.tickets.ALL,Desk.contacts.READ&client_id=YOUR_CLIENT_ID&response_type=code&access_type=offline&redirect_uri=http://localhost:5000/callback&prompt=consent
```

1. Authorize the app → You'll be redirected to a URL with a `code=` parameter
2. Copy that code, then run this in terminal (replace the placeholders):

```bash
curl -X POST "https://accounts.zoho.in/oauth/v2/token" \
  -d "code=PASTE_CODE_HERE" \
  -d "client_id=YOUR_CLIENT_ID" \
  -d "client_secret=YOUR_CLIENT_SECRET" \
  -d "redirect_uri=http://localhost:5000/callback" \
  -d "grant_type=authorization_code"
```

3. Copy the **`refresh_token`** from the response

## Step 4: Update config.py

Open `config.py` and fill in all four values:

```python
ZOHO_CLIENT_ID = "1000.XXXXXXXXXXXX"
ZOHO_CLIENT_SECRET = "XXXXXXXXXXXXXXXX"
ZOHO_REFRESH_TOKEN = "1000.XXXXXXXXXXXX"
ZOHO_ORG_ID = "12345678"
```

## Step 5: Run the Auto-Responder

```bash
cd /Users/gauransharora/Documents/ZOHO
pip3 install requests
python3 zoho_integration.py
```

The agent will start polling every 30 seconds and automatically respond to new tickets! 🎉

## How It Works

```
New Ticket in Zoho Desk
        ↓
  Agent polls API (every 30s)
        ↓
  AI Engine classifies ticket
  (category + urgency)
        ↓
  Billing/Security? → Flag for human agent
  Everything else  → Auto-reply posted to ticket
```

## Testing

1. Create a test ticket in Zoho Desk manually
2. Watch the terminal — the agent should pick it up within 30 seconds
3. Check the ticket in Zoho Desk — the AI reply should appear as a comment
