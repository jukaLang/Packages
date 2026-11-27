#!/usr/bin/env python3
"""Report packages whose upstream repository has a newer release tag than the one pinned in packages.json.

Pinned downloads (…/releases/download/<tag>/…) keep working and keep their checksum forever; this
tells you when it is worth moving to a newer tag. Prints one line per package and always exits 0.
"""
import json, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def vkey(tag):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", tag) if x]


def stem(tag):
    return re.sub(r"[\d.]+$", "", tag)


def newest(repo, tag):
    """Newest tag of the same family as `tag` (a repo may hold several apps with different tag names)."""
    out = subprocess.run(["git", "ls-remote", "--tags", "--refs", f"https://github.com/{repo}"], capture_output=True, text=True, timeout=60).stdout
    tags = [x for x in (l.split("refs/tags/")[1] for l in out.splitlines() if "refs/tags/" in l) if stem(x) == stem(tag)]
    return sorted(tags, key=vkey)[-1] if tags else None


def check(e):
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/releases/download/([^/]+)/", e["download"])
    if not m:
        return None
    repo, tag = m.groups()
    try:
        top = newest(repo, tag)
    except Exception:
        return None
    return (repo, e["name"], tag, top) if top and top != tag else None


if __name__ == "__main__":
    data = json.load(open(os.path.join(ROOT, "packages.json"), encoding="utf-8"))
    with ThreadPoolExecutor(8) as ex:
        found = [r for r in ex.map(check, data) if r]
    for repo, name, tag, top in sorted(found):
        print(f"{name}: pinned {tag}, {repo} now has {top}")
    print(f"{len(found)} package(s) may have a newer release")
