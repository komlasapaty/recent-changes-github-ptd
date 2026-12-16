from datetime import datetime, timezone
from urllib.parse import urlencode

import requests
from flask import Flask, render_template

app = Flask(__name__)
API_URL = "https://en.wikipedia.org/w/api.php"
HEADERS = {
    "User-Agent": "recent-changes-github-ptd/1.0 (https://github.com/komlasapaty/recent-changes-github-ptd)"
}


@app.get("/")
def index():
    changes = []
    error = None
    try:
        response = requests.get(
            API_URL,
            params={
                "action": "query", "format": "json", "formatversion": 2,
                "list": "recentchanges", "rctype": "edit|new",
                "rcnamespace": 0, "rclimit": 20,
                "rcprop": "title|timestamp|user|comment|ids",
            },
            headers=HEADERS, timeout=15,
        )
        response.raise_for_status()
        payload = response.json()
        if "error" in payload:
            raise ValueError("Wikimedia API returned an error")
        for change in payload["query"]["recentchanges"]:
            changes.append({
                "title": change["title"],
                "user": change.get("user", "Hidden user"),
                "timestamp": change["timestamp"],
                "comment": change.get("comment", ""),
                "url": "https://en.wikipedia.org/w/index.php?" + urlencode({
                    "title": change["title"], "diff": change["revid"],
                    "oldid": change["old_revid"],
                }),
            })
    except (requests.RequestException, ValueError, KeyError, TypeError):
        app.logger.warning("Could not fetch recent changes from Wikipedia")
        changes = []
        error = "Wikipedia is unavailable right now. Please try refreshing in a moment."
    return render_template(
        "index.html", changes=changes, error=error,
        fetched_at=datetime.now(timezone.utc).strftime("%H:%M:%S UTC"),
    ), 502 if error else 200


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
