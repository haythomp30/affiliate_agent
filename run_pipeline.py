#!/usr/bin/env python3
"""
run_pipeline.py — the autonomous affiliate business pipeline.

One command runs the whole loop:
1. Generate new posts (if any topics are available)
2. Build the site (HTML + index + sitemap)
3. Commit and push to GitHub (triggers GitHub Actions deploy)

Usage:
    python run_pipeline.py              # full loop
    python run_pipeline.py --no-push    # build only, no commit/push
"""
import argparse
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def run(cmd: list, cwd: str = None) -> str:
    """Run a command and return output. Raises on failure."""
    result = subprocess.run(cmd, cwd=cwd or str(BASE_DIR), capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{result.stderr}")
    return result.stdout

def generate_posts(count: int = 1) -> str:
    """Generate new posts."""
    out = run(["python3", "generate_posts.py", "--count", str(count)])
    print(out)
    return out

def build_site(base_url: str) -> str:
    """Build the site."""
    out = run(["python3", "build.py", "--base-url", base_url])
    print(out)
    return out

def commit_and_push(message: str) -> str:
    """Commit changes and push to GitHub."""
    run(["git", "add", "-A"])
    # Check if there's anything to commit
    status = run(["git", "status", "--porcelain"])
    if not status.strip():
        print("Nothing to commit.")
        return ""
    run(["git", "commit", "-m", message])
    # Pull remote changes first to avoid non-fast-forward rejection
    run(["git", "pull", "--rebase", "origin", "main"])
    out = run(["git", "push", "origin", "main"])
    print(f"Pushed to GitHub: {out}")
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=1, help="Posts to generate")
    ap.add_argument("--no-push", action="store_true", help="Build only, skip commit/push")
    ap.add_argument("--base-url", default="https://haythomp.github.io/affiliate_agent")
    args = ap.parse_args()

    print("=== Affiliate Business Pipeline ===\n")

    # 1. Generate posts
    generate_posts(args.count)

    # 2. Build site
    build_site(args.base_url)

    # 3. Commit and push
    if not args.no_push:
        commit_and_push("auto: generate posts + build site")

    print("\n✅ Pipeline complete")

if __name__ == "__main__":
    main()