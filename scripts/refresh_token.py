#!/usr/bin/env python3
"""
Refresh Facebook long-lived user token and page access tokens.
Writes new_tokens.json with updated values for the GitHub Actions workflow to pick up.
"""

import os
import sys
import json
import requests

APP_ID = os.environ.get("APP_ID")
APP_SECRET = os.environ.get("APP_SECRET")
CURRENT_TOKEN = os.environ.get("CURRENT_TOKEN")

API_VERSION = "v24.0"

# Maps GitHub secret name -> Instagram Business Account ID
# Loaded from config.json — see config.example.json for format
import json as _json
from pathlib import Path as _Path

_config_file = _Path(__file__).parent.parent / "config.json"
if not _config_file.exists():
    print("❌ config.json not found. Copy config.example.json to config.json and fill it in.")
    sys.exit(1)

with open(_config_file) as _f:
    _config = _json.load(_f)

INSTAGRAM_ACCOUNT_IDS = {
    acc["secret_name"]: acc["instagram_id"]
    for acc in _config["accounts"]
}


def refresh_long_lived_token(user_token):
    """Exchange a user token for a new 60-day long-lived token"""
    r = requests.get(
        "https://graph.facebook.com/oauth/access_token",
        params={
            "grant_type": "fb_exchange_token",
            "client_id": APP_ID,
            "client_secret": APP_SECRET,
            "fb_exchange_token": user_token,
        }
    )
    data = r.json()
    if "access_token" in data:
        expires = data.get("expires_in", "unknown")
        print(f"✅ New user token obtained (expires in {expires}s / ~{int(expires) // 86400} days)")
        return data["access_token"]
    else:
        print(f"❌ Token refresh failed: {data}")
        return None


def get_page_tokens(user_token):
    """Get Facebook Page access tokens, matched to Instagram account IDs"""
    r = requests.get(
        f"https://graph.facebook.com/{API_VERSION}/me/accounts",
        params={
            "access_token": user_token,
            "fields": "id,name,access_token,instagram_business_account",
        }
    )
    data = r.json()

    if "data" not in data:
        print(f"⚠️  Could not fetch pages: {data}")
        return {}

    ig_id_to_secret = {v: k for k, v in INSTAGRAM_ACCOUNT_IDS.items()}
    page_tokens = {}

    for page in data["data"]:
        ig = page.get("instagram_business_account") or {}
        ig_id = ig.get("id")
        if ig_id and ig_id in ig_id_to_secret:
            secret_name = ig_id_to_secret[ig_id]
            page_tokens[secret_name] = page["access_token"]
            print(f"✅ Matched page '{page['name']}' → {secret_name}")

    return page_tokens


def main():
    if not all([APP_ID, APP_SECRET, CURRENT_TOKEN]):
        print("❌ Missing required env vars: APP_ID, APP_SECRET, CURRENT_TOKEN")
        sys.exit(1)

    print("🔄 Refreshing tokens...\n")

    new_user_token = refresh_long_lived_token(CURRENT_TOKEN)
    if not new_user_token:
        sys.exit(1)

    page_tokens = get_page_tokens(new_user_token)

    tokens = {"CURRENT_TOKEN": new_user_token, **page_tokens}

    with open("new_tokens.json", "w") as f:
        json.dump(tokens, f)

    print(f"\n✅ {len(tokens)} token(s) written to new_tokens.json")
    print("   Secrets to update: " + ", ".join(tokens.keys()))


if __name__ == "__main__":
    main()
