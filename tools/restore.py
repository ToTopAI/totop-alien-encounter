"""Restore films and production frames from public GitHub releases (Python 3.11+)."""
import argparse
from collections import defaultdict
from hashlib import file_digest
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import time
from urllib.request import Request, urlopen
from zipfile import ZipFile

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
BASE = "https://github.com/ToTopAI/totop-alien-encounter/releases/download/"
EPISODES = {"FETCH": "A_诱饵", "KEEP_IT_ON": "D_灯别灭"}
CACHE = ROOT / ".restore-cache"


def matches(path, entry):
    if not path.is_file() or path.stat().st_size != entry["bytes"]:
        return False
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest() == entry["sha256"]


def destination(entry, film):
    name = entry["path"]
    rel = PurePosixPath(name)
    if ("\\" in name or ":" in name or ".." in rel.parts or rel.is_absolute()
            or rel.parts[:2] != ("02_短片", EPISODES[film])
            or len(rel.parts) < 4 or rel.parts[2] not in ("work", "review", "master")):
        raise ValueError(f"Unexpected project path {name}")
    path = ROOT.joinpath(*rel.parts)
    if path.is_symlink() or not path.resolve().is_relative_to(ROOT / "02_短片" / EPISODES[film]):
        raise ValueError(f"Unsafe destination {name}")
    return path


def cached_file(tag, entry, offline):
    name = entry["name"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.(mp4|mov|zip)", name):
        raise ValueError(f"Unexpected asset name {name}")
    if offline:
        source = offline / name
        if not matches(source, entry):
            raise ValueError(f"Missing or incorrect local archive {source}")
        return source
    if not CACHE.resolve().is_relative_to(ROOT) or CACHE.is_symlink():
        raise ValueError("Use a normal .restore-cache directory inside the checkout")
    CACHE.mkdir(exist_ok=True)
    path = CACHE / (name + ".part")
    if path.is_symlink() or (path.exists() and path.stat().st_nlink != 1):
        raise ValueError(f"Unexpected link {path}")
    url = BASE + tag + "/" + name
    for attempt in range(5):
        if matches(path, entry):
            return path
        size = path.stat().st_size if path.exists() else 0
        if size >= entry["bytes"]:
            path.unlink()
            size = 0
        headers = {"User-Agent": "ToTopAI-film-restore", "Accept-Encoding": "identity"}
        if size:
            headers["Range"] = f"bytes={size}-"
        try:
            with urlopen(Request(url, headers=headers), timeout=120) as reply:
                if reply.status == 206:
                    if not reply.headers.get("Content-Range", "").startswith(f"bytes {size}-"):
                        raise OSError("Unexpected range response")
                    mode = "ab"
                elif reply.status == 200:
                    mode = "wb"
                else:
                    raise OSError(f"HTTP {reply.status}")
                with path.open(mode) as out:
                    shutil.copyfileobj(reply, out, length=1024 * 1024)
            if matches(path, entry):
                return path
        except (OSError, EOFError) as error:
            print(f"Retry {name} ({type(error).__name__})", file=sys.stderr, flush=True)
        time.sleep(2 ** attempt)
    raise RuntimeError(f"Download or checksum failure for {name}. Run again to resume.")


def install(stream, target, entry):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise FileExistsError(f"Existing file differs, keep it or move it aside first: {target}")
    tmp = target.with_suffix(target.suffix + ".restore-part")
    with tmp.open("xb") as out:
        shutil.copyfileobj(stream, out, length=1024 * 1024)
    try:
        if not matches(tmp, entry):
            raise ValueError(f"Incorrect content for {target}")
        if target.exists():
            raise FileExistsError(target)
        tmp.rename(target)
    finally:
        tmp.unlink(missing_ok=True)


def process(group, spec, options):
    by_archive = defaultdict(list)
    if group != "films":
        for item in json.loads((TOOLS / f"{group}-index.json").read_text(encoding="utf-8")):
            by_archive[item["archive"]].append(item)
    count = total = 0
    for entry in spec["files"]:
        film = entry["film"]
        if options.film and film != options.film:
            continue
        if options.frame is not None and not entry["first"] <= options.frame <= entry["last"]:
            continue
        name = entry["name"]
        rows = [entry] if group == "films" else by_archive[name]
        if not rows:
            raise ValueError(f"No file list for {name}")
        count += 1
        total += entry["bytes"]
        if options.list:
            print(f"{name}  {entry['bytes'] / 1e6:.1f} MB")
            continue
        targets = [(r, destination(r, film)) for r in rows]
        missing = [(r, p) for r, p in targets if not matches(p, r)]
        if not missing:
            print("Verified", name, flush=True)
            continue
        if options.check:
            raise ValueError(f"Missing or mismatched file: {missing[0][1]}")
        for _, p in missing:
            if p.exists():
                raise FileExistsError(f"Existing file differs: {p}")
        print("Restoring", name, flush=True)
        src = cached_file(spec["tag"], entry, options.from_dir)
        if group == "films":
            with src.open("rb") as f:
                install(f, missing[0][1], entry)
        else:
            with ZipFile(src) as z:
                if sorted(z.namelist()) != sorted(r["path"] for r in rows):
                    raise ValueError(f"Unexpected ZIP contents in {name}")
                for r, p in missing:
                    with z.open(r["path"]) as f:
                        install(f, p, r)
        if not options.from_dir:
            src.unlink()
        print("Verified", name, flush=True)
    if count == 0:
        raise ValueError("No matching EXR. Black frames are added during finishing.")
    print(f"{group}: {count} assets, {total / 1e9:.3f} GB in the release")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=["films", "frames", "studies", "all"])
    parser.add_argument("--film", choices=sorted(EPISODES))
    parser.add_argument("--frame", type=int, help="Restore only the ZIP containing this frame")
    parser.add_argument("--from-dir", type=Path, help="Use previously downloaded ZIPs or movies")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="Show the download list only")
    mode.add_argument("--check", action="store_true", help="Hash the restored files without downloading")
    args = parser.parse_args()
    if args.frame is not None and (args.group != "frames" or args.film is None):
        parser.error("--frame requires frames and --film")
    catalog = json.loads((TOOLS / "catalog.json").read_text(encoding="utf-8"))
    for group, data in catalog.items():
        if args.group in ("all", group):
            process(group, data, args)


if __name__ == "__main__":
    main()

