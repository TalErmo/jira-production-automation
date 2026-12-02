"""
=============================================================
  Jira Project Setup Script - DRG (3D Roguelike Tower Defense)
=============================================================
  Sets up components, tasks, sub-tasks, and priorities
  via Jira Cloud REST API.

  Usage:
    1. Set JIRA_EMAIL, JIRA_API_TOKEN and JIRA_DOMAIN as environment variables
    2. pip install requests
    3. python jira_setup_drg.py
=============================================================
"""

import os
import requests
from requests.auth import HTTPBasicAuth
import json
import sys

# ============================================================
# CONFIGURATION - Fill these in before running
# ============================================================
JIRA_EMAIL = os.environ.get("JIRA_EMAIL", "")
JIRA_API_TOKEN = os.environ.get("JIRA_API_TOKEN", "")

JIRA_DOMAIN = os.environ.get("JIRA_DOMAIN", "your-site.atlassian.net")
PROJECT_KEY = os.environ.get("JIRA_PROJECT_KEY", "DRG")
BASE_URL = f"https://{JIRA_DOMAIN}/rest/api/3"

# ============================================================
# HELPERS
# ============================================================

auth = None
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json"
}


def init_auth():
    global auth
    if not JIRA_EMAIL or not JIRA_API_TOKEN:
        print("ERROR: Please fill in JIRA_EMAIL and JIRA_API_TOKEN at the top of the script.")
        sys.exit(1)
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)


def jira_request(method, endpoint, payload=None):
    """Make a Jira API request and return the JSON response."""
    url = f"{BASE_URL}/{endpoint}"
    response = requests.request(
        method,
        url,
        headers=headers,
        auth=auth,
        data=json.dumps(payload) if payload else None
    )
    if response.status_code >= 400:
        print(f"  ERROR [{response.status_code}]: {response.text}")
        return None
    if response.status_code == 204 or not response.text:
        return {}
    return response.json()


def get_project_id():
    """Fetch the numeric project ID for DRG."""
    data = jira_request("GET", f"project/{PROJECT_KEY}")
    if data:
        print(f"  Project found: {data['name']} (ID: {data['id']})")
        return data["id"]
    print("  ERROR: Could not find project. Check PROJECT_KEY.")
    sys.exit(1)


# ============================================================
# STEP 1: Create Components (ART, DEV, GD)
# ============================================================

def create_components(project_id):
    print("\n" + "=" * 50)
    print("STEP 1: Creating Components")
    print("=" * 50)

    components_data = [
        {"name": "ART", "description": "Art Team - 3D/2D art, VFX, environments, characters"},
        {"name": "DEV", "description": "Development Team - Programming, systems, Unity engineering"},
        {"name": "GD",  "description": "Game Design - Balancing, mechanics, level design"},
    ]

    created = {}
    for comp in components_data:
        payload = {
            "project": PROJECT_KEY,
            "name": comp["name"],
            "description": comp["description"],
        }
        result = jira_request("POST", "component", payload)
        if result and "id" in result:
            created[comp["name"]] = result["id"]
            print(f"  Created component: {comp['name']} (ID: {result['id']})")
        else:
            print(f"  Failed to create component: {comp['name']}")

    return created


# ============================================================
# STEP 2: Create Sample Tasks (one per component)
# ============================================================

def create_sample_tasks(components):
    print("\n" + "=" * 50)
    print("STEP 2: Creating Sample Tasks")
    print("=" * 50)

    tasks = [
        {
            "summary": "Create surrealistic rock environment",
            "description": "Design and model a surrealistic desert rock formation environment. "
                           "Include weathered sandstone pillars, floating rock fragments, "
                           "and otherworldly geological structures for the main arena.",
            "component": "ART",
            "priority": "High",        # דחוף מאוד
            "assignee": None,          # Set account ID string here if needed
        },
        {
            "summary": "Barbarian movement system in Unity",
            "description": "Implement the Barbarian character controller with WASD movement, "
                           "dash ability, jump mechanics, and camera-relative directional input. "
                           "Must integrate with the existing energy-based movement system.",
            "component": "DEV",
            "priority": "High",        # דחוף מאוד
            "assignee": None,
        },
        {
            "summary": "Tower balance pass - Wave 1-5",
            "description": "Balance tower damage, fire rate, range, and cost for the first 5 waves. "
                           "Create a spreadsheet documenting DPS curves and enemy HP scaling. "
                           "Ensure the basic tower is viable solo for wave 1-2.",
            "component": "GD",
            "priority": "Medium",      # בינוני
            "assignee": None,
        },
    ]

    created_keys = []
    for task in tasks:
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

        # Add component if it was created successfully
        comp_name = task["component"]
        if comp_name in components:
            payload["fields"]["components"] = [{"id": components[comp_name]}]

        # Add assignee if provided
        if task["assignee"]:
            payload["fields"]["assignee"] = {"accountId": task["assignee"]}

        result = jira_request("POST", "issue", payload)
        if result and "key" in result:
            created_keys.append(result["key"])
            print(f"  Created: {result['key']} - {task['summary']} "
                  f"[{comp_name}] [Priority: {task['priority']}]")
        else:
            print(f"  Failed to create task: {task['summary']}")

    return created_keys


# ============================================================
# STEP 3: Create Parent Task with 5 Sub-tasks
# ============================================================

def create_parent_with_subtasks():
    print("\n" + "=" * 50)
    print("STEP 3: Creating Parent Task + 5 Sub-tasks")
    print("=" * 50)

    # Create parent task
    parent_payload = {
        "fields": {
            "project": {"key": PROJECT_KEY},
            "summary": "Feature: Desert Biome - Full Implementation",
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{
                            "type": "text",
                            "text": "Complete implementation of the first desert biome including "
                                    "environment art, enemy spawning, tower placement zones, "
                                    "and boss encounter. This is the main deliverable broken "
                                    "into 5 phases."
                        }]
                    }
                ]
            },
            "issuetype": {"name": "Task"},
            "priority": {"name": "High"},
        }
    }

    parent = jira_request("POST", "issue", parent_payload)
    if not parent or "key" not in parent:
        print("  ERROR: Failed to create parent task.")
        return

    parent_key = parent["key"]
    print(f"  Created parent: {parent_key} - Desert Biome Full Implementation")

    # Create 5 sub-tasks
    subtasks = [
        {"summary": "Phase 1 - Greybox & Level Layout",       "priority": "High"},
        {"summary": "Phase 2 - Core Mechanics Integration",    "priority": "High"},
        {"summary": "Phase 3 - Art Pass & VFX",                "priority": "Medium"},
        {"summary": "Phase 4 - Balancing & Playtesting",       "priority": "Medium"},
        {"summary": "Phase 5 - Polish & Bug Fixes",            "priority": "Low"},
    ]

    for i, sub in enumerate(subtasks, 1):
        sub_payload = {
            "fields": {
                "project": {"key": PROJECT_KEY},
                "parent": {"key": parent_key},
                "summary": sub["summary"],
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [{
                                "type": "text",
                                "text": f"Placeholder for {sub['summary']}. "
                                        f"Fill in detailed requirements and acceptance criteria."
                            }]
                        }
                    ]
                },
                "issuetype": {"name": "Sub-task"},
                "priority": {"name": sub["priority"]},
            }
        }

        result = jira_request("POST", "issue", sub_payload)
        if result and "key" in result:
            print(f"    Sub-task {i}/5: {result['key']} - {sub['summary']} "
                  f"[{sub['priority']}]")
        else:
            print(f"    Failed to create sub-task: {sub['summary']}")


# ============================================================
# MAIN
# ============================================================

def main():
    print("=" * 50)
    print("  DRG - Jira Project Setup Script")
    print("  Desert Roguelike Game")
    print("=" * 50)

    init_auth()

    # Verify connection & get project ID
    print("\nVerifying connection...")
    project_id = get_project_id()

    # Step 1: Components
    components = create_components(project_id)

    # Step 2: Sample tasks
    create_sample_tasks(components)

    # Step 3: Parent + sub-tasks
    create_parent_with_subtasks()

    # Summary
    print("\n" + "=" * 50)
    print("  SETUP COMPLETE!")
    print("=" * 50)
    print(f"\n  Open your board: https://{JIRA_DOMAIN}/jira/software/projects/{PROJECT_KEY}/board")
    print("\n  Manual steps remaining:")
    print("  - Add custom workflow statuses (TESTING, SPRINT FAILED)")
    print("  - Set up automation rules (e.g. auto-close parent when all sub-tasks done)")
    print("  - Configure Sprint settings")
    print()


if __name__ == "__main__":
    main()