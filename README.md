# Jira production automation

Python scripts (written with Claude from my spec) that I used to set up and maintain the Jira project for a student game production, so the producer didn't have to create and link dozens of tasks by hand.

| Script | What it does |
|---|---|
| `setup.py` | Creates project components, sample tasks and a parent task with sub-tasks |
| `jira_art_tasks.py` | Creates the art tasks and links each one to its existing epic. Never deletes or edits other issues |
| `jira_art_fix.py` | Re-links tasks that ended up without an epic and creates any missing ones |
| `jira_dates.py` | Finds the start-date field and sets start/due dates so tasks show on the timeline |

## Setup

```bash
pip install requests
export JIRA_EMAIL="you@example.com"
export JIRA_API_TOKEN="..."          # https://id.atlassian.com/manage-profile/security/api-tokens
export JIRA_DOMAIN="your-site.atlassian.net"
export JIRA_PROJECT_KEY="DRG"
python jira_art_tasks.py
```

Credentials are read from environment variables only. Never commit a token.
