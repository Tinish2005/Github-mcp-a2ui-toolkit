from mcp.server.fastmcp import FastMCP
import requests
import os
from dotenv import load_dotenv
import base64
import urllib3

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# ✅ Create MCP server
mcp = FastMCP("github-tool")


# ✅ CORE FUNCTION (same logic as your tool)
def get_repo_data(repo: str):
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }

    repo_url = f"https://api.github.com/repos/{repo}"
    readme_url = f"https://api.github.com/repos/{repo}/readme"

    repo_resp = requests.get(repo_url, headers=headers, verify=False)

    if repo_resp.status_code != 200:
        return f"Error: {repo_resp.status_code}"

    repo_data = repo_resp.json()

    # ✅ Get README
    readme_resp = requests.get(readme_url, headers=headers, verify=False)

    preview = []
    if readme_resp.status_code == 200:
        content = base64.b64decode(readme_resp.json()["content"]).decode("utf-8")
        lines = content.split("\n")

        for line in lines:
            line = line.strip()
            if (
                line.startswith("<") or
                len(line) < 30 or
                "img" in line.lower()
            ):
                continue

            preview.append(line)

            if len(preview) == 5:
                break

    # ✅ Final output
    result = f"""
Repo Info:
Name: {repo_data.get('name')}
Owner: {repo_data.get('owner', {}).get('login')}
Stars: {repo_data.get('stargazers_count')}
Forks: {repo_data.get('forks_count')}
Language: {repo_data.get('language')}

Description:
{repo_data.get('description')}

README Preview:
"""

    for p in preview:
        result += f"\n• {p}"

    return result


# ✅ MCP TOOL
@mcp.tool()
def github_repo_info(repo: str) -> str:
    return get_repo_data(repo)


# ✅ Run server

if __name__ == "__main__":
    print("✅ MCP Server is running...")
    mcp.run()