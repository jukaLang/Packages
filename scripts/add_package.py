#!/usr/bin/env python3
"""Draft a packages.json entry from a release zip. Standard library only.

  python3 scripts/add_package.py URL --author NAME [--name NAME] [--category games]
         [--device trimui_brick --device trimui_smart_pro] [--version V] [--date YYYY-MM-DD]
         [--description TEXT] [--icon-url URL | --host-icon NAME] [--dry-run]

URL must be a direct release asset (…/releases/download/<tag>/<file>.zip). The script downloads it,
runs the same checks as validate.py --deep, fills in the checksum and size, takes the label and
description from the app's config.json when you give none, and appends the entry to packages.json
in the file's exact layout.

Icons: pass --icon-url with a link to the app's own icon pinned to a commit
(https://raw.githubusercontent.com/<owner>/<repo>/<sha>/<path>). Use --host-icon only for projects whose
license allows redistribution; it copies the zip's icon.png into icons/<NAME>.png.
"""
import argparse, hashlib, io, json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate

ROOT = validate.ROOT
ORDER = ["name", "author", "description", "date", "version", "dependencies", "mainfilename", "download", "device", "icon",
         "category", "homepage", "featured", "screenshots", "sha256", "size"]


def dump(entries):
    def val(v):
        return "[" + ", ".join(json.dumps(x, ensure_ascii=False) for x in v) + "]" if isinstance(v, list) else json.dumps(v, ensure_ascii=False)
    out = ["["]
    for i, e in enumerate(entries):
        items = [(k, e[k]) for k in ORDER if k in e] + [(k, v) for k, v in e.items() if k not in ORDER]
        out.append("  {")
        out += [f"    {json.dumps(k)}: {val(v)}{',' if j < len(items) - 1 else ''}" for j, (k, v) in enumerate(items)]
        out.append("  }" + ("," if i < len(entries) - 1 else ""))
    out.append("]")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--author", required=True)
    ap.add_argument("--name")
    ap.add_argument("--category", default="other")
    ap.add_argument("--device", action="append")
    ap.add_argument("--version")
    ap.add_argument("--date")
    ap.add_argument("--description")
    ap.add_argument("--icon-url")
    ap.add_argument("--host-icon", metavar="NAME")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if not validate.DIRECT.match(a.url) or "/releases/latest/" in a.url:
        sys.exit("URL must be a tag-pinned release asset: https://github.com/<owner>/<repo>/releases/download/<tag>/<file>.zip")
    repo, tag = re.match(r"https://github\.com/([^/]+/[^/]+)/releases/download/([^/]+)/", a.url).groups()
    data = validate.fetch(a.url, timeout=300)
    entry = {"download": a.url, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
    problems = validate.inspect_zip(entry, data)
    if problems:
        sys.exit("zip failed the checks:\n  " + "\n  ".join(problems))

    z = zipfile.ZipFile(io.BytesIO(data))
    cfg_names = sorted((n for n in z.namelist() if n.endswith("config.json")), key=lambda n: n.count("/"))
    cfg = json.loads(z.read(cfg_names[0]).decode("utf-8")) if cfg_names else {}
    if not cfg:  # a NextUI pak keeps its name and description in pak.json
        pak_names = sorted((n for n in z.namelist() if n.endswith("pak.json")), key=lambda n: n.count("/"))
        if pak_names:
            pj = json.loads(z.read(pak_names[0]).decode("utf-8"))
            cfg = {"label": pj.get("name"), "description": pj.get("description")}
    name = a.name or cfg.get("label")
    if not name:
        sys.exit("no label in config.json or pak.json; pass --name")
    desc = a.description or cfg.get("description")
    if not desc:
        sys.exit("no description in config.json or pak.json; pass --description")

    e = {"name": name, "author": a.author, "description": desc,
         "date": a.date or __import__("datetime").date.today().isoformat(), "version": a.version or tag.lstrip("v"),
         "dependencies": [], "mainfilename": "launch.sh", "download": a.url, "device": a.device or ["all"]}
    if a.host_icon:
        icon_member = next((n for n in z.namelist() if n.lower().endswith("/icon.png") or n.lower() == "icon.png"), None)
        if not icon_member:
            sys.exit("no icon.png inside the zip to host")
        if not a.dry_run:
            open(os.path.join(ROOT, "icons", a.host_icon + ".png"), "wb").write(z.read(icon_member))
        e["icon"] = f"https://raw.githubusercontent.com/jukaLang/Packages/main/icons/{a.host_icon}.png"
    elif a.icon_url:
        e["icon"] = a.icon_url
    e.update({"category": a.category, "homepage": f"https://github.com/{repo}", "sha256": entry["sha256"], "size": entry["size"]})

    path = os.path.join(ROOT, "packages.json")
    entries = json.load(open(path, encoding="utf-8"))
    if any(x["name"] == name for x in entries):
        sys.exit(f"a package named {name!r} already exists")
    entries.append(e)
    text = dump(entries)
    if a.dry_run:
        print(json.dumps(e, indent=2, ensure_ascii=False))
        return
    open(path, "w", encoding="utf-8").write(text)
    print(f"added {name!r} ({len(entries)} packages). Run python3 scripts/validate.py --deep, then commit.")


if __name__ == "__main__":
    main()
