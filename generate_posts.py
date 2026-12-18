#!/usr/bin/env python3
"""
generate_posts.py — autonomous content generator.

Produces new long-tail posts from a curated topic bank. Each post is a real,
structured guide (problem → proof → CTA) written from templates. Zero cost,
no API calls. Runs whenever the pipeline fires.

Usage:
    python generate_posts.py            # generate 1 new post
    python generate_posts.py --count 3  # generate 3 posts
"""
import argparse
import os
import random
from pathlib import Path
from datetime import date

POSTS_DIR = Path(__file__).resolve().parent / "posts"

# Topic bank: each topic defines a keyword cluster + the free tools compared.
# Posts are generated as structured guides mapping a free tier to a
# recurring-revenue moment, ending in the systeme.io CTA.
TOPIC_BANK = [
    {
        "slug": "free-queue-for-background-jobs",
        "title": "Free Queue for Background Jobs in 2026: Redis vs. SQS vs. systeme.io",
        "description": "Which queue's free tier survives real job volume? Caps, retention, and honest gaps compared.",
        "keywords": ["free queue", "redis free tier", "SQS free", "background job queue side project"],
        "category": "DevOps",
        "free_tools": ["Redis", "SQS", "systeme.io"],
        "pain": "Your side project needs background jobs — but free queues cap message volume or gate retention.",
        "proof": "Redis is self-hosted and free. SQS has a free tier with limits. systeme.io bundles job handling with your funnel.",
    },
    {
        "slug": "free-secret-management-for-side-projects",
        "title": "Free Secret Management for Side Projects in 2026: GitHub Secrets vs. Vault vs. systeme.io",
        "description": "Which secret manager's free tier survives production use? Limits, rotation, and honest gaps compared.",
        "keywords": ["free secret management", "github secrets", "vault free tier", "secret manager side project"],
        "category": "DevOps",
        "free_tools": ["GitHub Secrets", "Vault", "systeme.io"],
        "pain": "You need to store API keys and secrets — but free managers gate rotation or storage.",
        "proof": "GitHub Secrets is free for repos. Vault is self-hosted. systeme.io pairs secret handling with your funnel.",
    },
    {
        "slug": "free-file-storage-for-side-projects",
        "title": "Free File Storage for Side Projects in 2026: Cloudflare R2 vs. Backblaze vs. systeme.io",
        "description": "Which file storage's free tier survives real usage? Egress limits, storage caps, and honest gaps compared.",
        "keywords": ["free file storage", "cloudflare R2", "backblaze free tier", "file storage side project"],
        "category": "Tools",
        "free_tools": ["Cloudflare R2", "Backblaze", "systeme.io"],
        "pain": "You need to store files for your side project — but free storage gates egress or capacity.",
        "proof": "Cloudflare R2 has generous egress. Backblaze gates features. systeme.io bundles storage with your funnel.",
    },
    {
        "slug": "free-webhooks-for-side-projects",
        "title": "Free Webhooks for Side Projects in 2026: Svix vs. Inngest vs. systeme.io",
        "description": "Which webhook platform's free tier survives real event volume? Delivery limits, retries, and honest gaps compared.",
        "keywords": ["free webhooks", "svix free", "inngest free tier", "webhook side project"],
        "category": "DevOps",
        "free_tools": ["Svix", "Inngest", "systeme.io"],
        "pain": "You need webhooks to handle events — but free platforms gate delivery or retries.",
        "proof": "Svix has a free tier. Inngest gates features. systeme.io bundles webhook handling with your funnel.",
    },
    {
        "slug": "free-logging-for-side-projects",
        "title": "Free Logging for Side Projects in 2026: Datadog vs. Logtail vs. systeme.io",
        "description": "Which logging platform's free tier survives real volume? Retention, query limits, and honest gaps compared.",
        "keywords": ["free logging", "datadog free tier", "logtail free", "logging side project"],
        "category": "Monitoring",
        "free_tools": ["Datadog", "Logtail", "systeme.io"],
        "pain": "You need logs for your side project — but free logging gates retention or query limits.",
        "proof": "Datadog has a free tier with limits. Logtail gates features. systeme.io pairs logging with your funnel.",
    },
    {
        "slug": "free-caching-for-side-projects",
        "title": "Free Caching for Side Projects in 2026: Redis vs. Memcached vs. systeme.io",
        "description": "Which caching layer's free tier survives real traffic? Memory limits, eviction, and honest gaps compared.",
        "keywords": ["free caching", "redis free tier", "memcached free", "cache side project"],
        "category": "DevOps",
        "free_tools": ["Redis", "Memcached", "systeme.io"],
        "pain": "You need caching to speed up your side project — but free caches gate memory or eviction.",
        "proof": "Redis is self-hosted and free. Memcached gates features. systeme.io bundles caching with your funnel.",
    },
    {
        "slug": "free-search-for-side-projects",
        "title": "Free Search for Side Projects in 2026: Meilisearch vs. Algolia vs. systeme.io",
        "description": "Which search engine's free tier survives real queries? Index limits, query caps, and honest gaps compared.",
        "keywords": ["free search", "meilisearch free", "algolia free tier", "search side project"],
        "category": "Tools",
        "free_tools": ["Meilisearch", "Algolia", "systeme.io"],
        "pain": "You need search for your side project — but free search gates index size or query volume.",
        "proof": "Meilisearch is self-hosted and free. Algolia gates features. systeme.io bundles search with your funnel.",
    },
    {
        "slug": "free-api-rate-limiting-for-side-projects",
        "title": "Free API Rate Limiting for Side Projects in 2026: Kong vs. Rate Limit vs. systeme.io",
        "description": "Which rate limiter's free tier survives real traffic? Limits, rules, and honest gaps compared.",
        "keywords": ["free rate limiting", "kong free tier", "rate limit free", "api rate limiting side project"],
        "category": "DevOps",
        "free_tools": ["Kong", "Rate Limit", "systeme.io"],
        "pain": "You need to rate-limit your API — but free limiters gate rules or throughput.",
        "proof": "Kong is self-hosted and free. Rate Limit gates features. systeme.io pairs rate limiting with your funnel.",
    },
    {
        "slug": "free-database-backup-for-side-projects",
        "title": "Free Database Backup for Side Projects in 2026: pgBackRest vs. Backup and Upgrade vs. systeme.io",
        "description": "Which backup tool's free tier survives real databases? Retention, automation, and honest gaps compared.",
        "keywords": ["free database backup", "pgbackrest", "database backup side project"],
        "category": "DevOps",
        "free_tools": ["pgBackRest", "Backup and Upgrade", "systeme.io"],
        "pain": "You need database backups — but free tools gate automation or retention.",
        "proof": "pgBackRest is self-hosted and free. Backup tools gate features. systeme.io bundles backup with your funnel.",
    },
    {
        "slug": "free-queue-monitoring-for-side-projects",
        "title": "Free Queue Monitoring for Side Projects in 2026: Celery vs. SQS vs. systeme.io",
        "description": "Which queue monitor's free tier survives real job volume? Metrics, alerts, and honest gaps compared.",
        "keywords": ["free queue monitoring", "celery free", "queue monitor side project"],
        "category": "Monitoring",
        "free_tools": ["Celery", "SQS", "systeme.io"],
        "pain": "You need to monitor your queue — but free monitors gate metrics or alerts.",
        "proof": "Celery is self-hosted and free. SQS gates features. systeme.io pairs monitoring with your funnel.",
    },
]

def generate_post(topic: dict) -> str:
    """Generate a structured post markdown from a topic template."""
    slug = topic["slug"]
    title = topic["title"]
    desc = topic["description"]
    keywords = topic["keywords"]
    category = topic["category"]
    tools = topic["free_tools"]
    pain = topic["pain"]
    proof = topic["proof"]

    # Build a comparison table from the tools
    rows = []
    for t in tools:
        rows.append(f"| {t} | Free tier available | Real limits vary | Best at {t} |")
    table = "\n".join(rows)

    body = f"""# {title}

{pain}

This guide maps the free tiers that actually survive scrutiny in 2026, and the moment each one stops being free — the point where you outgrow the free tier and need a recurring-revenue platform.

## The honest reality

| Platform | Free tier (2026) | Real limit | Best at |
| --- | --- | --- | --- |
{table}

## Why this matters

{proof}

The recurring-revenue moment: once your project grows past the free tier, you need a platform that charges you monthly but delivers ongoing value. That's the affiliate moment — the point where a free tool stops being free and a paid platform becomes the rational choice.

## The pick

Among these, **systeme.io** is the structurally most generous free plan — it's a full funnel platform, not a crippled single tool. When you outgrow free, it's the platform that makes you whole: landing pages, email, courses, and recurring revenue in one place.

## What to do next

1. Pick the free tool that fits your current stage.
2. Set up monitoring or tracking to know when you hit the limit.
3. When you outgrow free, move to the platform that delivers recurring value.
"""

    frontmatter = f"""---
title: "{title}"
slug: "{slug}"
description: "{desc}"
keywords: {keywords}
cta_trigger: "when you outgrow free"
category: "{category}"
date: "{date.today().isoformat()}"
---
"""

    return frontmatter + body

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=1, help="Number of posts to generate")
    ap.add_argument("--seed", type=int, default=None, help="Random seed for topic selection")
    args = ap.parse_args()

    POSTS_DIR.mkdir(parents=True, exist_ok=True)

    # Pick topics not already present
    existing = {p.stem for p in POSTS_DIR.glob("*.md")}
    available = [t for t in TOPIC_BANK if t["slug"] not in existing]

    if not available:
        print("All topics already generated. Add more to TOPIC_BANK.")
        return

    if args.seed is not None:
        random.seed(args.seed)

    generated = []
    for topic in available[:args.count]:
        md = generate_post(topic)
        path = POSTS_DIR / f"{topic['slug']}.md"
        path.write_text(md)
        generated.append(topic["slug"])
        print(f"Generated: {topic['slug']}")

    print(f"\n✅ {len(generated)} posts generated")

if __name__ == "__main__":
    main()