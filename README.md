# GitHub Repository Versions

A Python script that fetches the top GitHub repositories by star count and analyzes their semantic versioning tags.

## Features

- Fetches top N repositories from GitHub (default: 100)
- Retrieves all tags for each repository
- Parses and validates semantic versioning tags
- Exports results to CSV format with version components (major, minor, patch)

## Prerequisites

- Python 3.12+ (managed automatically by uv)
- [uv](https://docs.astral.sh/uv/) package manager
- GitHub Personal Access Token

## Setup

### 1. Install uv (if not already installed)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clone/Navigate to the project directory

```bash
cd github-repo-versions
```

### 3. Install dependencies

uv will automatically create a virtual environment and install all dependencies:

```bash
uv sync
```

### 4. Configure GitHub Token

Create a `.env` file from the template:

```bash
cp .env.example .env
```

Edit the `.env` file and add your GitHub Personal Access Token:

```
GITHUB_TOKEN=ghp_your_actual_token_here
```

**To create a GitHub token:**
1. Go to https://github.com/settings/tokens
2. Click "Generate new token" (classic)
3. Select scopes: `public_repo` (or `repo` for private repositories)
4. Copy the generated token to your `.env` file

## Usage

Run the script using uv:

```bash
uv run main.py
```

Or activate the virtual environment and run directly:

```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python main.py
```

## Configuration

You can modify these constants in `main.py`:

- `TOP_REPOS`: Number of repositories to fetch (default: 100)
- `API_DELAY`: Delay between API calls in seconds (default: 0.25)
- `OUTPUT_FILE`: Output CSV filename (default: "repo_versions.csv")

## Output

The script generates `repo_versions.csv` with the following columns:

- `repo`: Repository full name (owner/name)
- `raw`: Raw tag name
- `major`: Major version number
- `minor`: Minor version number
- `patch`: Patch version number
- `commit_sha`: Git commit SHA for the tag

## Dependencies

- `requests`: HTTP library for API calls
- `pandas`: Data manipulation and CSV export
- `semantic-version`: SemVer parsing and validation
- `python-dotenv`: Environment variable management

All dependencies are managed via `pyproject.toml` and installed with uv.

## Project Structure

```
github-repo-versions/
├── .env                 # Your environment variables (git-ignored)
├── .env.example         # Template for environment variables
├── .gitignore          # Git ignore rules
├── .python-version     # Python version specification
├── .venv/              # Virtual environment (auto-created by uv)
├── main.py             # Main script
├── pyproject.toml      # Project configuration and dependencies
├── uv.lock             # Locked dependency versions
└── README.md           # This file
```

## Rate Limiting

The script includes basic rate limit handling:
- Waits 60 seconds when hitting GitHub API rate limits
- Includes configurable delay between requests (`API_DELAY`)

For better rate limits, ensure you're using an authenticated token.
