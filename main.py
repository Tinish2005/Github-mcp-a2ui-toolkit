import os
import requests
from dotenv import load_dotenv
import base64
import urllib3

# 🔇 Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ✅ Load environment variables
load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# ✅ Fetch Repo Info
def get_repo_info(repo):
    url = f"https://api.github.com/repos/{repo}"

    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }

    response = requests.get(url, headers=headers, verify=False)

    if response.status_code == 200:
        data = response.json()
        return {
            "name": data.get("name", "N/A"),
            "owner": data.get("owner", {}).get("login", "N/A"),
            "stars": data.get("stargazers_count", 0),
            "forks": data.get("forks_count", 0),
            "language": data.get("language", "N/A"),
            "description": data.get("description") or "No description"
        }
    else:
        return {"error": f"Error fetching repo info: {response.status_code}"}


# ✅ Fetch README Preview (cleaned)
def get_readme_preview(repo):
    url = f"https://api.github.com/repos/{repo}/readme"

    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }

    response = requests.get(url, headers=headers, verify=False)

    if response.status_code == 200:
        data = response.json()
        content = base64.b64decode(data["content"]).decode("utf-8")

        lines = content.split("\n")
        clean_lines = []

        for line in lines:
            line = line.strip()

            # ✅ Skip unwanted lines
            if (
                line.startswith("<") or
                line.startswith("!") or
                line.startswith("[") or
                line.startswith("-") or
                "img" in line.lower() or
                "source" in line.lower() or
                len(line) < 30
            ):
                continue

            clean_lines.append(line)

        return clean_lines[:5]

    else:
        return ["No README available"]


# ✅ Main Program
if __name__ == "__main__":
    repo = input("Enter repo (owner/repo): ").strip()

    print("\nFetching Repo Info...\n")

    info = get_repo_info(repo)

    if "error" in info:
        print(info["error"])
    else:
        print("✅ Repo Info\n")

        print(f"Name: {info['name']}")
        print(f"Owner: {info['owner']}")
        print(f"Stars: {info['stars']}")
        print(f"Forks: {info['forks']}")
        print(f"Language: {info['language']}")

        print(f"\nDescription:\n{info['description']}\n")

        print("README Preview:\n")

        preview = get_readme_preview(repo)

        for line in preview:
            print(f"• {line}")