#!/usr/bin/env python3
"""
build.py — the affiliate content pipeline engine.

Reads posts/*.md, turns each into a styled HTML page in site/, injects a
branded CTA block, regenerates the index listing every post, and writes a
sitemap.xml. One command: `python build.py`.

Usage:
    python build.py [--base-url https://haythomp.github.io/affiliate]

CTA is locked in here so every post gets the same recurring-revenue block.
"""

import argparse
import os
import re
import html
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent
POSTS_DIR = BASE_DIR / "posts"
SITE_DIR = BASE_DIR / "site"


def join_base(base: str, path: str = "") -> str:
    """Prefix a generated link with the project-site base URL.

    `base` is the full project origin, e.g. "https://haythomp.github.io/affiliate_agent".
    `path` is empty (origin root) or "posts/slug.html". Root-absolute "/" links
    become <base>/ so they resolve on a project site (owner.github.io/affiliate_agent/).
    """
    base = (base or "").rstrip("/")
    if base == "":
        return path or "/"
    return f"{base}/{path}".rstrip("/") if path else (base + "/")

# --- LOCKED PARTNERSHIP (do not edit per-post) ---
CTA_URL = "https://systeme.io/haythomp"
CTA_NAME = "systeme.io"
CTA_RECURRING = "60%"

# The phrase (from a post's frontmatter) that triggers CTA injection.
# If a post has no cta_trigger in frontmatter, we fall back to this.
DEFAULT_CTA_TRIGGER = "when you outgrow free"


# ---------------------------------------------------------------------------
# Frontmatter parsing (minimal, dependency-free)
# ---------------------------------------------------------------------------
def parse_frontmatter(md_text: str):
    """Split YAML frontmatter from body. Returns (dict, body)."""
    m = re.match(r"\A---\s*\n(.*?)\n---\s*\n(.*)\Z", md_text, re.DOTALL)
    if not m:
        return {}, md_text
    fm_text, body = m.group(1), m.group(2)
    data = {}
    for line in fm_text.splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            val = val.strip().strip('"').strip("'")
            # simple list support: keywords: ["a", "b"]
            if val.startswith("[") and val.endswith("]"):
                inner = val[1:-1]
                data[key.strip()] = [
                    x.strip().strip('"').strip("'") for x in inner.split(",") if x.strip()
                ]
            else:
                data[key.strip()] = val
    return data, body


# ---------------------------------------------------------------------------
# Markdown -> HTML (dependency-free, good enough for our structured posts)
# ---------------------------------------------------------------------------
def md_inline(text: str) -> str:
    """Very small inline markdown: **bold**, *italic*, `code`, [x](y)."""
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def md_to_html(body: str) -> str:
    """Dependency-free block-level markdown -> HTML. Tables are handled inline
    so they survive the line-by-line conversion (no double-escaping)."""
    lines = body.splitlines()
    out, in_ul, in_ol = [], False, False

    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        # --- table: header row, separator, then data rows ---
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1].strip()):
            rows = [line]
            i += 2  # skip header + separator
            while i < n and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            trs = []
            for r, row in enumerate(rows):
                cells = [c.strip() for c in row.strip().strip("|").split("|")]
                tag = "th" if r == 0 else "td"
                trs.append("<tr>" + "".join(f"<{tag}>{md_inline(html.escape(c))}</{tag}>" for c in cells) + "</tr>")
            out.append("<table>" + "".join(trs) + "</table>")
            continue

        if not stripped:
            close_lists()
            i += 1
            continue
        if re.match(r"^###\s+", stripped):
            close_lists()
            out.append(f"<h3>{md_inline(html.escape(stripped[3:].strip()))}</h3>")
        elif re.match(r"^##\s+", stripped):
            close_lists()
            out.append(f"<h2>{md_inline(html.escape(stripped[2:].strip()))}</h2>")
        elif re.match(r"^#\s+", stripped):
            close_lists()
            out.append(f"<h1>{md_inline(html.escape(stripped[1:].strip()))}</h1>")
        elif re.match(r"^-\s+", stripped):
            if not in_ul:
                close_lists()
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{md_inline(html.escape(stripped[2:].strip()))}</li>")
        elif re.match(r"^\d+\.\s+", stripped):
            if not in_ol:
                close_lists()
                out.append("<ol>")
                in_ol = True
            content = re.sub(r"^\d+\.\s+", "", stripped)
            out.append(f"<li>{md_inline(html.escape(content))}</li>")
        else:
            close_lists()
            out.append(f"<p>{md_inline(html.escape(stripped))}</p>")
        i += 1

    close_lists()
    return "\n".join(out)


# ---------------------------------------------------------------------------
# CTA injection
# ---------------------------------------------------------------------------
def build_cta_block(url: str = CTA_URL, name: str = CTA_NAME, recurring: str = CTA_RECURRING) -> str:
    return f"""
<aside class="cta">
  <p>👉 Ready to stop paying for a stack of tools that do the same job?</p>
  <p><strong>{name}</strong>: landing pages, email, courses, and a {recurring} recurring commission — all in one free platform. Turn your readers into a recurring income stream.</p>
  <a class="cta-btn" href="{url}" target="_blank" rel="sponsored nofollow">Try {name} free &nbsp;→</a>
</aside>
"""


def inject_cta(html_body: str, trigger: str) -> str:
    """Insert the CTA block right after the paragraph/heading matching `trigger`.

    We look for the trigger phrase case-insensitively, find the end of that
    block, and insert the CTA immediately after it. If not found, we append
    the CTA before </body>.
    """
    pattern = re.compile(re.escape(trigger), re.IGNORECASE)
    m = pattern.search(html_body)
    if m:
        end = m.end()
        # Advance to the end of the enclosing block: find the next </p>, </h2>, </h3> or a double break
        tail = html_body[end:]
        block_end = None
        for tag in ("</p>", "</h2>", "</h3>", "\n\n"):
            idx = tail.find(tag)
            if idx != -1:
                block_end = end + idx + len(tag)
        if block_end:
            insert_at = block_end
        else:
            insert_at = end
        return html_body[:insert_at] + "\n" + build_cta_block() + html_body[insert_at:]
    # Fallback: append before </body> (caller ensures a body wrapper)
    return html_body.replace("</body>", build_cta_block() + "\n</body>")


# ---------------------------------------------------------------------------
# HTML page template (dark theme via /css/style.css)
# ---------------------------------------------------------------------------
PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{description}">
{meta_keywords}
<link rel="stylesheet" href="{base}/css/style.css">
</head>
<body>
<header>
  <a class="brand" href="{base}/">💸 Solo Dev Income</a>
  <nav><a href="{base}/">All posts</a></nav>
</header>
<main class="post">
{body}
</main>
<footer>
  <p>Independent developer. Affiliate links (systeme.io, {recurring} recurring) earn us a commission at no cost to you.</p>
</footer>
</body>
</html>
"""


def render_post(md_text: str, slug: str, title: str, base_url: str) -> str:
    fm, body_md = parse_frontmatter(md_text)
    title = fm.get("title", title)
    description = fm.get("description", "")
    trigger = fm.get("cta_trigger", DEFAULT_CTA_TRIGGER)
    keywords = fm.get("keywords", [])

    meta_kw = (
        f'<meta name="keywords" content="{html.escape(",".join(keywords))}">'
        if keywords
        else ""
    )

    body_html = md_to_html(body_md)
    body_html = inject_cta(body_html, trigger)

    og_title = title.replace('"', "&quot;")
    og_desc = description.replace('"', "&quot;")
    base = base_url.rstrip("/")

    return (
        PAGE_TEMPLATE.format(
            title=html.escape(title),
            description=html.escape(description),
            meta_keywords=meta_kw,
            recurring=CTA_RECURRING,
            base=base,
            body=body_html
            + f'\n<a class="back" href="{base}/">← Back to all posts</a>',
        )
    )


# ---------------------------------------------------------------------------
# Index
# ---------------------------------------------------------------------------
def build_index(posts_meta: list, base_url: str) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    base = base_url.rstrip("/")
    cards = "\n".join(
        f"""
  <a class="card" href="{base}/posts/{p['slug']}.html">
    <span class="cat">{html.escape(p.get("category", "Solo Dev Tools"))}</span>
    <h3>{html.escape(p["title"])}</h3>
    <p>{html.escape(p.get("description", ""))}</p>
    <span class="meta">{p["date"][:10]}</span>
  </a>"""
        for p in posts_meta
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Solo Dev Income — Free Tools That Actually Pay</title>
<meta name="description" content="Long-tail guides on free tools for solo developers, each ending in one recurring-revenue CTA.">
<link rel="stylesheet" href="{base}/css/style.css">
</head>
<body>
<header>
  <a class="brand" href="{base}/">💸 Solo Dev Income</a>
  <nav><a href="#posts">All posts</a></nav>
</header>
<main>
  <section class="hero">
    <h1>Free tools for solo developers that <em>actually</em> pay</h1>
    <p>Every guide here maps a real free tier to a real recurring-revenue moment. No paywalls, no fluff — just the moment a free tool stops being free and the one platform that makes you whole.</p>
  </section>
  <section id="posts">
<h2>Latest posts</h2>
{cards}
  </section>
</main>
<footer>
  <p>Independent developer. Affiliate links (systeme.io, {CTA_RECURRING} recurring) earn us a commission at no cost to you. Published {now}.</p>
</footer>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Sitemap
# ---------------------------------------------------------------------------
STYLE_CSS = """:root {
  --bg: #0a0e17;
  --bg-2: #111726;
  --card: #141b2d;
  --border: #1e2637;
  --text: #e6ebf5;
  --muted: #8a94ac;
  --accent: #4f8cff;
  --accent-2: #7c5cff;
  --radius: 14px;
  --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--bg); color: var(--text); font-family: var(--font); line-height: 1.7; font-size: 17px; }
main { max-width: 780px; margin: 0 auto; padding: 48px 20px 80px; }
header { position: sticky; top: 0; z-index: 10; background: rgba(10,14,23,0.85); backdrop-filter: blur(12px); border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; }
header .brand, header nav a { padding: 14px 20px; color: var(--text); text-decoration: none; font-weight: 700; }
header nav a { background: none; color: var(--muted); }
header nav a:hover { color: var(--accent); }
.hero { margin-bottom: 40px; }
.hero h1 { font-size: 2.4rem; line-height: 1.15; margin: 0 0 12px; background: linear-gradient(90deg, var(--text), var(--accent)); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent; }
.hero p { color: var(--muted); font-size: 1.1rem; }
h1, h2, h3 { line-height: 1.25; margin: 1.6em 0 0.5em; }
h1 { font-size: 2rem; margin-top: 0; }
h2 { font-size: 1.5rem; color: var(--text); border-bottom: 1px solid var(--border); padding-bottom: 6px; }
h3 { font-size: 1.2rem; color: var(--accent); }
p { margin: 1em 0; color: var(--text); }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
code { background: var(--bg-2); padding: 2px 6px; border-radius: 5px; font-size: 0.88em; color: var(--accent); }
strong { color: #fff; }
table { width: 100%; border-collapse: collapse; margin: 1.5em 0; font-size: 0.92em; }
th, td { text-align: left; padding: 10px 12px; border: 1px solid var(--border); }
th { background: var(--bg-2); color: var(--text); }
td { color: var(--muted); }
tbody tr:hover { background: var(--bg-2); }
ul, ol { padding-left: 22px; }
li { margin: 5px 0; color: var(--text); }
.cta { background: linear-gradient(135deg, rgba(79,140,255,0.12), rgba(124,92,255,0.12)); border: 1px solid var(--accent); border-radius: var(--radius); padding: 26px 28px; margin: 36px 0; }
.cta p { color: var(--text); }
.cta .cta-btn { display: inline-block; margin-top: 12px; padding: 14px 28px; background: linear-gradient(90deg, var(--accent), var(--accent-2)); color: #fff; font-weight: 700; font-size: 1.05rem; border-radius: 10px; text-decoration: none; transition: transform .12s ease, box-shadow .12s ease; box-shadow: 0 8px 24px rgba(79,140,255,0.35); }
.cta .cta-btn:hover { transform: translateY(-2px); box-shadow: 0 12px 30px rgba(79,140,255,0.5); text-decoration: none; }
.back { display: inline-block; margin-top: 28px; color: var(--muted); }
#posts .card { display: block; background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 22px 24px; margin: 16px 0; text-decoration: none; color: var(--text); transition: border-color .15s ease, transform .15s ease; }
#posts .card:hover { border-color: var(--accent); transform: translateY(-2px); text-decoration: none; }
#posts .card .cat { display: inline-block; font-size: 0.72rem; text-transform: uppercase; letter-spacing: .08em; color: var(--accent); margin-bottom: 8px; }
#posts .card h3 { margin: 4px 0 6px; color: var(--text); }
#posts .card p { color: var(--muted); margin: 0 0 10px; }
#posts .card .meta { color: var(--muted); font-size: 0.8rem; }
footer { border-top: 1px solid var(--border); max-width: 780px; margin: 0 auto; padding: 32px 20px; color: var(--muted); font-size: 0.85rem; text-align: center; }
@media (max-width: 600px) { .hero h1 { font-size: 1.8rem; } body { font-size: 16px; } }
"""


def write_style():
    """(Re)generate the dark theme so it lives in the source of truth."""
    (SITE_DIR / "css").mkdir(parents=True, exist_ok=True)
    (SITE_DIR / "css" / "style.css").write_text(STYLE_CSS)
    print("  built: css/style.css")


def build_sitemap(slug_dates: list, base_url: str) -> str:
    urls = [f"<url><loc>{join_base(base_url)}</loc></url>"]
    for slug, date in sorted(slug_dates, key=lambda x: x[0]):
        urls.append(
            f"<url><loc>{join_base(base_url, f'posts/{slug}.html')}</loc><lastmod>{date[:10]}</lastmod></url>"
        )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--base-url",
        default=os.environ.get("GITHUB_PAGES_URL", "https://haythomp.github.io/affiliate"),
    )
    args = ap.parse_args()
    base_url = args.base_url

    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    write_style()
    (SITE_DIR / "posts").mkdir(parents=True, exist_ok=True)

    posts_meta = []
    slug_dates = []

    for md_path in sorted(POSTS_DIR.glob("*.md")):
        text = md_path.read_text()
        fm, _ = parse_frontmatter(text)
        slug = fm.get("slug", md_path.stem)
        title = fm.get("title", md_path.stem.replace("-", " ").title())
        # date: default to a stable pseudo-date derived from filename
        date = fm.get("date") or "2026-01-01 00:00:00"

        page = render_post(text, slug, title, base_url)
        out = SITE_DIR / "posts" / f"{slug}.html"
        out.write_text(page)

        posts_meta.append(
            {"slug": slug, "title": title, "description": fm.get("description", ""), "date": date}
        )
        slug_dates.append((slug, date))
        print(f"  built: {out.relative_to(SITE_DIR)}")

    # index
    (SITE_DIR / "index.html").write_text(build_index(posts_meta, base_url))
    print("  built: index.html")

    # sitemap
    (SITE_DIR / "sitemap.xml").write_text(build_sitemap(slug_dates, base_url))
    print("  built: sitemap.xml")

    print(f"\n✅ {len(posts_meta)} posts published to site/")


if __name__ == "__main__":
    main()
