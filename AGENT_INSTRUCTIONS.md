# Instagram Content Automation — Instructions

## Overview

This system automatically posts content to Instagram. Upload media to ImageKit, add a row to the content queue CSV, and it gets posted at the scheduled time.

---

## Quick Start (2 Steps)

### Step 1: Upload Media to ImageKit

1. Go to your ImageKit media library
2. Drag & drop your files (videos, images)
3. Note the **filename** (e.g., `video1.mp4`)

### Step 2: Add to Content Queue

Edit `content_queue.csv` and add a row:

```csv
filename,account,caption,post_date,post_time,processed
my_video.mp4,account_1,"Your caption here #hashtags",2026-03-01,09:00,false
```

**That's it!** The scheduled workflow will pick it up automatically.

---

## CSV Format

| Column | Description | Example |
|--------|-------------|---------|
| `filename` | Exact filename in ImageKit | `video1.mp4` |
| `account` | Account key from `config.json` | `account_1` |
| `caption` | Post caption (use quotes if it has commas) | `"Caption #tag"` |
| `post_date` | Date in YYYY-MM-DD (UTC) | `2026-03-01` |
| `post_time` | Time in HH:MM (UTC, 24hr) | `14:30` |
| `processed` | Always set to `false` | `false` |

---

## Content Types

### Single Image
```csv
photo.jpg,account_1,"Caption here",2026-03-01,09:00,false
```

### Reel (Video)
```csv
video.mp4,account_2,"Reel caption #reels",2026-03-01,14:30,false
```

### Carousel (Multiple Images/Videos)
Separate filenames with `|` (pipe):
```csv
img1.jpg|img2.jpg|img3.jpg,account_1,"Swipe through! 👉",2026-03-02,10:00,false
```

---

## Media Requirements

### Images
- Formats: JPG, PNG — Max: 8MB — Resolution: 1080x1350 or 1080x1080

### Videos (Reels)
- Formats: MP4, MOV — Duration: 3s–15min — Aspect ratio: 9:16 — Max: 1GB

### Carousels
- 2–10 items, can mix images and videos
