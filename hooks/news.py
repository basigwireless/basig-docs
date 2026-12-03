"""Show the newest news posts (docs/news/posts/*.md) on the homepage.

Replaces <!-- news:latest --> in index.md with the three most recent posts.
"""
import os, re, logging, datetime

log = logging.getLogger("mkdocs.hooks.news")


def _posts(docs_dir):
    folder = os.path.join(docs_dir, "news", "posts")
    out = []
    for name in os.listdir(folder):
        if not name.endswith(".md"):
            continue
        text = open(os.path.join(folder, name), encoding="utf-8").read()
        fm = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        if not fm:
            continue
        meta, body = fm.groups()
        if re.search(r"^draft:\s*true", meta, re.M):
            continue
        d = re.search(r"^date:\s*(\d{4}-\d{2}-\d{2})", meta, re.M)
        cat = re.search(r"^categories:\s*\n\s*-\s*(.+)$", meta, re.M)
        title = re.search(r"^# (.+)$", body, re.M)
        slug = re.search(r"^slug:\s*(.+)$", meta, re.M)
        if not (d and title):
            continue
        date = datetime.date.fromisoformat(d.group(1))
        s = slug.group(1).strip() if slug else re.sub(r"[^a-z0-9]+", "-", title.group(1).lower()).strip("-")
        out.append({"date": date, "title": title.group(1).strip(), "cat": cat.group(1).strip() if cat else "News",
                    "url": f"news/{date:%Y/%m/%d}/{s}/"})
    return sorted(out, key=lambda p: p["date"], reverse=True)


def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri != "index.md" or "<!-- news:latest -->" not in markdown:
        return markdown
    try:
        rows = "".join(
            f'<li><span class="bw-latest__tag">{p["cat"]}</span><strong><a href="{p["url"]}">{p["title"]}</a></strong>'
            f'<em>{p["date"]:%d %b %Y}</em></li>' for p in _posts(config["docs_dir"])[:3])
        markdown = markdown.replace("<!-- news:latest -->", f'<ul class="bw-latest">{rows}</ul>')
    except Exception as exc:
        log.warning("news hook skipped: %s", exc)
    return markdown
