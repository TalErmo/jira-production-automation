"""
=============================================================
  Jira ART Tasks Creator - DRG Project
=============================================================
  Creates ART tasks and links them to existing Epics.
  Does NOT delete or modify any existing issues.
  
  Usage:
    1. pip install requests
    2. python jira_art_tasks.py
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
# ART TASKS DEFINITION
# ============================================================

ART_TASKS = [
    # --- Epic: Game Systems & Mechanics ---
    {
        "summary": "Modeling & VFX for Chest pickup mechanic",
        "description": "מידול תיבת אוצר סוריאליסטית, יצירת אנימציית פתיחה, "
                       "טקסטורות PBR, ואפקטי VFX של ניצוצות והדגשת התיבה (Highlight).",
        "epic": "Game Systems & Mechanics",
        "priority": "Medium",
    },
    {
        "summary": "UI & VFX for Character Upgrade System",
        "description": "עיצוב מסכי UI מלאים לתפריט השדרוגים, יצירת סט איקונים "
                       "ייחודי לכל שדרוג, ואפקט VFX של Level Up סביב הדמות.",
        "epic": "Game Systems & Mechanics",
        "priority": "Medium",
    },
    {
        "summary": "Wave System UI & Portal VFX",
        "description": "עיצוב UI להודעות תחילת/סיום גל ואפקטי VFX לפורטלים "
                       "של שיגור (Spawn) אויבים.",
        "epic": "Game Systems & Mechanics",
        "priority": "Medium",
    },

    # --- Epic: UI & Experience ---
    {
        "summary": "Visual Feedback & HUD Assets",
        "description": "יצירת אפקטי VFX לפגיעה באויבים (Hit effects), עיצוב "
                       "אלמנטים ל-HUD (מדי חיים ומומנטום), איקונים למיני-מפה, "
                       "ושיידר Outline להבלטת אויבים.",
        "epic": "UI & Experience",
        "priority": "High",
    },
    {
        "summary": "Full UI Wireframes & Menus Design",
        "description": "יצירת Wireframes ועיצוב סופי לכל תפריטי המשחק, "
                       "ואופטימיזציה של Texture Atlases להטמעה ביוניטי.",
        "epic": "UI & Experience",
        "priority": "Medium",
    },

    # --- Epic: Combat & Enemies ---
    {
        "summary": "Enemy AI Art Support & Animations",
        "description": "מידול וריאציות של אויבים רגילים, אנימציות תגובה לפגיעה "
                       "(Hurt), התקפה ומוות, ו-VFX לסימני התראה (Alert).",
        "epic": "Combat & Enemies",
        "priority": "High",
    },
    {
        "summary": "Boss Character Art & Mechanics VFX",
        "description": "מידול, טקסטורות וריגינג לבוס, אנימציות דפוסי תקיפה "
                       "ייחודיים, ו-VFX ליכולות מיוחדות של הבוס.",
        "epic": "Combat & Enemies",
        "priority": "High",
    },

    # --- Epic: Combat & Defense ---
    {
        "summary": "Tower Remodeling & Combat VFX",
        "description": "מידול מחדש של המגדלים, אפקטי VFX של ירי ופגיעה "
                       "(Impact), ושיידר סימון מיקום מגדל (Placement Indicator).",
        "epic": "Combat & Defense",
        "priority": "High",
    },
    {
        "summary": "Tower Upgrade Visual Evolution",
        "description": "יצירת שינויים ויזואליים למגדל לפי רמת השדרוג "
                       "(Visual Evolution) ואפקטי VFX לשדרוג פעיל.",
        "epic": "Combat & Defense",
        "priority": "Medium",
    },

    # --- Epic: Environment & Levels ---
    {
        "summary": "Level Design Props & Shaders",
        "description": "מידול פרופס סביבתיים (Props), יצירת Trim Sheets "
                       "לטקסטורות אבן, ושיידר חול דינמי סוריאליסטי.",
        "epic": "Environment & Levels",
        "priority": "Medium",
    },

    # --- Epic: Character & Movement ---
    {
        "summary": "Character Texturing, Rigging & Animations",
        "description": "פריסת UV, טקסטורות PBR ב-Substance Painter, ריגינג "
                       "ואנימציות תנועה (Idle/Walk/Run).",
        "epic": "Character & Movement",
        "priority": "High",
    },
    {
        "summary": "Momentum Movement VFX & Animations",
        "description": "אנימציות החלקה (Slide) וקפיצה (Jump), ו-VFX של פסי "
                       "מהירות ואפקט מומנטום ויזואלי.",
        "epic": "Character & Movement",
        "priority": "Medium",
    },

    # --- Epic: Misc & Infrastructure ---
    {
        "summary": "Misc Infrastructure Models (Gates & Fort)",
        "description": "מידול שערי בסיס (Base Gates) ומצודת הבסיס (Base Fort) "
                       "בתיאום עם סגנון ה-Technical Art של הפרויקט.",
        "epic": "Misc & Infrastructure",
        "priority": "Low",
    },
]


# ============================================================
# HELPERS
# ============================================================

def init_auth():
    global auth
    if not JIRA_EMAIL or not JIRA_API_TOKEN:
        print("ERROR: Fill in JIRA_EMAIL and JIRA_API_TOKEN.")
        sys.exit(1)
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
# STEP 1: Find existing Epics by name (Updated API)
# ============================================================

def find_epics():
    """Search for all Epics in DRG and return a name->key mapping."""
    print("\nSearching for existing Epics...")

    jql = f'project = {PROJECT_KEY} AND issuetype = Epic'
    result = jira_request("GET", f"search/jql?jql={jql}&maxResults=50&fields=summary")

    if not result or "issues" not in result:
        print("  ERROR: Could not fetch Epics.")
        return {}

    epic_map = {}
    for issue in result["issues"]:
        name = issue["fields"]["summary"]
        key = issue["key"]
        epic_map[name] = key
        print(f"  Found Epic: {key} - {name}")

    return epic_map


# ============================================================
# STEP 2: Find ART component ID
# ============================================================

def find_art_component():
    """Find the ART component ID."""
    print("\nSearching for ART component...")

    result = jira_request("GET", f"project/{PROJECT_KEY}/components")
    if not result:
        print("  ERROR: Could not fetch components.")
        return None

    for comp in result:
        if comp["name"] == "ART":
            print(f"  Found ART component (ID: {comp['id']})")
            return comp["id"]

    print("  WARNING: ART component not found. Tasks will be created without component.")
    return None


# ============================================================
# STEP 3: Create all ART tasks
# ============================================================

def create_art_tasks(epic_map, art_component_id):
    print("\n" + "=" * 50)
    print("  Creating ART Tasks")
    print("=" * 50)

    created = 0
    failed = 0

    for task in ART_TASKS:
        # Find the Epic key
        epic_key = epic_map.get(task["epic"])
        if not epic_key:
            print(f"\n  WARNING: Epic '{task['epic']}' not found in Jira!")
            print(f"  -> Task '{task['summary']}' will be created WITHOUT Epic link.")

        # Build payload
        payload = {
            "fields": {
                "project": {"key": PROJECT_KEY},
                "summary": task["summary"],
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [{"type": "text", "text": task["description"]}]
                        }
                    ]
                },
                "issuetype": {"name": "Task"},
                "priority": {"name": task["priority"]},
            }
        }

        # Link to Epic (parent)
        if epic_key:
            payload["fields"]["parent"] = {"key": epic_key}

        # Add ART component
        if art_component_id:
            payload["fields"]["components"] = [{"id": art_component_id}]

        # Create the task
        result = jira_request("POST", "issue", payload)
        if result and "key" in result:
            created += 1
            epic_info = f" -> {epic_key}" if epic_key else " (no epic)"
            print(f"  [{created}] {result['key']} - {task['summary']}{epic_info} [{task['priority']}]")
        else:
            failed += 1
            print(f"  FAILED: {task['summary']}")

    return created, failed


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 50)
    print("  DRG - ART Tasks Creator")
    print("  Adding tasks to existing Epics")
    print("=" * 50)

    init_auth()

    # Step 1: Find all Epics
    epic_map = find_epics()
    if not epic_map:
        print("\n  No Epics found! Make sure Epics exist in DRG.")
        sys.exit(1)

    # Step 2: Find ART component
    art_component_id = find_art_component()

    # Step 3: Create tasks
    created, failed = create_art_tasks(epic_map, art_component_id)

    # Summary
    print("\n" + "=" * 50)
    print(f"  DONE! Created: {created} | Failed: {failed}")
    print("=" * 50)
    print(f"\n  Open board: https://{JIRA_DOMAIN}/jira/software/projects/{PROJECT_KEY}/board")
    print()


if __name__ == "__main__":
    main()