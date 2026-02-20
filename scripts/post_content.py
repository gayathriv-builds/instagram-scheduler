#!/usr/bin/env python3
"""
Instagram Content Auto-Poster
Supports: Reels, Single Images, Carousels
Reads schedule.csv and posts content at scheduled times
"""

import csv
import json
import os
import sys
import time
import requests
from datetime import datetime
from pathlib import Path

# Account configurations — loaded from config.json
# Each account maps to an Instagram Business Account ID and a page access token env var.
# See config.example.json for the format.
_CONFIG_FILE = Path(__file__).parent.parent / "config.json"
if not _CONFIG_FILE.exists():
    print("❌ config.json not found. Copy config.example.json to config.json and fill it in.")
    sys.exit(1)

with open(_CONFIG_FILE) as _f:
    _config = json.load(_f)

ACCOUNTS = {
    acc["secret_name"]: {
        "instagram_id": acc["instagram_id"],
        "page_access_token": os.environ.get(acc["secret_name"])
    }
    for acc in _config["accounts"]
}

API_VERSION = "v24.0"
BASE_URL = f"https://graph.facebook.com/{API_VERSION}"


# =============================================================================
# API HELPERS
# =============================================================================

def create_image_container(instagram_id, image_url, caption, access_token, is_carousel_item=False):
    """Create a single image container"""
    url = f"{BASE_URL}/{instagram_id}/media"
    params = {
        "image_url": image_url,
        "access_token": access_token
    }

    if is_carousel_item:
        params["is_carousel_item"] = "true"
    else:
        params["caption"] = caption

    response = requests.post(url, params=params)
    data = response.json()

    if "id" in data:
        print(f"  ✅ Image container created: {data['id']}")
        return data["id"]
    else:
        print(f"  ❌ Failed to create image container: {data}")
        return None


def create_video_container(instagram_id, video_url, caption, access_token, media_type="REELS", is_carousel_item=False):
    """Create a video/reel container"""
    url = f"{BASE_URL}/{instagram_id}/media"
    params = {
        "video_url": video_url,
        "media_type": media_type,
        "access_token": access_token
    }

    if is_carousel_item:
        params["is_carousel_item"] = "true"
    else:
        params["caption"] = caption

    response = requests.post(url, params=params)
    data = response.json()

    if "id" in data:
        print(f"  ✅ Video container created: {data['id']}")
        return data["id"]
    else:
        print(f"  ❌ Failed to create video container: {data}")
        return None


def create_carousel_container(instagram_id, children_ids, caption, access_token):
    """Create a carousel container from child containers"""
    url = f"{BASE_URL}/{instagram_id}/media"
    params = {
        "media_type": "CAROUSEL",
        "children": ",".join(children_ids),
        "caption": caption,
        "access_token": access_token
    }

    response = requests.post(url, params=params)
    data = response.json()

    if "id" in data:
        print(f"  ✅ Carousel container created: {data['id']}")
        return data["id"]
    else:
        print(f"  ❌ Failed to create carousel container: {data}")
        return None


def check_container_status(container_id, access_token):
    """Check if the container is ready for publishing"""
    url = f"{BASE_URL}/{container_id}"
    params = {
        "fields": "status_code,status",
        "access_token": access_token
    }

    response = requests.get(url, params=params)
    data = response.json()
    return data.get("status_code"), data.get("status")


def wait_for_container(container_id, access_token, max_attempts=30):
    """Wait for container to be ready (video processing)"""
    print("  ⏳ Waiting for processing...")

    for attempt in range(max_attempts):
        status_code, status = check_container_status(container_id, access_token)

        if status_code == "FINISHED":
            print("  ✅ Processing complete!")
            return True
        elif status_code == "ERROR":
            print(f"  ❌ Processing failed: {status}")
            return False
        elif status_code == "IN_PROGRESS":
            print(f"     Processing... ({attempt + 1}/{max_attempts})")

        time.sleep(10)

    print("  ❌ Timeout waiting for processing")
    return False


def publish_container(instagram_id, container_id, access_token):
    """Publish any container type"""
    url = f"{BASE_URL}/{instagram_id}/media_publish"
    params = {
        "creation_id": container_id,
        "access_token": access_token
    }

    response = requests.post(url, params=params)
    data = response.json()

    if "id" in data:
        print(f"  ✅ Published! Media ID: {data['id']}")
        return data["id"]
    else:
        print(f"  ❌ Failed to publish: {data}")
        return None


# =============================================================================
# POST TYPE HANDLERS
# =============================================================================

def post_single_image(account, image_url, caption):
    """Post a single image"""
    print(f"\n{'='*50}")
    print(f"🖼️  Posting IMAGE to @{account['name']}")
    print(f"{'='*50}")

    container_id = create_image_container(
        account["instagram_id"],
        image_url,
        caption,
        account["page_access_token"]
    )
    if not container_id:
        return False

    # Images don't need processing wait, but let's check anyway
    time.sleep(2)

    media_id = publish_container(
        account["instagram_id"],
        container_id,
        account["page_access_token"]
    )
    return media_id is not None


def post_reel(account, video_url, caption):
    """Post a Reel"""
    print(f"\n{'='*50}")
    print(f"📹 Posting REEL to @{account['name']}")
    print(f"{'='*50}")

    container_id = create_video_container(
        account["instagram_id"],
        video_url,
        caption,
        account["page_access_token"],
        media_type="REELS"
    )
    if not container_id:
        return False

    if not wait_for_container(container_id, account["page_access_token"]):
        return False

    media_id = publish_container(
        account["instagram_id"],
        container_id,
        account["page_access_token"]
    )
    return media_id is not None


def post_carousel(account, media_urls, caption):
    """Post a carousel (multiple images/videos)"""
    print(f"\n{'='*50}")
    print(f"🎠 Posting CAROUSEL to @{account['name']}")
    print(f"    {len(media_urls)} items")
    print(f"{'='*50}")

    children_ids = []

    # Create child containers for each item
    for i, url in enumerate(media_urls):
        print(f"\n  Item {i+1}/{len(media_urls)}: {url[:50]}...")

        # Determine if image or video based on extension
        is_video = any(url.lower().endswith(ext) for ext in ['.mp4', '.mov', '.avi'])

        if is_video:
            container_id = create_video_container(
                account["instagram_id"],
                url,
                "",  # No caption for carousel items
                account["page_access_token"],
                media_type="VIDEO",
                is_carousel_item=True
            )
            if container_id:
                # Wait for video processing
                if not wait_for_container(container_id, account["page_access_token"]):
                    print(f"  ❌ Failed to process video item {i+1}")
                    continue
        else:
            container_id = create_image_container(
                account["instagram_id"],
                url,
                "",
                account["page_access_token"],
                is_carousel_item=True
            )

        if container_id:
            children_ids.append(container_id)
        else:
            print(f"  ❌ Failed to create container for item {i+1}")

    if len(children_ids) < 2:
        print("  ❌ Need at least 2 items for a carousel")
        return False

    print(f"\n  Creating carousel with {len(children_ids)} items...")

    # Create carousel container
    carousel_id = create_carousel_container(
        account["instagram_id"],
        children_ids,
        caption,
        account["page_access_token"]
    )
    if not carousel_id:
        return False

    # Wait a moment for carousel to be ready
    time.sleep(3)

    # Publish
    media_id = publish_container(
        account["instagram_id"],
        carousel_id,
        account["page_access_token"]
    )
    return media_id is not None


# =============================================================================
# MAIN SCHEDULER
# =============================================================================

def get_account(account_name):
    """Get account config with name added"""
    account = ACCOUNTS.get(account_name)
    if account:
        account = account.copy()
        account["name"] = account_name
    return account


def get_due_posts(schedule_file, time_window_minutes=15):
    """Find posts that are due within the time window"""
    due_posts = []
    now = datetime.utcnow()

    with open(schedule_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Skip already posted
            if row.get('posted', '').lower() == 'true':
                continue

            # Parse scheduled time
            try:
                scheduled_time = datetime.strptime(
                    f"{row['post_date']} {row['post_time']}",
                    "%Y-%m-%d %H:%M"
                )
            except (ValueError, KeyError) as e:
                print(f"⚠️ Invalid date/time in row: {row}")
                continue

            # Check if within window
            time_diff = (now - scheduled_time).total_seconds() / 60
            if -5 <= time_diff <= time_window_minutes:
                due_posts.append(row)

    return due_posts


def mark_as_posted(schedule_file, row_identifier):
    """Mark a post as completed in the CSV"""
    rows = []
    with open(schedule_file, 'r') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        if 'posted' not in fieldnames:
            fieldnames = list(fieldnames) + ['posted']
        for row in reader:
            # Match by media_url (first URL for carousels)
            if row['media_urls'].split('|')[0] == row_identifier:
                row['posted'] = 'true'
            rows.append(row)

    with open(schedule_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def process_post(post):
    """Process a single post based on its type"""
    account = get_account(post['account'])
    if not account:
        print(f"❌ Unknown account: {post['account']}")
        return False

    if not account["page_access_token"]:
        print(f"❌ No token for account: {post['account']}")
        return False

    post_type = post['type'].lower()
    caption = post['caption']
    media_urls = [url.strip() for url in post['media_urls'].split('|')]

    if post_type == 'image':
        return post_single_image(account, media_urls[0], caption)
    elif post_type == 'reel':
        return post_reel(account, media_urls[0], caption)
    elif post_type == 'carousel':
        return post_carousel(account, media_urls, caption)
    else:
        print(f"❌ Unknown post type: {post_type}")
        return False


def main():
    schedule_file = os.environ.get('SCHEDULE_FILE', 'schedule.csv')

    if not os.path.exists(schedule_file):
        print(f"❌ Schedule file not found: {schedule_file}")
        sys.exit(1)

    print(f"📅 Checking schedule: {schedule_file}")
    print(f"🕐 Current UTC time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}")

    due_posts = get_due_posts(schedule_file)

    if not due_posts:
        print("✨ No posts due right now")
        return

    print(f"\n📬 Found {len(due_posts)} post(s) due:")
    for post in due_posts:
        print(f"   - [{post['type']}] {post['account']}: {post['caption'][:40]}...")

    # Post each due item
    for post in due_posts:
        success = process_post(post)
        row_id = post['media_urls'].split('|')[0]

        if success:
            mark_as_posted(schedule_file, row_id)
            print(f"✅ Marked as posted")
        else:
            print(f"❌ Failed to post")


if __name__ == "__main__":
    main()
