# Instagram Content Scheduler

Automatically posts images, reels, and carousels to multiple Instagram accounts via GitHub Actions. Token refresh runs automatically every ~50 days.

## Features

- Multi-account support (configure any number of Instagram accounts)
- Supports images, reels, and carousels
- CSV-based content queue — no code needed to add posts
- ImageKit integration for media hosting
- Automatic token refresh via GitHub Actions
- AI agent compatible — includes output format spec for LLM-generated content

---

## Setup

### Step 1: Configure accounts

```bash
cp config.example.json config.json
```

Edit `config.json` with your Instagram account details:

```json
{
  "accounts": [
    {
      "secret_name": "ACCOUNT_1_TOKEN",
      "instagram_id": "YOUR_INSTAGRAM_BUSINESS_ACCOUNT_ID"
    }
  ]
}
```

### Step 2: Add GitHub Secrets

Go to your repo → **Settings** → **Secrets and variables** → **Actions**

| Secret | Description |
|--------|-------------|
| `APP_ID` | Facebook App ID |
| `APP_SECRET` | Facebook App Secret |
| `CURRENT_TOKEN` | Long-lived user token (60-day, auto-refreshed) |
| `ACCOUNT_1_TOKEN` | Page access token (one per account in config.json) |
| `IMAGEKIT_PRIVATE_KEY` | ImageKit private key |
| `GH_PAT` | GitHub PAT with `repo` + `secrets:write` scope |

### Step 3: Enable Workflows

Go to **Actions** tab → enable workflows if prompted → run **Refresh Instagram Token** to verify.

---

## How It Works

```
content_queue.csv → process-queue.yml → schedule.csv → post-content.yml → Instagram
```

| Workflow | Schedule | What it does |
|----------|----------|--------------|
| **Refresh Instagram Token** | 1st & 21st of month | Refreshes 60-day token, auto-updates secrets |
| **Process Content Queue** | Every hour | Looks up media in ImageKit, writes to schedule.csv |
| **Post Scheduled Content** | Every 15 minutes | Publishes due posts to Instagram |

---

## Adding Content

Edit `content_queue.csv`:

```csv
filename,account,caption,post_date,post_time,processed
video.mp4,ACCOUNT_1_TOKEN,"Your caption #hashtags",2026-03-01,09:00,false
img1.jpg|img2.jpg,ACCOUNT_1_TOKEN,"Carousel! 👉",2026-03-02,14:30,false
```

All times in **UTC**.

---

## Media Requirements

Upload media to ImageKit before scheduling.

| Type | Format | Max Size | Notes |
|------|--------|----------|-------|
| Image | JPG, PNG | 8MB | 1080x1350 or 1080x1080 |
| Reel | MP4, MOV | 1GB | 1080x1920 (9:16), 3s–15min |
| Carousel | JPG/PNG/MP4 | — | 2–10 items, pipe-separated filenames |

---

## Local Development

```bash
pip install -r requirements.txt
cp config.example.json config.json
cp .env.example .env
# Fill in both files, then:
source .env
python scripts/process_queue.py
```
