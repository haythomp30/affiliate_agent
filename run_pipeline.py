#!/usr/bin/env python3
"""
run_pipeline.py — the autonomous affiliate business pipeline.

One command runs the whole loop:
1. Generate new posts (if any topics are available)
2. Build the site (HTML + index + sitemap)
3. Deploy site content to gh-pages branch (GitHub Pages serves from there)

Usage:
    python run_pipeline.py              # full loop
    python run_pipeline.py --no-push    # build only, no deploy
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

def deploy_to_gh_pages(message: str) -> str:
    """Commit site content and push to gh-pages branch."""
    # Switch to gh-pages branch
    run(["git", "checkout", "gh-pages"])
    
    # Add site content
    run(["git", "add", "-A"])
    
    # Check if there's anything to commit
    status = run(["git", "status", "--porcelain"])
    if not status.strip():
        print("Nothing to commit.")
        run(["git", "checkout", "main"])
        return ""
    
    run(["git", "commit", "-m", message])
    out = run(["git", "push", "origin", "gh-pages"])
    print(f"Deployed to gh-pages: {out}")
    
    # Switch back to main
    run(["git", "checkout", "main"])
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=1, help="Posts to generate")
    ap.add_argument("--no-push", action="store_true", help="Build only, skip deploy")
    ap.add_argument("--base-url", default="https://haythomp30.github.io/affiliate_agent")
    args = ap.parse_args()

    print("=== Affiliate Business Pipeline ===\n")

    # 1. Generate posts
    generate_posts(args.count)

    # 2. Build site
    build_site(args.base_url)

    # 3. Deploy to gh-pages
    if not args.no_push:
        deploy_to_gh_pages("auto: deploy site")

    print("\n✅ Pipeline complete")

if __name__ == "__main__":
    main()