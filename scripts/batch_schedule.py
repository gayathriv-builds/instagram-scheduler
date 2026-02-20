#!/usr/bin/env python3
"""
Batch Instagram Scheduler
Parses schedule.txt and schedules all posts at once
"""

import os
import sys
import csv
import re
import base64
import requests
import subprocess
from datetime import datetime, timedelta

# ImageKit Config
IMAGEKIT_PRIVATE_KEY = os.environ.get("IMAGEKIT_PRIVATE_KEY")
IMAGEKIT_URL_ENDPOINT = "https://ik.imagekit.io/6czyhjy6e"

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEDULE_FILE = os.path.join(REPO_DIR, "schedule.csv")


def get_auth_header():
    """Generate ImageKit auth header"""
    credentials = base64.b64encode(f"{IMAGEKIT_PRIVATE_KEY}:".encode()).decode()
    return {"Authorization": f"Basic {credentials}"}


def get_file_url(filename):
    """Get URL for a file from ImageKit"""
    url = "https://api.imagekit.io/v1/files"
    params = {"searchQuery": f'name="{filename}"', "limit": 1}

    response = requests.get(url, headers=get_auth_header(), params=params)

    if response.status_code == 200:
        files = response.json()
        if files:
            return files[0].get("url")
    return None


def ist_to_utc(date_str, time_str):
    """Convert IST date/time to UTC"""
    ist_datetime = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
    utc_datetime = ist_datetime - timedelta(hours=5, minutes=30)
    return utc_datetime.strftime("%Y-%m-%d"), utc_datetime.strftime("%H:%M")


def parse_schedule_file(file_path):
    """Parse schedule.txt and extract all posts"""
    with open(file_path, 'r') as f:
        content = f.read()

    # Split by post blocks
    blocks = re.split(r'=== INSTAGRAM POST ===', content)
    posts = []

    for block in blocks:
        if '=== END POST ===' not in block:
            continue

        block = block.split('=== END POST ===')[0]

        post = {}

        # Extract TYPE
        match = re.search(r'TYPE:\s*(\w+)', block)
        if match:
            post['type'] = match.group(1).lower()

        # Extract ACCOUNT
        match = re.search(r'ACCOUNT:\s*(\w+)', block)
        if match:
            post['account'] = match.group(1)

        # Extract FILENAME
        match = re.search(r'FILENAME:\s*(.+?)(?:\n|$)', block)
        if match:
            post['filename'] = match.group(1).strip()

        # Extract POST_DATE
        match = re.search(r'POST_DATE:\s*(\d{4}-\d{2}-\d{2})', block)
        if match:
            post['post_date'] = match.group(1)

        # Extract POST_TIME_IST
        match = re.search(r'POST_TIME_IST:\s*(\d{2}:\d{2})', block)
        if match:
            post['post_time_ist'] = match.group(1)

        # Extract CAPTION (everything after CAPTION: until end)
        match = re.search(r'CAPTION:\s*\n([\s\S]+?)$', block)
        if match:
            post['caption'] = match.group(1).strip()

        if all(k in post for k in ['type', 'account', 'filename', 'post_date', 'post_time_ist', 'caption']):
            posts.append(post)

    return posts


def read_existing_schedule():
    """Read existing schedule.csv"""
    if not os.path.exists(SCHEDULE_FILE):
        return []

    with open(SCHEDULE_FILE, 'r') as f:
        reader = csv.DictReader(f)
        return list(reader)


def write_schedule(entries):
    """Write schedule.csv"""
    fieldnames = ['type', 'media_urls', 'account', 'caption', 'post_date', 'post_time', 'posted']

    with open(SCHEDULE_FILE, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(entries)


def git_push(count):
    """Commit and push changes"""
    print("\n📤 Pushing to GitHub...")

    subprocess.run(["git", "add", "."], cwd=REPO_DIR, capture_output=True)
    subprocess.run(
        ["git", "commit", "-m", f"Schedule {count} posts [{datetime.now().strftime('%Y-%m-%d %H:%M')}]"],
        cwd=REPO_DIR, capture_output=True
    )
    result = subprocess.run(["git", "push"], cwd=REPO_DIR, capture_output=True, text=True)

    if result.returncode == 0:
        print("✅ Pushed to GitHub")
    else:
        print(f"⚠️ Push issue: {result.stderr}")


def main():
    if len(sys.argv) < 2:
        print("Usage: batch_schedule.py <path_to_schedule.txt>")
        print("Example: batch_schedule.py ~/Downloads/content_delivery_20260215/schedule.txt")
        sys.exit(1)

    schedule_file = sys.argv[1]

    if not os.path.exists(schedule_file):
        print(f"❌ File not found: {schedule_file}")
        sys.exit(1)

    print("=" * 60)
    print("📦 Batch Instagram Scheduler")
    print("=" * 60)

    # Pull latest
    print("\n📥 Pulling latest from GitHub...")
    subprocess.run(["git", "pull", "-q"], cwd=REPO_DIR)

    # Parse schedule file
    print(f"\n📄 Parsing: {schedule_file}")
    posts = parse_schedule_file(schedule_file)

    if not posts:
        print("❌ No valid posts found in file")
        sys.exit(1)

    print(f"✅ Found {len(posts)} post(s)\n")

    # Process each post
    schedule_entries = read_existing_schedule()
    success_count = 0

    for i, post in enumerate(posts, 1):
        print(f"{'─' * 60}")
        print(f"📝 Post {i}/{len(posts)}")
        print(f"   Type:    {post['type']}")
        print(f"   Account: @{post['account']}")
        print(f"   File:    {post['filename'][:40]}...")
        print(f"   Time:    {post['post_date']} {post['post_time_ist']} IST")

        # Handle multiple files (carousel)
        filenames = [f.strip() for f in post['filename'].split('|')]
        urls = []
        all_found = True

        for filename in filenames:
            url = get_file_url(filename)
            if url:
                urls.append(url)
                print(f"   ✅ Found: {filename}")
            else:
                print(f"   ❌ Not found in ImageKit: {filename}")
                all_found = False

        if not all_found:
            print(f"   ⚠️ Skipping - upload missing files to ImageKit first")
            continue

        # Convert IST to UTC
        utc_date, utc_time = ist_to_utc(post['post_date'], post['post_time_ist'])
        print(f"   📅 UTC:  {utc_date} {utc_time}")

        # Add to schedule
        schedule_entries.append({
            'type': post['type'],
            'media_urls': '|'.join(urls),
            'account': post['account'],
            'caption': post['caption'],
            'post_date': utc_date,
            'post_time': utc_time,
            'posted': 'false'
        })

        success_count += 1
        print(f"   ✅ Scheduled!")

    print(f"\n{'=' * 60}")

    if success_count == 0:
        print("❌ No posts were scheduled")
        sys.exit(1)

    # Write schedule
    write_schedule(schedule_entries)
    print(f"✅ Added {success_count} post(s) to schedule.csv")

    # Git push
    git_push(success_count)

    print(f"\n{'=' * 60}")
    print(f"🎉 DONE! {success_count} post(s) scheduled")
    print("   They will be posted automatically at their scheduled times")
    print("=" * 60)


if __name__ == "__main__":
    main()
