"""Build the public indexes and check evidence without running any of it."""
import argparse
import hashlib
import json
import re
import sys
from datetime import date, datetime, timezone
from fractions import Fraction
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.dont_write_bytecode = True
from render import make_page

RESULTS = ROOT / "results"
REPO = "https://github.com/evnsnclr/verifiable-biology"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FIELDS = {"id", "title", "kind", "claim", "scope", "check", "review",
          "reviewed_on", "entry", "interval", "events", "keywords"}


def require(ok, error):
    if not ok:
        raise SystemExit(f"ERROR: {error}")


def evidence_files(folder):
    directory = folder / "evidence"
    require(directory.is_dir() and not directory.is_symlink(), directory)
    files = []
    for path in sorted(directory.rglob("*")):
        require(not path.is_symlink(), f"symlink: {path}")
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", path.name), path)
        if path.is_file():
            files.append(path)
    require(files, f"no evidence: {folder}")
    return files


def manifest(folder):
    return "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(folder).as_posix()}\n"
                   for p in evidence_files(folder))


def read_record(folder):
    require(SLUG.fullmatch(folder.name) and not folder.is_symlink(), folder)
    path = folder / "result.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    require(set(data) == FIELDS, f"fields in {path}")
    for key in FIELDS - {"events", "interval", "keywords"}:
        value = data[key]
        require(isinstance(value, str) and value.strip() and not re.search(r"[|\r\n]", value),
                f"{path}: invalid {key}")
    require(re.fullmatch(r"VB-[0-9]{3,}", data["id"]) and int(data["id"][3:]) > 0, path)
    require(date.fromisoformat(data["reviewed_on"]) <= datetime.now(timezone.utc).date(), path)
    require(isinstance(data["keywords"], list) and
            all(isinstance(k, str) and k.strip() for k in data["keywords"]), f"{path}: keywords")
    require((folder / data["entry"]) in evidence_files(folder), f"{path}: entry")
    require((folder / "README.md").read_text(encoding="utf-8").startswith("# " + data["id"] + " "),
            f"{path}: result page must begin with its identifier")
    require((folder / "SHA256SUMS").read_text() == manifest(folder), f"{folder.name}: evidence changed")
    claim = folder / "evidence/claim.json"
    if data["interval"] is not None or claim.is_file():
        endpoints = data["interval"]
        require(isinstance(endpoints, list) and len(endpoints) == 2 and
                all(isinstance(v, str) for v in endpoints), f"{path}: interval needs two strings")
        require(Fraction(endpoints[0]) <= Fraction(endpoints[1]), f"{path}: reversed interval")
        require(json.loads(claim.read_text())["interval"] == endpoints, f"{path}: interval mismatch")
    require(isinstance(data["events"], list), path)
    for event in data["events"]:
        require(set(event) == {"at", "label", "url"} and event["label"].strip() and
                event["at"].endswith("Z") and event["url"].startswith("https://"), f"{path}: event")
        require(datetime.fromisoformat(event["at"]) <= datetime.now(timezone.utc), "future event")
    return dict(data, slug=folder.name)


def read_releases(records):
    releases = json.loads((ROOT / "releases.json").read_text())
    require(isinstance(releases, list), "releases.json must contain an array")
    ids = {row["id"] for row in records}
    tags = set()
    previous = None
    for item in releases:
        require(set(item) == {"tag", "at", "commit", "sha256", "results"}, "unexpected release fields")
        tag = item["tag"]
        require(re.fullmatch(r"v[0-9]+[.][0-9]+[.][0-9]+", tag) and tag not in tags, tag)
        tags.add(tag)
        require(re.fullmatch(r"[0-9a-f]{40}", item["commit"]), tag)
        require(re.fullmatch(r"[0-9a-f]{64}", item["sha256"]), tag)
        stamp = datetime.fromisoformat(item["at"])
        require(item["at"].endswith("Z") and stamp <= datetime.now(timezone.utc)
                and (not previous or previous < stamp), tag)
        previous = stamp
        keys = item["results"]
        require(isinstance(keys, list) and keys and len(set(keys)) == len(keys)
                and set(keys) <= ids, f"{tag} result IDs")
    return releases


def make_indexes(records, releases):
    links = ("[Search the collection](https://evnsnclr.github.io/verifiable-biology/) · [Full catalog](CONTENTS.md) · [Verification](docs/verification.md) · "
             "[History](HISTORY.md) · [Cite](CITATION.cff) · [Releases](" + REPO + "/releases)")
    home = [
        "# Verifiable Biology", "",
        "**Proofs, bounds, and reproducible discoveries in biology.**", "",
        "Curated by [Evan Smith](https://github.com/evnsnclr) with OpenAI tools. "
        "Each entry credits the people, prior work and tools behind that result.", "",
        links, "", "## Results", "",
        "| ID | Question | Result | Verification | Review |", "| --- | --- | --- | --- | --- |",
    ]
    contents = ["# Full catalog", "", "[Home](README.md) · [Checks](docs/verification.md) · "
                "[History](HISTORY.md)", ""]
    history = ["# Public record", "", "[Home](README.md) · [Release history](" + REPO + "/releases)", "",
               "Times are UTC. These are dated public events such as a posted candidate, a review "
               "or a GitHub release. A statement can precede its proof. These dates establish neither "
               "worldwide priority nor peer review.", "",
               "| UTC | Result | Event |", "| --- | --- | --- |"]
    events = []
    result_links = {r["id"]: f"[{r['id']}](results/{r['slug']}/)" for r in records}
    for version in releases:
        stamp = datetime.fromisoformat(version["at"])
        tag = version["tag"]
        ids = ", ".join(result_links[i] for i in version["results"])
        events.append((stamp, f"| {stamp:%Y-%m-%d %H:%M:%S} | {ids} | "
                       f"[{tag}]({REPO}/releases/tag/{tag}) · "
                       f"[{version['commit'][:10]}]({REPO}/commit/{version['commit']}) · "
                       f"[SHA-256]({REPO}/releases/download/{tag}/SHA256SUMS) |"))
    for row in records:
        label = row["id"]
        folder = "results/" + row["slug"]
        entry = folder + "/" + row["entry"]
        title = f"[{row['title']}]({folder}/)"
        home.append(f"| {label} | {title} | {row['claim']} | [{row['check']}]({entry}) | {row['review']} |")
        contents.extend([f"## {label} · {title}", "", f"**{row['claim']}**", "", row["scope"], "",
                         f"{row['kind']} · {row['check']} · {row['review']} "
                         f"(checked {row['reviewed_on']} UTC)", "",
                         f"[Read and reproduce]({folder}/) · [Evidence]({entry}) · "
                         f"[Record]({folder}/result.json) · [SHA-256]({folder}/SHA256SUMS)", ""])
        for event in row["events"]:
            stamp = datetime.fromisoformat(event["at"])
            events.append((stamp, f"| {stamp:%Y-%m-%d %H:%M:%S} | [{label}]({folder}/) "
                           f"| [{event['label']}]({event['url']}) |"))
    history += [line for _, line in sorted(events, reverse=True)]
    history += ["", "The [release ledger](releases.json) records the published GitHub timestamps, "
                "full commit IDs and SHA-256 digests of the named ZIP files. Each release row "
                "lists the records introduced or revised in that version."]
    home.extend(["", "The results above concern mathematical models. A proof can settle a stated "
                 "theorem while the connection to a broader biological question remains open. "
                 "The review column describes the linked version. See the [dated records](CONTENTS.md) "
                 "for details.", "", "## Reproduce a result", "",
                 "Open a question to find the exact assumptions, proof, commands and expected output. "
                 "Run `python3 -I scripts/catalog.py --check` with Python 3.11+ to check the catalog "
                 "and file hashes. The [verification guide](docs/verification.md) explains which "
                 "claims require a full replay or a mathematical argument.", "",
                 "## Cite, contribute or correct", "",
                 "Include the VB identifier, title, [release](" + REPO + "/releases) or commit, "
                 "and the contributors named in the result. The [citation file](CITATION.cff) "
                 "covers the collection. Please [report earlier work or a correction](" + REPO +
                 "/issues) with a source or a reproducible example. "
                 "[Contribution guide](CONTRIBUTING.md) · [Inspiration](https://github.com/1337isnot1337/solved-conjectures)"])
    return {name: "\n".join(lines).rstrip() + "\n"
            for name, lines in [("README.md", home), ("CONTENTS.md", contents), ("HISTORY.md", history)]}


def check_links(files):
    for file in files:
        content = re.sub(r"^```.*?^```[ \t]*$", "", file.read_text(encoding="utf-8"), flags=re.M | re.S)
        for target in re.findall(r"\]\(([^\n)]+)\)", content):
            url = urlsplit(target)
            if url.scheme in {"http", "https"}:
                continue
            dest = (file.parent / unquote(url.path)).resolve()
            require(not url.scheme and not url.netloc and dest.is_relative_to(ROOT) and dest.exists(),
                    f"broken local link in {file.name}: {target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--seal", metavar="SLUG", help="record the hashes for one reviewed evidence folder")
    modes.add_argument("--write", action="store_true", help="regenerate indexes without changing evidence")
    modes.add_argument("--check", action="store_true", help="check only (default)")
    args = parser.parse_args()
    if args.seal:
        require(SLUG.fullmatch(args.seal), "invalid slug")
        folder = RESULTS / args.seal
        require(folder.is_dir() and not folder.is_symlink(), folder)
        dest = folder / "SHA256SUMS"
        require(not dest.is_symlink(), dest)
        dest.write_text(manifest(folder), encoding="utf-8")
        print("Recorded", dest.relative_to(ROOT))
        return
    records = [read_record(p) for p in RESULTS.iterdir() if p.is_dir()]
    ids = [int(r["id"][3:]) for r in records]
    require(ids and len(ids) == len(set(ids)), "empty catalog or duplicate ID")
    records.sort(key=lambda row: int(row["id"][3:]))
    releases = read_releases(records)
    pages = make_indexes(records, releases)
    pages["docs/index.html"] = make_page(records, releases, REPO)
    for asset in ("style.css", "catalog.js", "mark.svg", ".nojekyll"):
        require((ROOT / "docs" / asset).is_file(), asset)
    for name, content in pages.items():
        path = ROOT / name
        if args.write:
            path.write_text(content, encoding="utf-8")
        require(path.read_text(encoding="utf-8") == content, f"stale {name}, regenerate with --write")
    check_links([*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md"), *RESULTS.rglob("*.md")])
    total = sum(len(evidence_files(RESULTS / row["slug"])) for row in records)
    print(f"PASS {len(records)} records, {total} evidence files, exact intervals, indexes and local links")


if __name__ == "__main__":
    main()
