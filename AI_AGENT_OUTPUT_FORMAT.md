# AI Agent Output Format for Instagram Content

## Purpose
This document defines the exact output format AI agents must use when generating Instagram content for scheduling.

---

## Output Template

When generating content for Instagram, always output in this exact format:

```
=== INSTAGRAM POST ===
TYPE: [reel/image/carousel]
ACCOUNT: [account_1/account_2/account_3]
FILENAME: [exact filename of media]
POST_DATE: [YYYY-MM-DD]
POST_TIME_IST: [HH:MM]
CAPTION:
[caption text with hashtags]
=== END POST ===
```

---

## File Naming Convention

### Format
```
[account]_[date]_[sequence]_[brief-description].[extension]
```

### Examples
| Type | Filename |
|------|----------|
| Reel | `account1_20260215_01_your-content-description.mp4` |
| Image | `account2_20260215_01_your-content-description.jpg` |
| Carousel | `account3_20260215_01_your-content-description-1.jpg` |

### Rules
- **Lowercase** only
- **No spaces** - use hyphens `-`
- **Account prefix**: `account1`, `account2`, or `account3`
- **Date**: `YYYYMMDD` format
- **Sequence**: `01`, `02`, etc. for multiple posts same day
- **Description**: 2-4 words describing content
- **Extension**: `.mp4`, `.mov` for video; `.jpg`, `.png` for images

### Carousel Naming
For carousels, number each file in the set:
```
account3_20260215_01_your-content-description-1.jpg
account3_20260215_01_your-content-description-2.jpg
account3_20260215_01_your-content-description-3.jpg
account3_20260215_01_your-content-description-4.jpg
```

---

## Media Specifications

### Reels (Video)
| Property | Requirement |
|----------|-------------|
| Format | MP4 (preferred), MOV |
| Resolution | 1080x1920 (9:16 vertical) |
| Duration | 3 seconds - 15 minutes |
| Frame rate | 30fps recommended |
| File size | Max 1GB |
| Audio | Include audio track |

### Images
| Property | Requirement |
|----------|-------------|
| Format | JPG (preferred), PNG |
| Resolution | 1080x1350 (4:5) or 1080x1080 (1:1) |
| File size | Max 8MB |
| Color | sRGB color space |

### Carousel
| Property | Requirement |
|----------|-------------|
| Items | 2-10 images or videos |
| Consistency | Same aspect ratio for all items |
| Mix | Can combine images and videos |

---

## Field Specifications

### TYPE
| Value | Use When |
|-------|----------|
| `reel` | Video content (MP4, MOV) |
| `image` | Single image (JPG, PNG) |
| `carousel` | Multiple images/videos |

### ACCOUNT
Use the account key defined in your `config.json`. Examples:
| Value | Description |
|-------|-------------|
| `ACCOUNT_1_TOKEN` | Your first Instagram account |
| `ACCOUNT_2_TOKEN` | Your second Instagram account |

### FILENAME
- Use exact filename following naming convention above
- For carousel: separate with `|` (pipe)
- Examples:
  - `account1_20260215_01_your-content-description.mp4`
  - `account3_20260215_01_debug-1.jpg|account3_20260215_01_debug-2.jpg|account3_20260215_01_debug-3.jpg`

### POST_DATE
- Format: `YYYY-MM-DD`
- Example: `2026-02-15`

### POST_TIME_IST
- Format: `HH:MM` (24-hour)
- Timezone: IST (Indian Standard Time)
- Example: `14:30` (2:30 PM)

### CAPTION
- Can include emojis
- Include relevant hashtags (5-15 recommended)
- Max 2200 characters
- Line breaks allowed
- CTA (Call to Action) encouraged

---

## Complete Examples

### Example 1: Reel

**File to save:**
```
account1_20260215_01_your-content-description.mp4
```

**Output format:**
```
=== INSTAGRAM POST ===
TYPE: reel
ACCOUNT: account_1
FILENAME: account1_20260215_01_your-content-description.mp4
POST_DATE: 2026-02-15
POST_TIME_IST: 14:30
CAPTION:
When the SCIM sync finally works after 47 attempts 😅

You know the feeling 💀

Drop a 🙌 if you've been there

#scim #identity #iam #techhumor #devlife #sysadmin #okta #azure
=== END POST ===
```

---

### Example 2: Single Image

**File to save:**
```
account3_20260217_01_your-content-description.jpg
```

**Output format:**
```
=== INSTAGRAM POST ===
TYPE: image
ACCOUNT: account_3
FILENAME: account3_20260217_01_your-content-description.jpg
POST_DATE: 2026-02-17
POST_TIME_IST: 09:00
CAPTION:
Monday standups be like... 🙃

Tag a dev who does this 👇

#developerhumor #coding #programmingmemes #standup #agile #techcomics
=== END POST ===
```

---

### Example 3: Carousel

**Files to save:**
```
account2_20260218_01_your-content-description-1.jpg
account2_20260218_01_your-content-description-2.jpg
account2_20260218_01_your-content-description-3.jpg
account2_20260218_01_your-content-description-4.jpg
```

**Output format:**
```
=== INSTAGRAM POST ===
TYPE: carousel
ACCOUNT: account_2
FILENAME: account2_20260218_01_your-content-description-1.jpg|account2_20260218_01_your-content-description-2.jpg|account2_20260218_01_your-content-description-3.jpg|account2_20260218_01_your-content-description-4.jpg
POST_DATE: 2026-02-18
POST_TIME_IST: 18:00
CAPTION:
The 4 stages of debugging 👨‍💻

Swipe to see the journey →

Which stage are you at today? Comment below 👇

#debugging #coding #developer #programminghumor #devlife #softwareengineer
=== END POST ===
```

---

## Batch Output

When generating multiple posts, separate each with a blank line:

```
=== INSTAGRAM POST ===
TYPE: reel
ACCOUNT: account_1
FILENAME: account1_20260215_01_your-content-description.mp4
POST_DATE: 2026-02-15
POST_TIME_IST: 09:00
CAPTION:
First caption here #hashtags
=== END POST ===

=== INSTAGRAM POST ===
TYPE: image
ACCOUNT: account_2
FILENAME: account2_20260215_01_your-content-description.jpg
POST_DATE: 2026-02-15
POST_TIME_IST: 14:30
CAPTION:
Second caption here #hashtags
=== END POST ===
```

---

## Folder Structure for Deliverables

When preparing content, organize files as:

```
content_delivery_YYYYMMDD/
├── media/
│   ├── account1_20260215_01_your-content.mp4
│   ├── account2_20260215_01_your-content-description.jpg
│   └── account3_20260215_01_debug-1.jpg
│   └── account3_20260215_01_debug-2.jpg
│   └── account3_20260215_01_debug-3.jpg
└── schedule.txt
    (contains all === INSTAGRAM POST === blocks)
```

---

## Content Guidelines by Account

### @account1
- **Tone:** Playful, relatable humor
- **Topics:** SCIM, identity management, SSO, provisioning
- **Style:** Memes, trending audio, relatable moments
- **Hashtags:** #scim #identity #iam #sso #okta #azure #techhumor

### @the_account_2
- **Tone:** Edgy, dark humor, dev frustration
- **Topics:** Debugging, late nights, tech struggles
- **Style:** Raw, unfiltered dev life moments
- **Hashtags:** #devlife #coding #debugging #programmer #techhumor

### @the_account_3
- **Tone:** Comic strip style, visual humor
- **Topics:** IT life, office situations, tech observations
- **Style:** Sequential panels, visual storytelling
- **Hashtags:** #techcomics #developerhumor #itlife #programmingmemes

---

## Optimal Posting Times (IST)

| Day | Best Times |
|-----|------------|
| Monday-Friday | 09:00, 12:30, 18:00, 21:00 |
| Saturday | 10:00, 14:00, 20:00 |
| Sunday | 11:00, 17:00, 20:00 |

---

## Hashtag Bank

### SCIM/Identity
```
#scim #identity #iam #sso #okta #azure #onelogin #identitymanagement #provisioning #deprovisioning #userlifecycle #accessmanagement #zerotrust
```

### Developer/Tech
```
#developer #coding #programming #devlife #techhumor #softwaredeveloper #webdev #coder #programmingmemes #debugging #100daysofcode
```

### IT/SysAdmin
```
#sysadmin #itlife #techsupport #devops #cloudcomputing #infrastructure #ithumor #techproblems #linux #aws
```

---

## Validation Checklist

Before submitting output, verify:

### File Naming
- [ ] Follows naming convention: `[account]_[date]_[seq]_[desc].[ext]`
- [ ] Lowercase only
- [ ] No spaces (use hyphens)
- [ ] Correct extension (.mp4, .jpg, etc.)

### Output Format
- [ ] TYPE is one of: reel, image, carousel
- [ ] ACCOUNT is one of: account_1, account_2, account_3
- [ ] FILENAME matches saved file exactly
- [ ] POST_DATE is in YYYY-MM-DD format
- [ ] POST_TIME_IST is in HH:MM 24-hour format

### Caption
- [ ] Includes 5-15 relevant hashtags
- [ ] Under 2200 characters
- [ ] Has a CTA (call to action)
- [ ] Matches account tone/style

### Media
- [ ] Correct resolution for type
- [ ] File size within limits
- [ ] Video has audio (for reels)
