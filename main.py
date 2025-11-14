import os
import asyncio
import httpx
import pandas as pd
from semantic_version import Version
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

# Configuration
TOP_REPOS = 100                      # number of top repositories to fetch
MIN_STARS = 1000                     # minimum stars filter
API_DELAY = 0.25                     # delay between tag page requests
OUTPUT_FILE = "repo_versions.csv"    # output CSV file
MAX_CONCURRENT = 10                  # max concurrent repo processing

# Package manager ecosystems (comment out languages you don't want)
LANGUAGES = [
    "javascript",   # npm
    "typescript",   # npm
    "python",       # PyPI
    "rust",         # crates.io
    "go",           # Go modules
    "java",         # Maven/Gradle
    "csharp",       # NuGet
    "ruby",         # RubyGems
    # "php",        # Composer
    # "swift",      # Swift Package Manager
    # "kotlin",     # Maven/Gradle
]


# -----------------------------
# Fetch top repos by star count
# -----------------------------
async def get_top_repositories(client: httpx.AsyncClient, limit=TOP_REPOS):
    # Build query with language filters
    language_query = " ".join([f"language:{lang}" for lang in LANGUAGES])
    query = f"stars:>{MIN_STARS} ({language_query})"

    print(f"Fetching top {limit} repositories...")
    print(f"Query: {query}")

    url = "https://api.github.com/search/repositories"
    params = {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": limit
    }

    response = await client.get(url, headers=HEADERS, params=params)
    response.raise_for_status()
    items = response.json()["items"]

    repos = []
    for item in items:
        repos.append({
            "full_name": item["full_name"],
            "owner": item["owner"]["login"],
            "name": item["name"],
            "stars": item["stargazers_count"],
            "language": item.get("language", "Unknown")
        })

    return repos


# -----------------------------
# Fetch ALL tags for a repo
# -----------------------------
async def fetch_all_tags(client: httpx.AsyncClient, owner, repo):
    tags = []
    page = 1

    while True:
        url = f"https://api.github.com/repos/{owner}/{repo}/tags"
        params = {"per_page": 100, "page": page}

        try:
            response = await client.get(url, headers=HEADERS, params=params)

            if response.status_code == 403:
                print(f"  ⚠️  Rate limit hit for {owner}/{repo}, sleeping 60s...")
                await asyncio.sleep(60)
                continue

            response.raise_for_status()
            data = response.json()

            if not data:
                break

            for t in data:
                tags.append({
                    "raw": t["name"],
                    "commit_sha": t["commit"]["sha"]
                })

            page += 1
            await asyncio.sleep(API_DELAY)

        except Exception as e:
            print(f"  ❌ Error fetching tags for {owner}/{repo}: {e}")
            break

    return tags


# -----------------------------
# Parse semver tags
# -----------------------------
def parse_semver(repo_full_name, tags, language):
    """Synchronous - no I/O needed"""
    versions = []

    for t in tags:
        raw = t["raw"]
        cleaned = raw.lstrip('v')

        try:
            v = Version(cleaned)
            versions.append({
                "repo": repo_full_name,
                "language": language,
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
# Process a single repository
# -----------------------------
async def process_repository(client: httpx.AsyncClient, repo):
    """Process one repo: fetch tags and parse versions"""
    full = repo["full_name"]
    language = repo.get("language", "Unknown")
    print(f"\n📦 Processing {full} ({repo['stars']}⭐) [{language}]")

    tags = await fetch_all_tags(client, repo["owner"], repo["name"])
    print(f"  → Found {len(tags)} tags")

    parsed = parse_semver(full, tags, language)
    print(f"  → Valid SemVer: {len(parsed)}")

    return parsed


# -----------------------------
# Process repos with concurrency control
# -----------------------------
async def process_repos_parallel(client: httpx.AsyncClient, repos):
    """
    Process repos in parallel with concurrency limit.
    Like: Promise.all() but with a concurrency limit
    """
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)

    async def process_with_semaphore(repo):
        async with semaphore:
            return await process_repository(client, repo)

    # Run all repos concurrently (with limit)
    # This is like: await Promise.all(repos.map(repo => processRepo(repo)))
    results = await asyncio.gather(
        *[process_with_semaphore(repo) for repo in repos],
        return_exceptions=True
    )

    # Flatten results and filter out errors
    all_entries = []
    for result in results:
        if isinstance(result, list):
            all_entries.extend(result)
        elif isinstance(result, Exception):
            print(f"  ⚠️  Error: {result}")

    return all_entries


# -----------------------------
# Main workflow
# -----------------------------
async def main():
    # Create a single HTTP client for all requests (connection pooling)
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Fetch top repos
        repos = await get_top_repositories(client, TOP_REPOS)

        print(f"\n🚀 Processing {len(repos)} repositories in parallel (max {MAX_CONCURRENT} concurrent)...")

        # Process all repos in parallel
        all_entries = await process_repos_parallel(client, repos)

        # Save to CSV
        df = pd.DataFrame(all_entries)
        df.to_csv(OUTPUT_FILE, index=False)

        print(f"\n🎉 Done! Saved {len(df)} rows to {OUTPUT_FILE}")


if __name__ == "__main__":
    # Entry point - like calling an async function in TypeScript
    asyncio.run(main())
