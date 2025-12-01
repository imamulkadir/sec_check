import requests
import hashlib
import os
import time
from datetime import datetime

# SEC JSON feed
URL = "https://www.sec.gov/files/edgar_news_ann.json"

# Discord webhook URL
WEBHOOK_URL = "https://discord.com/api/webhooks/1445061581846220843/O7D-bISCP85KN35OO-560Gj5za6tKcDNcXAah_h8wsbK0YxoT4IPLOoeKrLLX3DO5Exe"

# Text to look for
SEARCH_TEXT = "technical difficulties"

# File to store hash of last fetch
HASH_FILE = "last_sec_hash.txt"

# Interval in seconds (5 minutes)
INTERVAL = 5 * 60


def fetch_json():
    headers = {
        "User-Agent": (
            "SEC-Checker/1.0 "
            "(https://github.com/imamulkadir/sec_check; rickimpitmorty@gmail.com)"
        ),
        "Accept": "application/json",
    }

    response = requests.get(URL, headers=headers, timeout=10)
    response.raise_for_status()
    return response.json()


def hash_data(data):
    return hashlib.sha256(str(data).encode("utf-8")).hexdigest()


def read_previous_hash():
    if os.path.exists(HASH_FILE):
        return open(HASH_FILE).read().strip()
    return None


def write_new_hash(h):
    with open(HASH_FILE, "w") as f:
        f.write(h)


def send_discord_alert(title, description):
    message = {"content": f"🚨 **SEC Alert:** {title}\n{description}"}
    try:
        requests.post(WEBHOOK_URL, json=message, timeout=10)
        print("Alert sent to Discord.")
    except Exception as e:
        print("Error sending webhook:", e)


def check_sec_announcements():
    print(f"[{datetime.now()}] Checking SEC JSON feed...")
    try:
        data = fetch_json()
    except Exception as e:
        print("Failed to fetch SEC JSON:", e)
        return

    new_hash = hash_data(data)
    old_hash = read_previous_hash()

    if old_hash == new_hash:
        print("No changes detected.")
        return

    write_new_hash(new_hash)
    print("New data detected.")

    # Look for "technical difficulties"
    announcements = data.get("announcements", [])
    for ann in announcements:
        title = ann.get("title", "").lower()
        desc = ann.get("description", "").lower()
        if SEARCH_TEXT in title or SEARCH_TEXT in desc:
            send_discord_alert(
                ann.get("title", "SEC Update"),
                ann.get("description", "No description.")
            )
            return  # alert only once per check

    print("No technical difficulties found.")


if __name__ == "__main__":
    while True:
        now = datetime.now()
        # 0=Monday, 6=Sunday
        if now.weekday() < 5:  # only Monday to Friday
            check_sec_announcements()
        else:
            print(f"[{now}] Weekend detected. Skipping check.")
        time.sleep(INTERVAL)
