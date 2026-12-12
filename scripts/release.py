"""Prepare a local release or compare public GitHub downloads with a full Git clone.

No command pushes, publishes, edits a remote release or runs downloaded code.
"""
import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "releases.json"
NAME = "evnsnclr/verifiable-biology"
REPO = "https://github.com/" + NAME
API = "https://api.github.com/repos/" + NAME
TAG = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")


def require(ok, reason):
    if not ok:
        raise SystemExit(f"ERROR: {reason}")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def filename(tag):
    return f"verifiable-biology-{tag}.zip"


def sums(tag, data):
    return f"{sha(data)}  {filename(tag)}\n".encode()


def tree(commit, prefix):
    expected = {}
    for line in git("ls-tree", "-rlz", commit).split(b"\0"):
        if not line:
            continue
        meta, path = line.decode().split("\t", 1)
        mode, kind, oid, size = meta.split()
        require(kind == "blob" and mode in {"100644", "100755"}, f"non-regular file {path}")
        expected[prefix + path] = (oid, int(size))
    return expected


def compare_archive(data, tag, commit):
    """Match unique regular files to the complete Git tree without extracting anything."""
    require(TAG.fullmatch(tag) and re.fullmatch("[a-f0-9]{40}", commit), "invalid tag or commit")
    prefix = filename(tag)[:-4] + "/"
    records = {}
    with ZipFile(io.BytesIO(data)) as archive:
        require(archive.comment == commit.encode(), f"{tag} ZIP commit")
        expected = tree(commit, prefix)
        names = archive.namelist()
        require(len(set(names)) == len(names), f"{tag} duplicate ZIP paths")
        for info in archive.infolist():
            path = info.filename
            require(path.startswith(prefix) and ".." not in path.split("/") and "\\" not in path, path)
            if info.is_dir():
                continue
            require(path in expected, f"extra ZIP member {path}")
            oid, size = expected.pop(path)
            require(info.file_size == size, f"wrong size for {path}")
            body = archive.read(info)
            blob = hashlib.sha1(f"blob {size}\0".encode() + body).hexdigest()
            require(blob == oid, f"wrong contents for {path}")
            match = re.fullmatch(r"results/([a-z0-9-]+)/result\.json", path[len(prefix):])
            if match:
                key = json.loads(body)["id"]
                require(key not in records, f"duplicate {key}")
                records[key] = match[1]
    require(not expected and records, f"{tag} incomplete ZIP")
    return records


def get(url):
    request = Request(url, headers={"User-Agent": "verifiable-biology-release-check"})
    with urlopen(request, timeout=60) as response:
        return response.read()


def receipt(tag, ids, previous, expected=None):
    require(TAG.fullmatch(tag), "invalid tag")
    release = json.loads(get(f"{API}/releases/tags/{tag}"))
    require(release["tag_name"] == tag and not release["draft"] and release["published_at"],
            f"{tag} is not published")
    commit = json.loads(get(f"{API}/commits/{tag}"))["sha"]
    if expected:
        require(commit == expected["commit"] and release["published_at"] == expected["at"],
                f"{tag} public commit or time differs from releases.json")
    assets = {a["name"]: a for a in release["assets"]}
    base = f"{REPO}/releases/download/{tag}/"
    files = {}
    for name in (filename(tag), "SHA256SUMS"):
        require(name in assets and assets[name]["state"] == "uploaded", f"{tag} missing {name}")
        data = get(base + name)
        require(assets[name]["digest"] == "sha256:" + sha(data), f"{tag} GitHub digest for {name}")
        files[name] = data
    data = files[filename(tag)]
    require(files["SHA256SUMS"] == sums(tag, data), f"{tag} checksum file")
    records = compare_archive(data, tag, commit)
    require(ids and len(set(ids)) == len(ids) and set(ids) <= records.keys(), f"{tag} result IDs")
    if previous:
        changes = git("diff", "--name-only", previous, commit, "--", "results/").decode().splitlines()
        changed = {p.split("/")[1] for p in changes if p.count("/") >= 2 and
                   not p.endswith("/result.json")}
        require(changed <= {records[key] for key in ids}, f"{tag} missing a changed result")
    else:
        require(set(ids) == records.keys(), "first release must cover every result")
    for key in ids:
        current = ROOT / "results" / records[key] / "result.json"
        require(current.is_file() and json.loads(current.read_bytes())["id"] == key, f"moved {key}")
    row = dict(tag=tag, at=release["published_at"], commit=commit, sha256=sha(data), results=ids)
    require(expected is None or expected == row, f"{tag} differs from releases.json")
    print(f"PASS {tag} {row['at']} {commit} ZIP, tree, checksum and IDs")
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    verify = commands.add_parser("verify", help="check recorded releases against GitHub")
    verify.add_argument("tag", nargs="?", help="verify one release instead of all")
    prepare = commands.add_parser("prepare", help="build a local ZIP and checksum from HEAD")
    prepare.add_argument("tag")
    record = commands.add_parser("record", help="append a verified public receipt to the local ledger")
    record.add_argument("tag")
    record.add_argument("ids", nargs="+", metavar="VB-ID")
    args = parser.parse_args()
    subprocess.run([sys.executable, "-I", "scripts/catalog.py", "--check"], cwd=ROOT, check=True)
    rows = json.loads(LEDGER.read_bytes())
    if args.command == "verify":
        require(rows and (not args.tag or any(r["tag"] == args.tag for r in rows)), "unknown release")
        previous = None
        for row in rows:
            if not args.tag or row["tag"] == args.tag:
                receipt(row["tag"], row["results"], previous, row)
            previous = row["commit"]
        return
    tag = args.tag
    require(TAG.fullmatch(tag) and not any(r["tag"] == tag for r in rows), "invalid or recorded tag")
    require(not git("status", "--porcelain"), "commit the reviewed changes in a clean checkout first")
    commit = git("rev-parse", "HEAD").decode().strip()
    directory = ROOT / "build" / "release" / tag
    if args.command == "prepare":
        require(not directory.exists(), f"already prepared {tag}")
        require(not git("tag", "--list", tag), f"existing local tag {tag}")
        data = git("archive", "--format=zip", "--prefix=" + filename(tag)[:-4] + "/", commit)
        compare_archive(data, tag, commit)
        directory.mkdir(parents=True)
        (directory / filename(tag)).write_bytes(data)
        (directory / "SHA256SUMS").write_bytes(sums(tag, data))
        print(f"Prepared {directory.relative_to(ROOT)} from {commit}\n{sha(data)}  {filename(tag)}")
        return
    row = receipt(tag, args.ids, rows[-1]["commit"] if rows else None)
    require(row["commit"] == commit, "check out the published commit before recording it")
    require(sha((directory / filename(tag)).read_bytes()) == row["sha256"], "different prepared ZIP")
    when = datetime.fromisoformat(row["at"])
    require(row["at"].endswith("Z") and when <= datetime.now(timezone.utc) and
            (not rows or datetime.fromisoformat(rows[-1]["at"]) < when), "unexpected publication time")
    rows.append(row)
    LEDGER.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print("Recorded locally. Run scripts/catalog.py --write and --check, then review the diff.")


if __name__ == "__main__":
    main()
