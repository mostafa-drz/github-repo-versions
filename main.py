import os
import time
import requests
import pandas as pd
from semantic_version import Version
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

TOP_REPOS = 100          # configurable
API_DELAY = 0.25         # to avoid rate limits
OUTPUT_FILE = "repo_versions.csv"


# -----------------------------
# Fetch top repos by star count
# -----------------------------
def get_top_repositories(limit=TOP_REPOS):
    print(f"Fetching top {limit} repositories...")

    url = "https://api.github.com/search/repositories"
    params = {
        "q": "stars:>1",
        "sort": "stars",
        "order": "desc",
        "per_page": limit
    }

    r = requests.get(url, headers=HEADERS, params=params)
    r.raise_for_status()
    items = r.json()["items"]

    repos = []
    for item in items:
        repos.append({
            "full_name": item["full_name"],
            "owner": item["owner"]["login"],
            "name": item["name"],
            "stars": item["stargazers_count"]
        })

    return repos


# -----------------------------
# Fetch ALL tags for a repo
# -----------------------------
def fetch_all_tags(owner, repo):
    tags = []
    page = 1

    while True:
        url = f"https://api.github.com/repos/{owner}/{repo}/tags"
        params = {"per_page": 100, "page": page}

        resp = requests.get(url, headers=HEADERS, params=params)
        if resp.status_code == 403:
            print("Rate limit hit, sleeping 60s...")
            time.sleep(60)
            continue

        resp.raise_for_status()
        data = resp.json()

        if not data:
            break

        for t in data:
            tags.append({
                "raw": t["name"],
                "commit_sha": t["commit"]["sha"]
            })

        page += 1
        time.sleep(API_DELAY)

    return tags


# -----------------------------
# Parse semver tags
# -----------------------------
def parse_semver(repo_full_name, tags):
    versions = []

    for t in tags:
        raw = t["raw"]
        cleaned = raw.lstrip('v')

        try:
            v = Version(cleaned)
            versions.append({
                "repo": repo_full_name,
                "raw": raw,
                "major": v.major,
                "minor": v.minor,
                "patch": v.patch,
                "commit_sha": t["commit_sha"]
            })
        except ValueError:
            continue

    return versions


# -----------------------------
# Main workflow
# -----------------------------
def main():
    repos = get_top_repositories(TOP_REPOS)
    all_entries = []

    for repo in repos:
        full = repo["full_name"]
        print(f"\n📦 Processing {full} ({repo['stars']}⭐)")

        tags = fetch_all_tags(repo["owner"], repo["name"])
        print(f"  → Found {len(tags)} tags")

        parsed = parse_semver(full, tags)
        print(f"  → Valid SemVer: {len(parsed)}")

        all_entries.extend(parsed)

    # Save to CSV
    df = pd.DataFrame(all_entries)
    df.to_csv(OUTPUT_FILE, index=False)

    print(f"\n🎉 Done! Saved {len(df)} rows to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
