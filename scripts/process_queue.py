#!/usr/bin/env python3
"""
Process content queue from ImageKit
Reads content_queue.csv, fetches URLs from ImageKit, adds to schedule.csv
"""

import csv
import os
import sys
import base64
import requests
from datetime import datetime
from pathlib import Path

# ImageKit Configuration
IMAGEKIT_PRIVATE_KEY = os.environ.get("IMAGEKIT_PRIVATE_KEY")
IMAGEKIT_URL_ENDPOINT = "https://ik.imagekit.io/6czyhjy6e"
IMAGEKIT_API_URL = "https://api.imagekit.io/v1"

# File paths
QUEUE_FILE = "content_queue.csv"
SCHEDULE_FILE = "schedule.csv"


def get_auth_header():
    """Generate ImageKit auth header"""
    credentials = base64.b64encode(f"{IMAGEKIT_PRIVATE_KEY}:".encode()).decode()
    return {"Authorization": f"Basic {credentials}"}


def search_file(filename):
    """Search for a file in ImageKit"""
    url = f"{IMAGEKIT_API_URL}/files"
    params = {
        "searchQuery": f'name="{filename}"',
        "limit": 1
    }

    response = requests.get(url, headers=get_auth_header(), params=params)

    if response.status_code == 200:
        files = response.json()
        if files:
            return files[0]
    return None


def get_file_url(filename):
    """Get the public URL for a file in ImageKit"""
    file_info = search_file(filename)

    if file_info:
        return file_info.get("url")
    return None


def move_to_done(file_id, filename):
    """Move file to /done/ folder in ImageKit"""
    url = f"{IMAGEKIT_API_URL}/files/{file_id}/move"
    data = {
        "sourceFilePath": f"/{filename}",
        "destinationPath": "/done/"
    }

    response = requests.post(url, headers=get_auth_header(), json=data)
    return response.status_code == 200


def detect_content_type(filename):
    """Detect if file is image, video (reel), based on extension"""
    ext = filename.lower().split('.')[-1]

    video_extensions = ['mp4', 'mov', 'avi', 'mkv', 'm4v']
    image_extensions = ['jpg', 'jpeg', 'png', 'gif', 'webp']

    if ext in video_extensions:
        return "reel"
    elif ext in image_extensions:
        return "image"
    else:
        return "unknown"


def read_queue():
    """Read the content queue CSV"""
    if not os.path.exists(QUEUE_FILE):
        print(f"❌ Queue file not found: {QUEUE_FILE}")
        return []

    entries = []
    with open(QUEUE_FILE, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Skip if already processed
            if row.get('processed', '').lower() == 'true':
                continue
            entries.append(row)

    return entries


def read_existing_schedule():
    """Read existing schedule entries"""
    if not os.path.exists(SCHEDULE_FILE):
        return []

    with open(SCHEDULE_FILE, 'r') as f:
        reader = csv.DictReader(f)
        return list(reader)


def write_schedule(entries):
    """Write schedule CSV"""
    fieldnames = ['type', 'media_urls', 'account', 'caption', 'post_date', 'post_time', 'posted']

    with open(SCHEDULE_FILE, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(entries)


def mark_queue_processed(processed_filenames):
    """Mark entries as processed in queue file"""
    rows = []
    fieldnames = None

    with open(QUEUE_FILE, 'r') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        if 'processed' not in fieldnames:
            fieldnames = list(fieldnames) + ['processed']
        for row in reader:
            if row['filename'] in processed_filenames:
                row['processed'] = 'true'
            rows.append(row)

    with open(QUEUE_FILE, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def process_queue():
    """Main function to process the queue"""
    print("=" * 60)
    print("📦 Processing Content Queue")
    print("=" * 60)

    # Read queue
    queue_entries = read_queue()

    if not queue_entries:
        print("✨ No new entries in queue")
        return

    print(f"\n📋 Found {len(queue_entries)} entries to process:\n")

    # Read existing schedule
    schedule_entries = read_existing_schedule()
    processed_filenames = []

    for entry in queue_entries:
        filename = entry['filename'].strip()
        account = entry['account'].strip()
        caption = entry['caption'].strip()
        post_date = entry['post_date'].strip()
        post_time = entry['post_time'].strip()

        print(f"Processing: {filename}")

        # Handle carousel (multiple files separated by |)
        if '|' in filename:
            filenames = [f.strip() for f in filename.split('|')]
            urls = []
            all_found = True

            for fn in filenames:
                url = get_file_url(fn)
                if url:
                    urls.append(url)
                    print(f"  ✅ Found: {fn}")
                else:
                    print(f"  ❌ Not found in ImageKit: {fn}")
                    all_found = False

            if not all_found or len(urls) < 2:
                print(f"  ⚠️ Skipping carousel - need all files uploaded\n")
                continue

            content_type = "carousel"
            media_urls = "|".join(urls)
        else:
            # Single file
            url = get_file_url(filename)

            if not url:
                print(f"  ❌ Not found in ImageKit: {filename}\n")
                continue

            print(f"  ✅ URL: {url}")
            content_type = detect_content_type(filename)
            media_urls = url

        # Add to schedule
        schedule_entry = {
            'type': content_type,
            'media_urls': media_urls,
            'account': account,
            'caption': caption,
            'post_date': post_date,
            'post_time': post_time,
            'posted': 'false'
        }

        schedule_entries.append(schedule_entry)
        processed_filenames.append(filename)

        print(f"  📅 Scheduled: {content_type} → @{account} on {post_date} {post_time}\n")

    # Write updated schedule
    if processed_filenames:
        write_schedule(schedule_entries)
        print(f"✅ Added {len(processed_filenames)} entries to schedule.csv")

        # Mark as processed in queue
        mark_queue_processed(processed_filenames)
        print("✅ Marked entries as processed in queue")

        print("\n" + "=" * 60)
        print("📤 Next steps:")
        print("   git add . && git commit -m 'Add scheduled posts' && git push")
        print("=" * 60)
    else:
        print("⚠️ No entries were processed")


if __name__ == "__main__":
    process_queue()
