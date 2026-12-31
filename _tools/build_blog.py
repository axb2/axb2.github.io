#!/usr/bin/env python3
"""Builds /blog pages and sitemap.xml from the post sources in _blog/.

Each source file is an HTML body fragment that starts with a JSON header
wrapped in an HTML comment:

<!--
{
  "slug": "how-to-quit-porn",
  "title": "...",
  "description": "...",
  "date": "2026-12-12",
  "tag": "Guide",
  "related": ["other-slug", "another-slug"]
}
-->
<p>Body...</p>

Run from the repo root:  python3 _tools/build_blog.py
"""

import html
import json
import re
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

SITE = "https://mrjohnson.app"
APP_URL = "https://apps.apple.com/app/mr-johnson-quit-porn/id6753561976"
GOATCOUNTER = "https://axb2.goatcounter.com/count"
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_blog"
OUT = ROOT / "blog"

APPLE_SVG = (
    '<svg viewBox="0 0 384 512" aria-hidden="true"><path fill="currentColor" d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg>'
)

HEADER_RE = re.compile(r"^\s*<!--\s*(\{.*?\})\s*-->\s*", re.S)
H2_RE = re.compile(r'<h2 id="([^"]+)">(.*?)</h2>', re.S)


def esc(s):
    return html.escape(s, quote=True)


def load_posts():
    posts = []
    for path in sorted(SRC.glob("*.html")):
        text = path.read_text(encoding="utf-8")
        m = HEADER_RE.match(text)
        if not m:
            raise SystemExit(f"{path.name}: missing JSON header")
        meta = json.loads(m.group(1))
        meta["body"] = text[m.end():].strip()
        meta["words"] = len(re.sub(r"<[^>]+>", " ", meta["body"]).split())
        posts.append(meta)
    posts.sort(key=lambda p: (p["date"], p.get("order", 0)), reverse=True)
    return posts


def head(title, description, url, og_type="website", extra=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
  <link rel="canonical" href="{url}" />
  <meta name="theme-color" content="#15124f" />
  <meta name="apple-itunes-app" content="app-id=6753561976" />
  <meta property="og:type" content="{og_type}" />
  <meta property="og:site_name" content="Mr. Johnson" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{SITE}/assets/og.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(description)}" />
  <meta name="twitter:image" content="{SITE}/assets/og.jpg" />
  <link rel="icon" type="image/png" href="/assets/favicon.png" />
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" />
  <link rel="stylesheet" href="/assets/blog.css" />
{extra}</head>
<body>
  <header class="nav">
    <div class="wrap nav-inner">
      <a href="/" class="brand"><img src="/assets/icon.png" alt="" width="32" height="32" />Mr. Johnson</a>
      <nav class="nav-links">
        <a href="/#how">How it works</a>
        <a href="/blog/">Blog</a>
        <a href="/#privacy">Privacy</a>
        <a class="btn" href="{APP_URL}" data-goatcounter-click="download-blog-header" data-goatcounter-title="App Store click: blog header">Download</a>
      </nav>
    </div>
  </header>
"""


FOOTER = f"""
  <footer>
    <div class="wrap foot">
      <a href="/" class="brand"><img src="/assets/icon.png" alt="" width="32" height="32" />Mr. Johnson</a>
      <nav>
        <a href="{APP_URL}" data-goatcounter-click="download-blog-footer" data-goatcounter-title="App Store click: blog footer">App Store</a>
        <a href="/blog/">Blog</a>
        <a href="/#privacy">Privacy</a>
        <a href="/#terms">Terms</a>
        <a href="mailto:teamrainydays@gmail.com">Contact</a>
      </nav>
      <div>&copy; {date.today().year} Rainyday Apps</div>
    </div>
  </footer>
  <script data-goatcounter="{GOATCOUNTER}" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""


def app_cta(heading="Make quitting a game you want to win",
            text="Mr. Johnson turns your streak into a character who needs you. Stay clean, heal him every day, and watch him come back to life."):
    return f"""
<aside class="app-cta">
  <div class="copy">
    <h3>{heading}</h3>
    <p>{text}</p>
    <a class="appstore" href="{APP_URL}" aria-label="Download Mr. Johnson on the App Store" data-goatcounter-click="download-blog-article" data-goatcounter-title="App Store click: blog article">{APPLE_SVG}<span><small>Download on the</small><strong>App Store</strong></span></a>
  </div>
  <img class="char" src="/assets/characters/healthy.png" alt="Mr. Johnson, the quit porn app character" loading="lazy" />
</aside>
"""


def card(p, level="h3"):
    return f"""<a class="post-card" href="/blog/{p['slug']}/">
  <span class="tag">{esc(p['tag'])}</span>
  <{level}>{esc(p['title'])}</{level}>
  <p>{esc(p['description'])}</p>
  <span class="read">Read article &rarr;</span>
</a>"""


def fmt_date(d):
    return date.fromisoformat(d).strftime("%-d %B %Y")


def build_post(p, by_slug):
    url = f"{SITE}/blog/{p['slug']}/"
    minutes = max(1, round(p["words"] / 220))

    body = p["body"].replace("<!-- app-cta -->", app_cta(**p.get("cta", {})))
    # Keep the short answer ahead of the contents list.
    lead, separator, rest = body.partition("<h2 ")
    if separator:
        body = separator + rest
    else:
        lead = ""
    toc_items = H2_RE.findall(body)
    toc = ""
    if len(toc_items) >= 3:
        lis = "\n".join(f'      <li><a href="#{i}">{re.sub(r"<[^>]+>", "", t)}</a></li>' for i, t in toc_items)
        toc = f'  <nav class="toc" aria-label="Contents">\n    <strong>In this article</strong>\n    <ol>\n{lis}\n    </ol>\n  </nav>\n'

    schema = [
        {
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "headline": p["title"],
            "description": p["description"],
            "image": f"{SITE}/assets/og.jpg",
            "datePublished": p["date"],
            "dateModified": p.get("updated", p["date"]),
            "mainEntityOfPage": url,
            "author": {"@type": "Organization", "name": "Mr. Johnson", "url": SITE},
            "publisher": {
                "@type": "Organization",
                "name": "Mr. Johnson",
                "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/icon.png"},
            },
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"},
                {"@type": "ListItem", "position": 3, "name": p["title"], "item": url},
            ],
        },
    ]
    if p.get("faq"):
        schema.append({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in p["faq"]
            ],
        })
    ld = "".join(
        f'  <script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>\n' for s in schema
    )

    related = [by_slug[s] for s in p.get("related", []) if s in by_slug][:2]
    related_html = ""
    if related:
        related_html = (
            '  <section class="related">\n    <h2>Keep reading</h2>\n    <div class="post-grid">\n'
            + "\n".join(card(r) for r in related)
            + "\n    </div>\n  </section>\n"
        )

    page = head(p.get("seo_title", p["title"]) + " | Mr. Johnson", p["description"], url, "article", ld)
    page += f"""
  <main class="wrap">
    <div class="article">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> &nbsp;/&nbsp; <a href="/blog/">Blog</a></nav>
      <header class="article-head">
        <div class="kicker">{esc(p['tag'])}</div>
        <h1>{esc(p['title'])}</h1>
        <p class="lede">{esc(p['description'])}</p>
        <div class="meta">By <a href="/">Mr. Johnson</a> &middot; <time datetime="{p['date']}">{fmt_date(p['date'])}</time> &middot; {minutes} min read</div>
      </header>
      <article class="prose">
{lead}{toc}{body}
        <p class="note">This article is for general information and isn't medical advice. If porn use is tied to depression, anxiety, trauma or thoughts of self-harm, please talk to a doctor or a licensed therapist.</p>
      </article>
    </div>
{related_html}  </main>
"""
    page += FOOTER
    out = OUT / p["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")


def build_index(posts):
    url = f"{SITE}/blog/"
    title = "Quit Porn Blog: Guides, Tips & Science | Mr. Johnson"
    desc = "Practical guides on how to quit porn, handle urges, recover from relapse and build a streak that lasts, from the team behind the Mr. Johnson quit porn app."
    schema = {
        "@context": "https://schema.org",
        "@type": "Blog",
        "name": "Mr. Johnson Blog",
        "url": url,
        "description": desc,
        "blogPost": [
            {"@type": "BlogPosting", "headline": p["title"], "url": f"{SITE}/blog/{p['slug']}/", "datePublished": p["date"]}
            for p in posts
        ],
    }
    ld = f'  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>\n'
    page = head(title, desc, url, "website", ld)
    page += f"""
  <main class="wrap">
    <header class="blog-head">
      <div class="kicker">The Mr. Johnson blog</div>
      <h1>Quit porn for good.</h1>
      <p>Honest, practical guides on quitting porn, beating urges and building a streak that lasts.</p>
    </header>
    <p style="text-align:center;margin:0 auto 32px;color:#78ebd5">
      <a href="/tools/urge-surfing-timer/"><u>Urge surfing timer</u></a> &nbsp; · &nbsp;
      <a href="/tools/self-check/"><u>Private self-check</u></a> &nbsp; · &nbsp;
      <a href="/tools/time-lost-calculator/"><u>Time lost calculator</u></a>
    </p>
    <div class="post-grid">
{chr(10).join(card(p, "h2") for p in posts)}
    </div>
  </main>
"""
    page += FOOTER
    OUT.mkdir(exist_ok=True)
    out = OUT / "index.html"
    changed = not out.exists() or out.read_text(encoding="utf-8") != page
    out.write_text(page, encoding="utf-8")
    return changed


def build_sitemap(posts, index_changed):
    # Preserve the lastmod of an unchanged listing; an article-only edit is not an index edit.
    blog_modified = max(p.get("updated", p["date"]) for p in posts)
    previous_sitemap = ROOT / "sitemap.xml"
    if not index_changed and previous_sitemap.exists():
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        for entry in ET.parse(previous_sitemap).findall("s:url", ns):
            if entry.findtext("s:loc", namespaces=ns) == f"{SITE}/blog/":
                blog_modified = entry.findtext("s:lastmod", default=blog_modified, namespaces=ns)
                break
    # The homepage is maintained separately. Change its lastmod only when editing index.html.
    urls = [(f"{SITE}/", "2026-12-28", "1.0"), (f"{SITE}/blog/", blog_modified, "0.8")]
    tool_modified = {"self-check": "2026-12-30", "time-lost-calculator": "2026-12-30", "urge-surfing-timer": "2026-12-29"}
    for tool, modified in tool_modified.items():
        urls.append((f"{SITE}/tools/{tool}/", modified, "0.8"))
    urls += [(f"{SITE}/blog/{p['slug']}/", p.get("updated", p["date"]), "0.7") for p in posts]
    rows = "\n".join(
        f"  <url><loc>{u}</loc><lastmod>{m}</lastmod><priority>{pr}</priority></url>" for u, m, pr in urls
    )
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}\n</urlset>\n',
        encoding="utf-8",
    )


def main():
    posts = load_posts()
    by_slug = {p["slug"]: p for p in posts}
    for p in posts:
        build_post(p, by_slug)
    index_changed = build_index(posts)
    build_sitemap(posts, index_changed)
    print(f"Built {len(posts)} posts, blog index and sitemap.xml")


if __name__ == "__main__":
    main()
