# GitHub Repository Versions

A Python script that fetches the top GitHub repositories by star count and analyzes their semantic versioning tags.

## Features

- **Async/parallel processing** for fast data collection
- **Language filtering** to target specific package managers (npm, PyPI, crates.io, etc.)
- Fetches top N repositories by star count (configurable)
- Retrieves all tags for each repository
- Parses and validates semantic versioning tags
- Exports to CSV with version components (major, minor, patch) and language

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

Edit these settings at the top of `main.py`:

### Basic Settings
- `TOP_REPOS`: Number of repositories to fetch (default: 100)
- `MIN_STARS`: Minimum stars filter (default: 1000)
- `API_DELAY`: Delay between tag page requests (default: 0.25 seconds)
- `OUTPUT_FILE`: Output CSV filename (default: "repo_versions.csv")
- `MAX_CONCURRENT`: Max concurrent repos to process (default: 10)

### Package Manager Filters
The `LANGUAGES` list filters repositories by programming language/package manager:

```python
LANGUAGES = [
    "javascript",   # npm
    "typescript",   # npm
    "python",       # PyPI
    "rust",         # crates.io
    "go",           # Go modules
    "java",         # Maven/Gradle
    "csharp",       # NuGet
    "ruby",         # RubyGems
]
```

**To customize:** Comment out languages you don't want, or add others like `php`, `swift`, `kotlin`, etc.

## Output

The script generates `repo_versions.csv` with the following columns:

- `repo`: Repository full name (owner/name)
- `language`: Programming language
- `raw`: Raw tag name
- `major`: Major version number
- `minor`: Minor version number
- `patch`: Patch version number
- `commit_sha`: Git commit SHA for the tag

## Dependencies

- `httpx`: Async HTTP client for API calls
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
