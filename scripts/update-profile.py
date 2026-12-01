#!/usr/bin/env python3
"""Refresh the generated blocks of the profile README.

Rewrites everything between the RECENT markers in README.md and rebuilds
assets/activity.svg from the GitHub commit search API.

The old anime-of-the-day workflow did `sed s|<!-- ANIME_QUOTE -->|...|` once and
then broke forever, because the pattern it searched for was the thing it
replaced. This script replaces the *inside* of a marker pair and leaves the
markers alone, so it can run every day without eating itself.

Usage:
    GITHUB_TOKEN=... python3 scripts/update-profile.py

Env:
    GITHUB_TOKEN  a token with public repo read access (Actions provides one)
    PROFILE_LOGIN defaults to the value baked in at the bottom
    WINDOW_DAYS   how far back the activity chart looks (default 180)
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
SVG = ROOT / "assets" / "activity.svg"

START = "<!-- RECENT:START -->"
END = "<!-- RECENT:END -->"

API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
LOGIN = os.environ.get("PROFILE_LOGIN", "CloudCompile")
WINDOW_DAYS = int(os.environ.get("WINDOW_DAYS", "180"))

# Repos kept off the profile on purpose. These are not deleted and not private —
# they are simply not advertised yet, so the generated blocks must not name them
# either, or the README would contradict itself one section later.
# Extend without touching this file by setting PROFILE_EXCLUDE=a,b,c.
EXCLUDE_DEFAULT = {"nyAnime-v2", "animeapiapi", "browserformobile"}

# Palette lifted from the README so the chart does not look bolted on.
INK = "#0d0d1a"
DIM = "#94a3b8"
TEXT = "#cbd5e1"
BARS = ["#818cf8", "#a78bfa", "#c084fc", "#8b5cf6"]


def api(path: str) -> dict:
    req = urllib.request.Request(
        API + path,
        headers={
            "Authorization": "Bearer " + TOKEN,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "cloudcompile-profile-readme",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_commits(since: datetime) -> tuple[list[dict], int]:
    """Authored commits in the window, newest first.

    Returns (commits, total_count) where total_count is what the API says exists
    in the window. Search caps pagination, so the two can differ; the chart says
    so rather than printing a made-up total.
    """
    q = f"author:{LOGIN}+author-date:%3E{since.strftime('%Y-%m-%d')}"
    out: list[dict] = []
    seen: set[str] = set()
    total = 0
    for page in range(1, 11):
        data = None
        for attempt in range(3):
            try:
                data = api(f"/search/commits?q={q}&sort=author-date&order=desc&per_page=100&page={page}")
                break
            except urllib.error.HTTPError as exc:
                if exc.code in (403, 429):
                    # Secondary rate limit. Sleep and try the same page again;
                    # if it still refuses we return a short read and main()
                    # refuses to write, rather than publishing a smaller number
                    # as though it were the month's work.
                    wait = int(exc.headers.get("Retry-After") or 20 * (attempt + 1))
                    print(f"  ! page {page} rate-limited ({exc.code}), sleeping {wait}s", file=sys.stderr)
                    time.sleep(wait)
                    continue
                if exc.code == 422:
                    print(f"  ! page {page} refused ({exc.code})", file=sys.stderr)
                    return out, max(total, len(out))
                raise
        if data is None:
            print("  ! giving up on this page after retries", file=sys.stderr)
            break
        total = max(total, int(data.get("total_count") or 0))
        items = data.get("items") or []
        if not items:
            break
        for it in items:
            if it["sha"] not in seen:
                seen.add(it["sha"])
                out.append(it)
        if len(items) < 100:
            break
    return out, max(total, len(out))


def excluded() -> set[str]:
    extra = {s.strip() for s in os.environ.get("PROFILE_EXCLUDE", "").split(",") if s.strip()}
    return EXCLUDE_DEFAULT | extra


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


# Release plumbing is not "recent work", and it is always the newest commit in
# a repo, so without this filter the block is nothing but version bumps.
NOISE = re.compile(
    r"^(release\s|chore(\(|:)|v?\d+\.\d+\.\d+$|merge |bump\s|dependabot)"
    r"|^[\w.-]+\s+\d+\.\d+\.\d+$",
    re.IGNORECASE,
)


def is_noise(message: str) -> bool:
    return bool(NOISE.search(message.splitlines()[0].strip()))


def recent_block(commits: list[dict], limit: int = 8) -> str:
    """One line per repo, busiest repos first — a believable `git log`.

    Ranked by how many commits landed in the window, then by recency, so the
    block says where the work actually is rather than which tag was cut last.
    """
    by_repo: dict[str, list[dict]] = {}
    for it in commits:
        by_repo.setdefault(it["repository"]["full_name"], []).append(it)

    rows: list[tuple[str, int, dict]] = []
    for repo, items in by_repo.items():
        substantive = [i for i in items if not is_noise(i["commit"]["message"])]
        if not substantive:
            continue
        latest = max(substantive, key=lambda i: i["commit"]["author"]["date"])
        rows.append((repo, len(items), latest))

    rows.sort(key=lambda r: (r[1], r[2]["commit"]["author"]["date"]), reverse=True)
    rows = rows[:limit]

    if not rows:
        return "```text\nnothing public in the window — probably a quiet month\n```"

    lines: list[str] = []
    width = max(len(latest["repository"]["name"]) for _, _, latest in rows)
    for repo, count, latest in rows:
        sha = latest["sha"][:7]
        name = latest["repository"]["name"].ljust(width)
        subject = latest["commit"]["message"].splitlines()[0].strip()
        if len(subject) > 58:
            subject = subject[:55].rstrip() + "..."
        lines.append(f"{sha}  {name}  {subject}  ({count})")

    return "```text\n" + "\n".join(lines) + "\n```"


def activity_svg(commits: list[dict], total: int, top: int = 8) -> str:
    counts = Counter(i["repository"]["full_name"].split("/")[-1] for i in commits)
    rows = counts.most_common(top)
    if not rows:
        rows = [("nothing yet", 0)]

    label_w, bar_max, row_h, pad = 200, 520, 30, 24
    width = pad + label_w + 12 + bar_max + 80
    height = pad * 2 + row_h * len(rows) + 30
    peak = max(c for _, c in rows) or 1

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="commits by repository over the last {WINDOW_DAYS} days">',
        f'<rect width="{width}" height="{height}" rx="10" fill="{INK}"/>',
        f'<text x="{pad}" y="{pad + 4}" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" '
        f'font-size="13" fill="{DIM}">commits · last {WINDOW_DAYS} days · {total} total</text>',
    ]

    y = pad + 34
    for idx, (name, count) in enumerate(rows):
        w = max(3, round(count / peak * bar_max))
        colour = BARS[idx % len(BARS)]
        label = name if len(name) <= 26 else name[:25] + "…"
        parts += [
            f'<text x="{pad + label_w}" y="{y + 10}" text-anchor="end" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" '
            f'fill="{TEXT}">{esc(label)}</text>',
            f'<rect x="{pad + label_w + 12}" y="{y - 2}" width="{w}" height="15" rx="3" fill="{colour}" opacity="0.9"/>',
            f'<text x="{pad + label_w + 20 + w}" y="{y + 10}" '
            f'font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" '
            f'fill="{DIM}">{count}</text>',
        ]
        y += row_h

    note = f"generated {datetime.now(timezone.utc).strftime('%Y-%m-%d')} · github.com/{esc(LOGIN)}"
    if len(commits) < total:
        note = f"top repos of the {len(commits)} most recent · {note}"
    parts.append(
        f'<text x="{pad}" y="{height - 12}" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" '
        f'font-size="10" fill="{DIM}">{esc(note)}</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> int:
    if not TOKEN:
        print("no GITHUB_TOKEN / GH_TOKEN in the environment", file=sys.stderr)
        return 1

    since = datetime.now(timezone.utc) - timedelta(days=WINDOW_DAYS)
    commits, total = fetch_commits(since)
    print(f"fetched {len(commits)} of {total} authored commits since {since:%Y-%m-%d}")

    # Search paginates to 1000. Anything short of that cap means the fetch was
    # cut off, and a cut-off fetch must not overwrite good content.
    if len(commits) < min(total, 1000):
        print(
            f"incomplete read: {len(commits)} of {total} commits. Leaving README.md and "
            "assets/activity.svg untouched; re-run when the rate limit resets.",
            file=sys.stderr,
        )
        return 1

    skip = excluded()
    hidden = [c for c in commits if c["repository"]["name"] in skip]
    if hidden:
        commits = [c for c in commits if c["repository"]["name"] not in skip]
        total -= len(hidden)
        print(f"  - {len(hidden)} commits from {', '.join(sorted(skip))} kept off the profile")

    text = README.read_text(encoding="utf-8")
    if START not in text or END not in text:
        print(f"README is missing the {START} / {END} markers", file=sys.stderr)
        return 1

    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    new_text = f"{head}{START}\n{recent_block(commits)}\n{END}{tail}"

    SVG.parent.mkdir(parents=True, exist_ok=True)
    svg = activity_svg(commits, total)

    changed = []
    if new_text != text:
        README.write_text(new_text, encoding="utf-8")
        changed.append("README.md")
    if not SVG.exists() or SVG.read_text(encoding="utf-8") != svg:
        SVG.write_text(svg, encoding="utf-8")
        changed.append("assets/activity.svg")

    print("updated: " + (", ".join(changed) if changed else "nothing (already current)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
