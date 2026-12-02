"""Google Drive helpers for Kestra Product Ops.

Logs in with OAuth as the project's own Google account (secrets GDRIVE_CLIENT_ID,
GDRIVE_CLIENT_SECRET, GDRIVE_REFRESH_TOKEN, passed in as G_CLIENT_ID, G_CLIENT_SECRET,
G_REFRESH_TOKEN). The drive.file scope only sees files this project created.
"""
import json, os, requests

API = "https://www.googleapis.com/drive/v3/files"
UPLOAD = "https://www.googleapis.com/upload/drive/v3/files"
FOLDER = "application/vnd.google-apps.folder"
GOOGLE_DOC = "application/vnd.google-apps.document"


def login():
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["G_CLIENT_ID"], "client_secret": os.environ["G_CLIENT_SECRET"],
        "refresh_token": os.environ["G_REFRESH_TOKEN"], "grant_type": "refresh_token"})
    if not r.ok:
        raise SystemExit(f"Google login failed: {r.status_code} {r.text[:200]}. "
                         "If it says invalid_grant, the refresh token expired: run the token script again.")
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _q(text):
    return text.replace("\\", "\\\\").replace("'", "\\'")


def find(auth, name, parent, mime=None):
    q = f"name = '{_q(name)}' and '{parent}' in parents and trashed = false"
    if mime:
        q += f" and mimeType = '{mime}'"
    r = requests.get(API, headers=auth, timeout=30, params={"q": q, "fields": "files(id, webViewLink)", "spaces": "drive"})
    r.raise_for_status()
    files = r.json()["files"]
    return files[0] if files else None


def folder(auth, *path):
    """Finds or creates a folder path from the Drive root, e.g. folder(auth, "PRDs", "Geekasong")."""
    parent = "root"
    for name in path:
        hit = find(auth, name, parent, FOLDER)
        if not hit:
            r = requests.post(API, headers=auth, timeout=30, params={"fields": "id"},
                              json={"name": name, "mimeType": FOLDER, "parents": [parent]})
            r.raise_for_status()
            hit = r.json()
        parent = hit["id"]
    return parent


def upload(auth, name, parent, content, content_type, as_type=None, description="", replace=False):
    """Uploads bytes into a folder. as_type=GOOGLE_DOC converts HTML into a Google Doc.
    replace=True updates a file with the same name instead of adding a second one."""
    existing = find(auth, name, parent) if replace else None
    if existing:
        r = requests.patch(f"{UPLOAD}/{existing['id']}", headers={**auth, "Content-Type": content_type}, timeout=120,
                           params={"uploadType": "media", "fields": "id,webViewLink"}, data=content)
    else:
        meta = {"name": name, "parents": [parent], "description": description}
        if as_type:
            meta["mimeType"] = as_type
        b = "kestra-product-ops-boundary"
        body = (f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(meta)}\r\n"
                f"--{b}\r\nContent-Type: {content_type}\r\n\r\n").encode("utf-8") + content + f"\r\n--{b}--".encode()
        r = requests.post(UPLOAD, headers={**auth, "Content-Type": f"multipart/related; boundary={b}"}, timeout=120,
                          params={"uploadType": "multipart", "fields": "id,webViewLink"}, data=body)
    if not r.ok:
        raise SystemExit(f"Drive upload failed: {r.status_code} {r.text[:300]}")
    return r.json()
