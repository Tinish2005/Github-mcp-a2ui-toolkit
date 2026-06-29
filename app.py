from flask import Flask, jsonify, render_template
import os
import requests
import urllib3
from flask import Flask, jsonify
from dotenv import load_dotenv

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

app = Flask(__name__)

HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json"
}


def fetch_repo(owner, name):
    url = f"https://api.github.com/repos/{owner}/{name}"
    response = requests.get(url, headers=HEADERS, verify=False)
    if response.status_code != 200:
        return None, response.status_code
    return response.json(), 200


def fetch_issues(owner, name):
    url = f"https://api.github.com/repos/{owner}/{name}/issues?state=open&per_page=10"
    response = requests.get(url, headers=HEADERS, verify=False)
    if response.status_code != 200:
        return None, response.status_code
    data = response.json()
    issues_only = [item for item in data if "pull_request" not in item]
    return issues_only[:5], 200


def fetch_pull_requests(owner, name):
    url = f"https://api.github.com/repos/{owner}/{name}/pulls?state=open&per_page=10"
    response = requests.get(url, headers=HEADERS, verify=False)
    if response.status_code != 200:
        return None, response.status_code
    return response.json()[:5], 200


@app.route("/")
def home():
    return render_template("index.html")
   


@app.route("/repo/<owner>/<name>")
def repo(owner, name):
    data, status = fetch_repo(owner, name)
    if not data:
        return jsonify({
            "type": "error",
            "title": "Repository not found",
            "message": f"Could not fetch {owner}/{name}",
            "status_code": status
        }), status

    return jsonify({
        "type": "card",
        "title": data.get("full_name", f"{owner}/{name}"),
        "fields": [
            {"label": "Stars", "value": data.get("stargazers_count", 0)},
            {"label": "Forks", "value": data.get("forks_count", 0)},
            {"label": "Language", "value": data.get("language") or "N/A"},
            {"label": "Open Issues", "value": data.get("open_issues_count", 0)},
            {"label": "Description", "value": data.get("description") or "No description"}
        ],
        "actions": [
            {"label": "View Issues", "tool": "get_issues"},
            {"label": "View PRs", "tool": "get_pull_requests"}
        ]
    })


@app.route("/issues/<owner>/<name>")
def issues(owner, name):
    issues_data, status = fetch_issues(owner, name)
    if issues_data is None:
        return jsonify({
            "type": "error",
            "title": "Could not fetch issues",
            "message": f"Failed for {owner}/{name}",
            "status_code": status
        }), status

    items = []
    for issue in issues_data:
        items.append({
            "title": issue.get("title", "Untitled"),
            "subtitle": f"#{issue.get('number')} opened by {issue.get('user', {}).get('login', 'unknown')}",
            "actions": [
                {"label": "Open on GitHub", "url": issue.get("html_url")}
            ]
        })

    return jsonify({
        "type": "list",
        "title": f"Open Issues for {owner}/{name}",
        "items": items
    })


@app.route("/prs/<owner>/<name>")
def prs(owner, name):
    prs_data, status = fetch_pull_requests(owner, name)
    if prs_data is None:
        return jsonify({
            "type": "error",
            "title": "Could not fetch PRs",
            "message": f"Failed for {owner}/{name}",
            "status_code": status
        }), status

    items = []
    for pr in prs_data:
        items.append({
            "title": pr.get("title", "Untitled"),
            "subtitle": f"#{pr.get('number')} opened by {pr.get('user', {}).get('login', 'unknown')}",
            "actions": [
                {"label": "Open on GitHub", "url": pr.get("html_url")}
            ]
        })

    return jsonify({
        "type": "list",
        "title": f"Open Pull Requests for {owner}/{name}",
        "items": items
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)