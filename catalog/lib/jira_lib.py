"""Small Jira Cloud helpers shared by the triage and health check flows (synced as lib/jira_lib.py).

Credentials come from the environment: JIRA_USER and JIRA_TOKEN (the JIRA_API_TOKEN secret).
Every call is best effort: Jira being down must never stop an alert or a decision.
"""
import os
import requests


def _auth():
    return (os.environ["JIRA_USER"], os.environ["JIRA_TOKEN"])


def key_from_url(url):
    return (url or "").rstrip("/").rsplit("/", 1)[-1] if "/browse/" in (url or "") else ""


def create(base, project, type_id, summary, description, labels, priority=None):
    """Creates an issue and returns its browse URL, or '' if Jira refused."""
    fields = {"project": {"key": project}, "issuetype": {"id": str(type_id)}, "summary": summary[:250],
              "description": description, "labels": [l for l in labels if l]}
    if priority:
        fields["priority"] = {"name": priority}
    try:
        r = requests.post(f"{base}/rest/api/2/issue", auth=_auth(), json={"fields": fields}, timeout=30)
        if not r.ok and priority:
            fields.pop("priority")   # some team-managed projects hide the priority field
            r = requests.post(f"{base}/rest/api/2/issue", auth=_auth(), json={"fields": fields}, timeout=30)
        r.raise_for_status()
        url = f"{base}/browse/{r.json()['key']}"
        print(f"Jira: created {url}")
        return url
    except Exception as e:
        print(f"WARNING: Jira create failed: {e} {getattr(getattr(e, 'response', None), 'text', '')[:300]}")
        return ""


def comment(url, body):
    key = key_from_url(url)
    if not key:
        return False
    base = url.split("/browse/")[0]
    try:
        r = requests.post(f"{base}/rest/api/2/issue/{key}/comment", auth=_auth(), json={"body": body}, timeout=30)
        r.raise_for_status()
        print(f"Jira: commented on {key}")
        return True
    except Exception as e:
        print(f"WARNING: Jira comment failed: {e}")
        return False


def note(text):
    """Used by theme_to_prd: comments the decision on the theme's story and records it for the weekly report."""
    from events import record
    reason = os.environ.get("NOTE", "").strip()
    outcome = os.environ["OUTCOME"]
    body = text + (f"\n\nWhy: {reason}" if reason else "")
    comment(os.environ.get("URL", ""), body)
    record([{"app": os.environ["APP"], "source": "triage", "kind": outcome,
             "subject": os.environ["THEME"].replace("-", " "), "detail": reason or None, "url": os.environ.get("URL") or None}])
    print(f"{outcome}: {os.environ['THEME']}. {reason}")
