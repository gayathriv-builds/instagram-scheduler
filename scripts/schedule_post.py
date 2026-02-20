#!/usr/bin/env python3
"""
One-command Instagram scheduler
Upload file → Schedule post → Push to GitHub
"""

import os
import sys
import csv
import base64
import requests
import subprocess
from datetime import datetime, timedelta

# ImageKit Config
IMAGEKIT_PRIVATE_KEY = os.environ.get("IMAGEKIT_PRIVATE_KEY")
IMAGEKIT_PUBLIC_KEY = "public_key"  # Not needed for upload
IMAGEKIT_URL_ENDPOINT = "https://ik.imagekit.io/6czyhjy6e"

SCHEDULE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "schedule.csv")

ACCOUNTS = {
    "1": ("guess_the_scim", "@guessthescim"),
    "2": ("scim_reaper", "@the_scim_reaper"),
    "3": ("it_comics", "@the_it_comics"),
}


def upload_to_imagekit(file_path):
    """Upload a file to ImageKit and return the URL"""
    print(f"\n📤 Uploading to ImageKit...")

    filename = os.path.basename(file_path)

    with open(file_path, "rb") as f:
        file_data = base64.b64encode(f.read()).decode()

    url = "https://upload.imagekit.io/api/v1/files/upload"

    auth = base64.b64encode(f"{IMAGEKIT_PRIVATE_KEY}:".encode()).decode()

    response = requests.post(
        url,
        data={
            "file": file_data,
            "fileName": filename,
        },
        headers={"Authorization": f"Basic {auth}"}
    )

    if response.status_code == 200:
        result = response.json()
        print(f"✅ Uploaded: {result['url']}")
        return result["url"]
    else:
        print(f"❌ Upload failed: {response.text}")
        return None


def detect_content_type(filename):
    """Detect content type from filename"""
    ext = filename.lower().split('.')[-1]
    if ext in ['mp4', 'mov', 'avi', 'mkv']:
        return "reel"
    return "image"


def ist_to_utc(date_str, time_str):
    """Convert IST date/time to UTC"""
    ist_datetime = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
    utc_datetime = ist_datetime - timedelta(hours=5, minutes=30)
    return utc_datetime.strftime("%Y-%m-%d"), utc_datetime.strftime("%H:%M")


def add_to_schedule(content_type, url, account, caption, post_date, post_time):
    """Add entry to schedule.csv"""
    fieldnames = ['type', 'media_urls', 'account', 'caption', 'post_date', 'post_time', 'posted']

    # Read existing
    rows = []
    if os.path.exists(SCHEDULE_FILE):
        with open(SCHEDULE_FILE, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

    # Add new
    rows.append({
        'type': content_type,
        'media_urls': url,
        'account': account,
        'caption': caption,
        'post_date': post_date,
        'post_time': post_time,
        'posted': 'false'
    })

    # Write
    with open(SCHEDULE_FILE, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"✅ Added to schedule.csv")


def git_push():
    """Commit and push changes"""
    print("\n📤 Pushing to GitHub...")

    repo_dir = os.path.dirname(os.path.dirname(__file__))

    subprocess.run(["git", "add", "."], cwd=repo_dir)
    subprocess.run(["git", "commit", "-m", f"Schedule post [{datetime.now().strftime('%Y-%m-%d %H:%M')}]"], cwd=repo_dir)
    result = subprocess.run(["git", "push"], cwd=repo_dir, capture_output=True, text=True)

    if result.returncode == 0:
        print("✅ Pushed to GitHub")
    else:
        print(f"⚠️ Push issue: {result.stderr}")


def main():
    print("=" * 50)
    print("📸 Instagram Post Scheduler")
    print("=" * 50)

    # Get file path
    print("\n📁 Drag and drop your file here (or paste path):")
    file_path = input().strip().strip("'").strip('"')

    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        sys.exit(1)

    # Upload to ImageKit
    url = upload_to_imagekit(file_path)
    if not url:
        sys.exit(1)

    # Detect type
    content_type = detect_content_type(file_path)
    print(f"📝 Detected type: {content_type}")

    # Select account
    print("\n👤 Select account:")
    for key, (account, handle) in ACCOUNTS.items():
        print(f"   {key}. {handle}")

    account_choice = input("\nEnter number (1/2/3): ").strip()
    account = ACCOUNTS.get(account_choice, ACCOUNTS["1"])[0]
    print(f"   Selected: @{account}")

    # Caption
    print("\n✏️  Enter caption (can include hashtags and emojis):")
    caption = input().strip()

    # Date/time
    print("\n📅 Enter date (YYYY-MM-DD) or press Enter for today:")
    date_input = input().strip()
    if not date_input:
        date_input = datetime.now().strftime("%Y-%m-%d")

    print("\n⏰ Enter time in IST (HH:MM, 24hr format):")
    time_input = input().strip()

    # Convert to UTC
    utc_date, utc_time = ist_to_utc(date_input, time_input)
    print(f"   UTC: {utc_date} {utc_time}")

    # Confirm
    print("\n" + "=" * 50)
    print("📋 SUMMARY")
    print("=" * 50)
    print(f"   Type:    {content_type}")
    print(f"   Account: @{account}")
    print(f"   Caption: {caption[:50]}...")
    print(f"   Time:    {date_input} {time_input} IST → {utc_date} {utc_time} UTC")
    print(f"   URL:     {url[:50]}...")

    confirm = input("\n✅ Schedule this post? (y/n): ").strip().lower()

    if confirm != 'y':
        print("❌ Cancelled")
        sys.exit(0)

    # Add to schedule
    add_to_schedule(content_type, url, account, caption, utc_date, utc_time)

    # Git push
    git_push()

    print("\n" + "=" * 50)
    print("🎉 DONE! Post scheduled.")
    print(f"   Will be posted on {date_input} at {time_input} IST")
    print("=" * 50)


if __name__ == "__main__":
    main()
