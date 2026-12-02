"""
=============================================================
  Jira ART Tasks FIX - Link to Epics + Create Missing Task
=============================================================
  1. Links existing tasks (DRG-51 to DRG-62) to correct Epics
  2. Creates the one task that failed (Gates & Fort)
  
  Usage: python jira_art_fix.py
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
PROJECT_KEY = os.environ.get("JIRA_PROJECT_KEY", "DRG")
BASE_URL = f"https://{JIRA_DOMAIN}/rest/api/3"

auth = None
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json"
}

# ============================================================
# EPIC MAPPING (task key -> epic key)
# ============================================================
# Based on actual Epic names in Jira:
#   DRG-43 Player Character & Movement
#   DRG-44 Tower Systems & Mechanics
#   DRG-45 Enemy AI & Behaviors
#   DRG-46 Progression & Upgrades
#   DRG-47 Environment & Level Design
#   DRG-48 UI, UX & Audio
#   DRG-49 Infrastructure & Maintenance
#   DRG-50 Class deliverables

TASK_TO_EPIC = {
    "DRG-51": "DRG-46",  # Modeling & VFX for Chest pickup     -> Progression & Upgrades
    "DRG-52": "DRG-46",  # UI & VFX for Character Upgrade      -> Progression & Upgrades
    "DRG-53": "DRG-44",  # Wave System UI & Portal VFX         -> Tower Systems & Mechanics
    "DRG-54": "DRG-48",  # Visual Feedback & HUD Assets        -> UI, UX & Audio
    "DRG-55": "DRG-48",  # Full UI Wireframes & Menus Design   -> UI, UX & Audio
    "DRG-56": "DRG-45",  # Enemy AI Art Support & Animations   -> Enemy AI & Behaviors
    "DRG-57": "DRG-45",  # Boss Character Art & Mechanics VFX  -> Enemy AI & Behaviors
    "DRG-58": "DRG-44",  # Tower Remodeling & Combat VFX       -> Tower Systems & Mechanics
    "DRG-59": "DRG-44",  # Tower Upgrade Visual Evolution      -> Tower Systems & Mechanics
    "DRG-60": "DRG-47",  # Level Design Props & Shaders        -> Environment & Level Design
    "DRG-61": "DRG-43",  # Character Texturing, Rigging & Anim -> Player Character & Movement
    "DRG-62": "DRG-43",  # Momentum Movement VFX & Animations  -> Player Character & Movement
}


# ============================================================
# HELPERS
# ============================================================

def init_auth():
    global auth
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)


def jira_request(method, endpoint, payload=None):
    url = f"{BASE_URL}/{endpoint}"
    response = requests.request(
        method, url, headers=headers, auth=auth,
        data=json.dumps(payload) if payload else None
    )
    if response.status_code >= 400:
        print(f"  ERROR [{response.status_code}]: {response.text}")
        return None
    if response.status_code == 204 or not response.text:
        return {}
    return response.json()


# ============================================================
# STEP 1: Link existing tasks to Epics
# ============================================================

def link_tasks_to_epics():
    print("\n" + "=" * 50)
    print("  STEP 1: Linking Tasks to Epics")
    print("=" * 50)

    success = 0
    for task_key, epic_key in TASK_TO_EPIC.items():
        payload = {
            "fields": {
                "parent": {"key": epic_key}
            }
        }
        result = jira_request("PUT", f"issue/{task_key}", payload)
        if result is not None:
            success += 1
            print(f"  {task_key} -> {epic_key}")
        else:
            print(f"  FAILED: {task_key} -> {epic_key}")

    print(f"\n  Linked {success}/{len(TASK_TO_EPIC)} tasks.")


# ============================================================
# STEP 2: Create the missing task (Gates & Fort)
# ============================================================

def create_missing_task():
    print("\n" + "=" * 50)
    print("  STEP 2: Creating Missing Task")
    print("=" * 50)

    # Find ART component
    components = jira_request("GET", f"project/{PROJECT_KEY}/components")
    art_id = None
    if components:
        for comp in components:
            if comp["name"] == "ART":
                art_id = comp["id"]
                break

    payload = {
        "fields": {
            "project": {"key": PROJECT_KEY},
            "summary": "Misc Infrastructure Models (Gates & Fort)",
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{
                            "type": "text",
                            "text": "מידול שערי בסיס (Base Gates) ומצודת הבסיס (Base Fort) "
                                    "בתיאום עם סגנון ה-Technical Art של הפרויקט."
                        }]
                    }
                ]
            },
            "issuetype": {"name": "Task"},
            "priority": {"name": "Lowest"},
            "parent": {"key": "DRG-49"},  # Infrastructure & Maintenance
        }
    }

    if art_id:
        payload["fields"]["components"] = [{"id": art_id}]

    result = jira_request("POST", "issue", payload)
    if result and "key" in result:
        print(f"  Created: {result['key']} - Misc Infrastructure Models -> DRG-49")
    else:
        print("  FAILED. Trying with 'Low' priority...")
        payload["fields"]["priority"] = {"name": "Low"}
        result = jira_request("POST", "issue", payload)
        if result and "key" in result:
            print(f"  Created: {result['key']} - Misc Infrastructure Models -> DRG-49")
        else:
            print("  FAILED again. Check available priorities in Jira.")


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 50)
    print("  DRG - ART Tasks Fix")
    print("  Link to Epics + Create Missing Task")
    print("=" * 50)

    init_auth()
    link_tasks_to_epics()
    create_missing_task()

    print("\n" + "=" * 50)
    print("  ALL DONE!")
    print("=" * 50)
    print(f"\n  Open board: https://{JIRA_DOMAIN}/jira/software/projects/{PROJECT_KEY}/board")
    print()


if __name__ == "__main__":
    main()
