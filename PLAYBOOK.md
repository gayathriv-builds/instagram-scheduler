# Instagram Scheduler — Playbook

## What This Does

Automatically posts images, reels, and carousels to multiple Instagram Business accounts via the Meta Graph API. Fully GitHub Actions powered — no server needed. Token refresh runs automatically every ~20 days.

---

## How It Works

```
content_queue.csv          (you add posts here)
        ↓
process-queue.yml          (GitHub Action, runs hourly)
        ↓
scripts/process_queue.py   (looks up media URLs in ImageKit, writes schedule.csv)
        ↓
schedule.csv               (auto-generated queue with media URLs resolved)
        ↓
post-content.yml           (GitHub Action, runs every 15 min)
        ↓
scripts/post_content.py    (posts due content to Instagram via Meta Graph API)
        ↓
Instagram                  (post goes live)
```

Token refresh runs separately on the 1st and 21st of each month:
```
refresh-token.yml → scripts/refresh_token.py → updates GitHub Secrets automatically
```

---

## File Map

| File | Purpose |
|------|---------|
| `scripts/post_content.py` | Posts content from `schedule.csv` to Instagram |
| `scripts/process_queue.py` | Resolves ImageKit media URLs, writes to `schedule.csv` |
| `scripts/refresh_token.py` | Refreshes Facebook user token + page tokens |
| `scripts/batch_schedule.py` | Batch scheduling utility |
| `scripts/schedule_post.py` | Schedule a single post |
| `config.json` | Account definitions (copy from `config.example.json`) |
| `config.example.json` | Template |
| `content_queue.csv` | Where you add posts to schedule |
| `schedule.csv` | Auto-generated — do not edit manually |
| `.github/workflows/refresh-token.yml` | Cron: 1st and 21st of month |
| `.github/workflows/process-queue.yml` | Cron: every hour |
| `.github/workflows/post-content.yml` | Cron: every 15 minutes |
| `.env.example` | Template for local development |
| `requirements.txt` | Python deps |

---

## Setup From Scratch

### Step 1: Facebook App Setup

1. Go to [developers.facebook.com](https://developers.facebook.com)
2. Create a new app → **Business** type
3. Add products: **Instagram Graph API** and **Facebook Login**
4. Settings → Basic: copy **App ID** and **App Secret**
5. In App Review → Permissions, request: `instagram_basic`, `instagram_content_publish`, `pages_read_engagement`, `pages_show_list`

### Step 2: Connect Instagram Accounts

Each Instagram account must be:
- An **Instagram Business** or **Creator** account
- Linked to a **Facebook Page** (done in Instagram settings → Link to Facebook)

### Step 3: Get a Long-Lived User Token

1. Use the [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Select your app, generate a user token with these permissions:
   - `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`
3. Exchange for long-lived token:
   ```
   GET https://graph.facebook.com/oauth/access_token
     ?grant_type=fb_exchange_token
     &client_id=YOUR_APP_ID
     &client_secret=YOUR_APP_SECRET
     &fb_exchange_token=YOUR_SHORT_TOKEN
   ```
4. Save this as `CURRENT_TOKEN` in GitHub Secrets

### Step 4: Get Instagram Account IDs

For each account:
```
GET https://graph.facebook.com/v24.0/me/accounts
  ?access_token=YOUR_LONG_LIVED_TOKEN
  &fields=id,name,instagram_business_account
```
Note the `instagram_business_account.id` for each page.

### Step 5: Configure accounts

```bash
cp config.example.json config.json
```

```json
{
  "accounts": [
    {
      "secret_name": "ACCOUNT_1_TOKEN",
      "instagram_id": "17841480000000000"
    }
  ]
}
```

- `secret_name` — name of the GitHub Secret that holds this account's page access token
- `instagram_id` — the Instagram Business Account ID (from Step 4)

### Step 6: Set Up ImageKit

1. Create account at [imagekit.io](https://imagekit.io)
2. Upload your media files there
3. Get your **Private API Key** from ImageKit dashboard

### Step 7: Set Up GitHub Secrets

Go to repo → **Settings → Secrets and variables → Actions**:

| Secret | Value |
|--------|-------|
| `APP_ID` | Facebook App ID |
| `APP_SECRET` | Facebook App Secret |
| `CURRENT_TOKEN` | Long-lived user token (from Step 3) |
| `ACCOUNT_1_TOKEN` | Page access token (one per account) |
| `IMAGEKIT_PRIVATE_KEY` | ImageKit private key |
| `GH_PAT` | GitHub PAT with `repo` + `workflow` scopes |

**How to get page access tokens:** After getting the long-lived user token, run:
```
GET https://graph.facebook.com/v24.0/me/accounts
  ?access_token=CURRENT_TOKEN
  &fields=name,access_token,instagram_business_account
```
Each page has its own `access_token` — that's the page access token.

### Step 8: Enable GitHub Actions

1. Go to the **Actions** tab → enable workflows
2. Run **Refresh Instagram Token** manually once to verify it works
3. Check that it updates `CURRENT_TOKEN` and the account tokens in Secrets

---

## Adding Content

Edit `content_queue.csv`:

```csv
filename,account,caption,post_date,post_time,processed
my-video.mp4,ACCOUNT_1_TOKEN,"Caption text #hashtags",2026-03-01,09:00,false
img1.jpg|img2.jpg,ACCOUNT_1_TOKEN,"Carousel caption 👉",2026-03-02,14:30,false
```

- `filename` — exact filename as uploaded to ImageKit
- `account` — matches `secret_name` in config.json
- `post_date` / `post_time` — in **UTC**
- Carousel: pipe-separate multiple filenames (`img1.jpg|img2.jpg|img3.jpg`)
- `processed` — leave as `false`; script sets to `true` after scheduling

---

## Media Requirements

| Type | Format | Resolution | Notes |
|------|--------|-----------|-------|
| Image | JPG, PNG | 1080×1350 or 1080×1080 | Max 8MB |
| Reel | MP4 | 1080×1920 (9:16) | 3 sec – 15 min, max 1GB |
| Carousel | JPG/PNG or MP4 | same as above | 2–10 items, pipe-separated filenames |

---

## Local Development

```bash
pip install -r requirements.txt
cp config.example.json config.json   # fill in your account IDs
cp .env.example .env                  # fill in tokens
source .env
python scripts/process_queue.py
python scripts/post_content.py
```

---

## Key Learnings & Gotchas

### Meta API
- API version: **v24.0** — update when Meta deprecates older versions
- Instagram ID ≠ Facebook Page ID — you need the `instagram_business_account.id`
- Posting uses **Page access tokens**, not the user token
- Two-step publish for Reels/images: (1) create media container, (2) publish it

### Tokens
- Long-lived user token expires in **60 days** — hence automation on 1st and 21st
- Page access tokens are derived from the user token — refreshing user token refreshes them
- If you ever get `OAuthException: Session has expired`, re-generate `CURRENT_TOKEN` manually and update the secret, then the next scheduled refresh will take over
- `refresh_token.py` matches Facebook Pages to Instagram accounts by comparing Instagram Business Account IDs — these are hardcoded in the script via `config.json`

### GitHub Actions
- The `GH_PAT` secret must have **`repo` + `workflow` scopes** — `repo` alone is not enough to push workflow files
- `process-queue.yml` commits CSV changes back to the repo — normal for this setup
- If a workflow is stuck, check the Actions tab and manually trigger it

### ImageKit
- Media files must be uploaded to ImageKit **before** adding to the CSV
- `process_queue.py` calls the ImageKit API to get the full URL for each filename
- If a file isn't found in ImageKit, the row stays unprocessed (safe)

### Common Errors
| Error | Fix |
|-------|-----|
| `OAuthException: (#200) Requires extended permission` | Re-check app permissions in Facebook App Review |
| `Media not ready` | Wait a few seconds after container creation; video processing takes time |
| `Invalid user token` | `CURRENT_TOKEN` expired — manually refresh and update the secret |
| Workflow not running | Check Actions tab, re-enable if disabled, check cron syntax |
| `refusing to allow a PAT to create workflow` | PAT needs `workflow` scope, not just `repo` |

---

## When Replicating on a New Machine / New Account

1. Clone the repo
2. Repeat Steps 1–8 above with new Facebook App and Instagram accounts
3. Update `config.json` with new `instagram_id` values
4. Update all GitHub Secrets with new tokens
5. Recreate the `.github/workflows/` files from the section below
6. Run the token refresh workflow once manually to verify
7. Upload media to ImageKit, add rows to `content_queue.csv`

---

## GitHub Actions Workflow Files

> If the `.github/workflows/` folder is missing, recreate these three files exactly.
> The `post-content.yml` env vars must match the `secret_name` values in your `config.json`.

### `.github/workflows/refresh-token.yml`

```yaml
name: Refresh Instagram Token

on:
  schedule:
    # Runs on the 1st and 21st of every month at 9am UTC
    - cron: '0 9 1,21 * *'
  workflow_dispatch:

jobs:
  refresh:
    runs-on: ubuntu-latest
    permissions:
      contents: read

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install requests

      - name: Refresh tokens
        env:
          APP_ID: ${{ secrets.APP_ID }}
          APP_SECRET: ${{ secrets.APP_SECRET }}
          CURRENT_TOKEN: ${{ secrets.CURRENT_TOKEN }}
        run: python scripts/refresh_token.py

      - name: Update GitHub secrets
        env:
          GH_TOKEN: ${{ secrets.GH_PAT }}
        run: |
          python - <<'EOF'
          import json, subprocess, sys

          with open("new_tokens.json") as f:
              tokens = json.load(f)

          failed = []
          for name, value in tokens.items():
              result = subprocess.run(
                  ["gh", "secret", "set", name, "--body", value],
                  capture_output=True, text=True
              )
              if result.returncode == 0:
                  print(f"✅ Updated: {name}")
              else:
                  print(f"❌ Failed: {name} — {result.stderr.strip()}")
                  failed.append(name)

          if failed:
              print(f"\n⚠️  Some secrets could not be updated: {failed}")
              print("Update them manually in Settings → Secrets → Actions")
              sys.exit(1)
          EOF

      - name: Clean up token file
        if: always()
        run: rm -f new_tokens.json
```

---

### `.github/workflows/process-queue.yml`

```yaml
name: Process Content Queue

on:
  schedule:
    # Runs every hour to move new queue entries into schedule.csv
    - cron: '0 * * * *'
  workflow_dispatch:

jobs:
  process:
    runs-on: ubuntu-latest
    permissions:
      contents: write

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install requests

      - name: Process queue
        env:
          IMAGEKIT_PRIVATE_KEY: ${{ secrets.IMAGEKIT_PRIVATE_KEY }}
        run: python scripts/process_queue.py

      - name: Commit updated files
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add content_queue.csv schedule.csv
          git diff --staged --quiet || git commit -m "Process queue [$(date -u '+%Y-%m-%d %H:%M')] [skip ci]"
          git push
```

---

### `.github/workflows/post-content.yml`

```yaml
name: Post Scheduled Content

on:
  schedule:
    # Runs every 15 minutes to check for due posts
    - cron: '*/15 * * * *'
  workflow_dispatch:

jobs:
  post:
    runs-on: ubuntu-latest
    permissions:
      contents: write

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install requests

      - name: Post due content
        env:
          # Add one line per account — name must match secret_name in config.json
          ACCOUNT_1_TOKEN: ${{ secrets.ACCOUNT_1_TOKEN }}
          ACCOUNT_2_TOKEN: ${{ secrets.ACCOUNT_2_TOKEN }}
          SCHEDULE_FILE: schedule.csv
        run: python scripts/post_content.py

      - name: Commit updated schedule
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add schedule.csv
          git diff --staged --quiet || git commit -m "Mark posts as published [$(date -u '+%Y-%m-%d %H:%M')] [skip ci]"
          git push
```

> **Note:** In `post-content.yml`, the `env:` block must list every account secret from your `config.json`.
> If you have 3 accounts with secret names `ACCOUNT_1_TOKEN`, `ACCOUNT_2_TOKEN`, `ACCOUNT_3_TOKEN`,
> add all three. The script reads `config.json` and uses `os.environ.get(secret_name)` to get each token.
