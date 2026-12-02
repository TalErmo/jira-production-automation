"""
=============================================================
  Jira Timeline Dates - DRG Project
=============================================================
  Sets Start Date and Due Date for issues so they appear
  correctly on the Jira Timeline / Roadmap.

  Usage:
    1. pip install requests
    2. python jira_dates.py
=============================================================
"""

import os
import requests
from requests.auth import HTTPBasicAuth
import json
import sys

# ============================================================
# CONFIGURATION
# ============================================================
JIRA_EMAIL = os.environ.get("JIRA_EMAIL", "")
JIRA_API_TOKEN = os.environ.get("JIRA_API_TOKEN", "")

JIRA_DOMAIN = os.environ.get("JIRA_DOMAIN", "your-site.atlassian.net")
BASE_URL = f"https://{JIRA_DOMAIN}/rest/api/3"

auth = None
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json"
}

# ============================================================
# ISSUE DATES MAPPING
# ============================================================

ISSUE_DATES = {
    # Player Character & Movement
    "DRG-22": {"start": "2026-04-05", "due": "2026-04-15"},
    "DRG-61": {"start": "2026-03-22", "due": "2026-04-05"},

    # Tower Systems & Mechanics
    "DRG-53": {"start": "2026-04-25", "due": "2026-05-05"},
    "DRG-39": {"start": "2026-04-15", "due": "2026-04-22"},
    "DRG-58": {"start": "2026-04-25", "due": "2026-05-10"},
    "DRG-40": {"start": "2026-04-22", "due": "2026-05-05"},
    "DRG-59": {"start": "2026-05-05", "due": "2026-05-15"},

    # Enemy AI & Behaviors
    "DRG-56": {"start": "2026-04-01", "due": "2026-04-15"},
    "DRG-57": {"start": "2026-04-15", "due": "2026-04-30"},

    # Progression & Upgrades
    "DRG-28": {"start": "2026-03-25", "due": "2026-04-15"},
    "DRG-52": {"start": "2026-04-15", "due": "2026-04-30"},

    # Environment & Level Design
    "DRG-42": {"start": "2026-04-01", "due": "2026-04-20"},
    "DRG-60": {"start": "2026-05-01", "due": "2026-05-25"},

    # UI, UX & Audio
    "DRG-54": {"start": "2026-04-01", "due": "2026-04-20"},
    "DRG-36": {"start": "2026-03-20", "due": "2026-03-31"},
    "DRG-37": {"start": "2026-04-15", "due": "2026-05-05"},
    "DRG-38": {"start": "2026-05-01", "due": "2026-05-15"},

    # Infrastructure & Maintenance
    "DRG-33": {"start": "2026-04-20", "due": "2026-05-05"},
    "DRG-34": {"start": "2026-04-15", "due": "2026-05-01"},
    "DRG-41": {"start": "2026-05-15", "due": "2026-05-31"},
    "DRG-63": {"start": "2026-05-01", "due": "2026-05-15"},
}


# ============================================================
# HELPERS
# ============================================================

def init_auth():
    global auth
    if not JIRA_EMAIL or not JIRA_API_TOKEN:
        print("ERROR: מלא את JIRA_EMAIL ו-JIRA_API_TOKEN בראש הקובץ.")
        sys.exit(1)
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)


def jira_request(method, endpoint, payload=None):
    url = f"{BASE_URL}/{endpoint}"
    response = requests.request(
        method, url, headers=headers, auth=auth,
        data=json.dumps(payload) if payload else None
    )
    if response.status_code >= 400:
        print(f"  ERROR [{response.status_code}]: {response.text[:200]}")
        return None
    if response.status_code == 204 or not response.text:
        return {}
    return response.json()


# ============================================================
# STEP 1: Find "Start date" custom field ID
# ============================================================

def find_start_date_field():
    """Query all fields and find the custom field ID for Start date."""
    print("\nמחפש את שדה Start Date...")

    result = jira_request("GET", "field")
    if not result:
        print("  ERROR: לא הצלחתי לקרוא את רשימת השדות.")
        sys.exit(1)

    for field in result:
        if field["name"].lower() == "start date":
            field_id = field["id"]
            print(f"  נמצא: '{field['name']}' -> {field_id}")
            return field_id

    # אם לא נמצא, ננסה חיפוש גמיש יותר
    for field in result:
        if "start" in field["name"].lower() and "date" in field["name"].lower():
            field_id = field["id"]
            print(f"  נמצא (התאמה חלקית): '{field['name']}' -> {field_id}")
            return field_id

    print("  ERROR: שדה Start Date לא נמצא!")
    print("  שדות מותאמים שנמצאו:")
    for field in result:
        if field["id"].startswith("customfield_"):
            print(f"    {field['id']} - {field['name']}")
    sys.exit(1)


# ============================================================
# STEP 2: Update dates for all issues
# ============================================================

def update_issue_dates(start_date_field_id):
    print("\n" + "=" * 50)
    print("  מעדכן תאריכים למשימות")
    print("=" * 50)

    success = 0
    failed = 0
    total = len(ISSUE_DATES)

    for issue_key, dates in ISSUE_DATES.items():
        payload = {
            "fields": {
                start_date_field_id: dates["start"],
                "duedate": dates["due"],
            }
        }

        result = jira_request("PUT", f"issue/{issue_key}", payload)
        if result is not None:
            success += 1
            print(f"  [{success}/{total}] {issue_key}: {dates['start']} -> {dates['due']}")
        else:
            failed += 1
            print(f"  FAILED: {issue_key}")

    return success, failed


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 50)
    print("  DRG - Timeline Dates Setup")
    print("  הגדרת תאריכי התחלה וסיום למשימות")
    print("=" * 50)

    init_auth()

    # Step 1: מצא את שדה Start Date
    start_date_field_id = find_start_date_field()

    # Step 2: עדכן תאריכים
    success, failed = update_issue_dates(start_date_field_id)

    # סיכום
    print("\n" + "=" * 50)
    print(f"  סיום! הצלחות: {success} | כשלונות: {failed}")
    print("=" * 50)
    print(f"\n  Timeline: https://{JIRA_DOMAIN}/jira/software/projects/DRG/timeline")
    print()


if __name__ == "__main__":
    main()
