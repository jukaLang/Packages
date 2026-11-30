#!/usr/bin/env python3
"""Check packages.json. Standard library only.

  python3 scripts/validate.py            quick: schema, duplicates, icons, downloads (first bytes)
  python3 scripts/validate.py --deep     also download every zip and inspect it (zip integrity,
                                         safe paths, config.json + launch file, aarch64 binary,
                                         and the sha256/size when the entry lists them)

Exit status 1 when anything is wrong, so it can gate a pull request.
"""
import hashlib, io, json, os, re, struct, sys, time, urllib.error, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = ["name", "author", "description", "date", "version", "dependencies", "mainfilename", "download", "device"]
OPTIONAL = {"icon", "category", "homepage", "featured", "sha256", "size", "screenshots", "changelog", "checked_on"}
DEVICES = {"all", "trimui_smart_pro", "trimui_smart_pro_s", "trimui_brick", "trimui_brick_pro"}
CATEGORIES = {"games", "emulators", "look", "network", "media", "system", "other"}
DIRECT = re.compile(r"^https://github\.com/[^/]+/[^/]+/releases/(download/[^/]+|latest/download)/[^/]+\.zip$")
HOSTED = "https://raw.githubusercontent.com/jukaLang/Packages/main/icons/"
UA = {"User-Agent": "jukaLang-packages-validate"}


def fetch(url, limit=None, timeout=60):
    """GET with up to three tries: a dropped connection is not a broken package."""
    req = urllib.request.Request(url, headers=dict(UA, **({"Range": f"bytes=0-{limit-1}"} if limit else {})))
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError:
            raise
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


def check_entry(e, i, deep):
    errs = []
    n = e.get("name", f"#{i}")
    for k in REQUIRED:
        if k not in e:
            errs.append(f"missing {k}")
    for k in e:
        if k not in REQUIRED and k not in OPTIONAL:
            errs.append(f"unknown field {k}")
    if errs:
        return n, errs
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", e["date"]):
        errs.append("date is not YYYY-MM-DD")
    if not isinstance(e["device"], list) or not e["device"] or not set(e["device"]) <= DEVICES:
        errs.append(f"bad device list {e['device']}")
    if e["mainfilename"] != "launch.sh":
        errs.append("mainfilename should be launch.sh")
    if not DIRECT.match(e["download"]):
        errs.append("download is not a direct GitHub release .zip link")
    cat = e.get("category")
    if cat is not None and not isinstance(cat, str):
        errs.append("category is not text")
    if "sha256" in e:
        if not re.fullmatch(r"[0-9a-f]{64}", e["sha256"]):
            errs.append("sha256 is not 64 lowercase hex digits")
        if "/releases/latest/" in e["download"]:
            errs.append("sha256 on a releases/latest link will break at the next release")
    if e.get("featured") not in (None, True, False):
        errs.append("featured is not true/false")
    for u in [e.get("icon")] + list(e.get("screenshots", [])):
        if u is None:
            continue
        if not u.startswith("https://"):
            errs.append(f"not https: {u}")
            continue
        try:
            # An icon hosted in this repo is read from the checkout, so a pull request that adds one passes
            # before the file exists on main.
            if u.startswith(HOSTED):
                local = os.path.join(ROOT, "icons", u[len(HOSTED):])
                with open(local, "rb") as fh:
                    b = fh.read(1_000_001)
            else:
                b = fetch(u, 1_000_001)
            if len(b) > 1_000_000:
                errs.append(f"image over 1 MB: {u}")
            elif b[:8] != b"\x89PNG\r\n\x1a\n" and b[:3] != b"\xff\xd8\xff" and b[:4] != b"RIFF":
                errs.append(f"image is not PNG/JPEG/WebP: {u}")
        except Exception as ex:
            errs.append(f"image unreachable ({ex}): {u}")
    try:
        if deep:
            data = fetch(e["download"], timeout=180)
            errs += inspect_zip(e, data)
        elif fetch(e["download"], 4)[:2] != b"PK":
            errs.append("download is not a zip")
    except Exception as ex:
        errs.append(f"download failed ({ex})")
    return n, errs


def inspect_zip(e, data):
    errs = []
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        return ["download is not a valid zip"]
    if z.testzip() is not None:
        errs.append("zip is corrupt")
    names = z.namelist()
    if any(x.startswith("/") or ".." in x.split("/") or "\\" in x for x in names):
        errs.append("zip has unsafe paths")
    if "sha256" in e and hashlib.sha256(data).hexdigest() != e["sha256"]:
        errs.append("sha256 does not match the download")
    if "size" in e and len(data) != e["size"]:
        errs.append(f"size {len(data)} does not match listed {e['size']}")
    has_launch = any(x.endswith("launch.sh") for x in names)
    has_cfg = any(x.endswith("config.json") for x in names)
    # A NextUI / NX Redux pak has pak.json instead of config.json; JukaHub turns it into an app on install.
    has_pak = any(x == "pak.json" or x.endswith(".pak/pak.json") or (x.endswith(".pak/launch.sh")) for x in names)
    if not (has_launch and (has_cfg or has_pak)):
        errs.append("zip has no app folder (config.json + launch.sh) and no NextUI pak (pak.json + launch.sh)")
    elf = set()
    for x in names:
        if x.endswith("/") or z.getinfo(x).file_size < 20:
            continue
        with z.open(x) as f:
            h = f.read(20)
        if h[:4] == b"\x7fELF":
            elf.add(struct.unpack("<H", h[18:20])[0])
    # A pak zip carries bin/<platform> folders for several handhelds (32-bit ARM for the
    # MinUI family next to aarch64), so a pak only needs the aarch64 build to be there.
    if elf and (0xB7 not in elf if has_pak else elf != {0xB7}):
        errs.append(f"non-aarch64 binaries in zip (machine ids {sorted(elf)})")
    return errs


def main():
    deep = "--deep" in sys.argv
    data = json.load(open(os.path.join(ROOT, "packages.json"), encoding="utf-8"))
    problems = []
    names = [e.get("name") for e in data]
    for n in {x for x in names if names.count(x) > 1}:
        problems.append((n, ["duplicate name"]))
    with ThreadPoolExecutor(8) as ex:
        for n, errs in ex.map(lambda t: check_entry(t[1], t[0], deep), enumerate(data)):
            if errs:
                problems.append((n, errs))
    for n, errs in problems:
        for m in errs:
            print(f"::error title={n}::{m}" if os.environ.get("GITHUB_ACTIONS") else f"{n}: {m}")
    print(f"{len(data)} packages checked ({'deep' if deep else 'quick'}); {len(problems)} with problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
