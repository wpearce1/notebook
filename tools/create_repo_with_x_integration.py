#!/usr/bin/env python3
"""Create a new local git repo scaffold with X.com integration."""

from __future__ import print_function

import argparse
import os
import subprocess
import sys
from pathlib import Path
from textwrap import dedent


README_TEMPLATE = """\
# {repo_name}

Starter repository with an X.com posting workflow.

## What is included

- `.github/workflows/post_to_x.yml`: Manual GitHub Actions workflow
- `scripts/post_to_x.py`: Python script that posts a tweet using X API credentials
- `.env.example`: Local development environment variable template

## Connect your X.com account

1. Create an app in the X Developer Portal and generate:
   - API key
   - API secret
   - Access token
   - Access token secret
2. Add repository secrets in GitHub:
   - `X_API_KEY`
   - `X_API_SECRET`
   - `X_ACCESS_TOKEN`
   - `X_ACCESS_TOKEN_SECRET`
3. Run **Actions -> Post to X -> Run workflow** and provide your message text.

## Local usage

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install tweepy
cp .env.example .env
# Fill your X credentials in .env
set -a && source .env && set +a
python3 scripts/post_to_x.py "Hello from {repo_name}!"
```
"""


ENV_TEMPLATE = """\
X_API_KEY=
X_API_SECRET=
X_ACCESS_TOKEN=
X_ACCESS_TOKEN_SECRET=
"""


POST_TO_X_SCRIPT = """\
#!/usr/bin/env python3
\"\"\"Post a message to X.com using account credentials from env vars.\"\"\"

import os
import sys

import tweepy


REQUIRED_ENV_VARS = (
    "X_API_KEY",
    "X_API_SECRET",
    "X_ACCESS_TOKEN",
    "X_ACCESS_TOKEN_SECRET",
)


def validate_env():
    missing = [name for name in REQUIRED_ENV_VARS if not os.getenv(name)]
    if missing:
        raise SystemExit(
            "Missing environment variables: {missing}".format(
                missing=", ".join(missing)
            )
        )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python scripts/post_to_x.py \\"<message>\\"")

    message = " ".join(sys.argv[1:]).strip()
    if not message:
        raise SystemExit("Message cannot be empty.")

    validate_env()

    client = tweepy.Client(
        consumer_key=os.environ["X_API_KEY"],
        consumer_secret=os.environ["X_API_SECRET"],
        access_token=os.environ["X_ACCESS_TOKEN"],
        access_token_secret=os.environ["X_ACCESS_TOKEN_SECRET"],
    )
    response = client.create_tweet(text=message)
    tweet_id = response.data.get("id") if response and response.data else "unknown"
    print("Posted successfully. Tweet id: {tweet_id}".format(tweet_id=tweet_id))


if __name__ == "__main__":
    main()
"""


WORKFLOW_TEMPLATE = """\
name: Post to X

on:
  workflow_dispatch:
    inputs:
      message:
        description: Message to publish on X
        required: true
        type: string

jobs:
  post:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: python -m pip install --upgrade pip tweepy

      - name: Publish message to X
        env:
          X_API_KEY: ${{ secrets.X_API_KEY }}
          X_API_SECRET: ${{ secrets.X_API_SECRET }}
          X_ACCESS_TOKEN: ${{ secrets.X_ACCESS_TOKEN }}
          X_ACCESS_TOKEN_SECRET: ${{ secrets.X_ACCESS_TOKEN_SECRET }}
        run: python scripts/post_to_x.py "${{ github.event.inputs.message }}"
"""


def write_text(path, content, executable=False):
    path.write_text(content, encoding="utf-8")
    if executable:
        mode = path.stat().st_mode
        path.chmod(mode | 0o111)


def run_command(command, cwd):
    subprocess.run(command, cwd=str(cwd), check=True)


def ensure_empty_directory(path):
    if path.exists():
        if not path.is_dir():
            raise SystemExit("Path exists and is not a directory: {path}".format(path=path))
        if any(path.iterdir()):
            raise SystemExit("Directory already exists and is not empty: {path}".format(path=path))
        return
    path.mkdir(parents=True)


def init_git_repository(repo_path):
    run_command(["git", "init"], cwd=repo_path)
    run_command(["git", "add", "."], cwd=repo_path)
    run_command(
        ["git", "commit", "-m", "Initial repository scaffold with X.com integration"],
        cwd=repo_path,
    )


def create_repo_scaffold(repo_path, repo_name):
    (repo_path / ".github" / "workflows").mkdir(parents=True, exist_ok=True)
    (repo_path / "scripts").mkdir(parents=True, exist_ok=True)

    write_text(repo_path / "README.md", README_TEMPLATE.format(repo_name=repo_name))
    write_text(repo_path / ".gitignore", ".env\n.venv/\n__pycache__/\n")
    write_text(repo_path / ".env.example", ENV_TEMPLATE)
    write_text(repo_path / "scripts" / "post_to_x.py", POST_TO_X_SCRIPT, executable=True)
    write_text(
        repo_path / ".github" / "workflows" / "post_to_x.yml",
        dedent(WORKFLOW_TEMPLATE),
    )
    write_text(repo_path / "requirements.txt", "tweepy\n")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Create a local repository scaffold connected to X.com posting tools."
    )
    parser.add_argument("repo_name", help="Name of the new repository directory.")
    parser.add_argument(
        "--target-dir",
        default=".",
        help="Directory where the repository directory should be created (default: current directory).",
    )
    parser.add_argument(
        "--skip-git-init",
        action="store_true",
        help="Skip git init/add/commit in the generated repository.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    target_dir = Path(args.target_dir).resolve()
    repo_path = target_dir / args.repo_name

    if not target_dir.exists():
        raise SystemExit("Target directory does not exist: {path}".format(path=target_dir))

    ensure_empty_directory(repo_path)
    create_repo_scaffold(repo_path=repo_path, repo_name=args.repo_name)

    if not args.skip_git_init:
        init_git_repository(repo_path)

    print("Created repository scaffold at {path}".format(path=repo_path))
    print("Next step: add your X credentials and run the workflow.")
    print(
        "Optional remote setup command:\n"
        "  gh repo create <owner>/{name} --source {path} --private --remote origin --push".format(
            name=args.repo_name,
            path=repo_path,
        )
    )


if __name__ == "__main__":
    sys.exit(main())
