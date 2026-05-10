from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from urllib.parse import quote_plus

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

DATA_FILE = Path("data/applications.json")
PLATFORMS = {
    "LinkedIn": "https://www.linkedin.com/jobs/search/?keywords={query}&location={location}",
    "Indeed": "https://www.indeed.com/jobs?q={query}&l={location}",
    "Glassdoor": "https://www.glassdoor.com/Job/jobs.htm?sc.keyword={query}&locT=C&locId=1&locKeyword={location}",
    "Wellfound": "https://wellfound.com/jobs?query={query}&location={location}",
    "Google Jobs": "https://www.google.com/search?q={query}+jobs+in+{location}",
}


def ensure_data_file() -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text("[]", encoding="utf-8")


def load_applications() -> list[dict]:
    ensure_data_file()
    raw = DATA_FILE.read_text(encoding="utf-8")
    return json.loads(raw)


def save_applications(records: list[dict]) -> None:
    DATA_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")


def build_links(query: str, location: str) -> list[dict[str, str]]:
    encoded_query = quote_plus(query)
    encoded_location = quote_plus(location)
    links: list[dict[str, str]] = []

    for platform, template in PLATFORMS.items():
        url = template.format(query=encoded_query, location=encoded_location)
        links.append({"platform": platform, "url": url})

    return links


@app.route("/", methods=["GET", "POST"])
def index():
    links: list[dict[str, str]] = []
    query = ""
    location = ""

    if request.method == "POST":
        query = request.form.get("query", "").strip()
        location = request.form.get("location", "").strip()
        if query and location:
            links = build_links(query, location)

    applications = sorted(
        load_applications(), key=lambda row: row["created_at"], reverse=True
    )

    return render_template(
        "index.html",
        links=links,
        query=query,
        location=location,
        applications=applications,
    )


@app.post("/applications")
def create_application():
    role = request.form.get("role", "").strip()
    company = request.form.get("company", "").strip()
    platform = request.form.get("platform", "").strip()
    link = request.form.get("link", "").strip()
    notes = request.form.get("notes", "").strip()

    if role and company and platform:
        records = load_applications()
        next_id = max((item["id"] for item in records), default=0) + 1
        records.append(
            {
                "id": next_id,
                "role": role,
                "company": company,
                "platform": platform,
                "link": link,
                "notes": notes,
                "status": "Saved",
                "created_at": datetime.utcnow().isoformat(),
            }
        )
        save_applications(records)

    return redirect(url_for("index"))


@app.post("/applications/<int:app_id>/status")
def update_status(app_id: int):
    new_status = request.form.get("status", "Saved")
    records = load_applications()

    for item in records:
        if item["id"] == app_id:
            item["status"] = new_status
            break

    save_applications(records)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
