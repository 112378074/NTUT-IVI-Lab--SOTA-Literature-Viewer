"""Merge daily discovery metadata without importing or changing benchmark scores.

Run from the repository root: python scripts/merge_recent.py --arxiv /tmp/arxiv.json
A missing arXiv file is expected when its optional network step fails.
"""
import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
from urllib.parse import quote

from journal_scan import NON_PAPER, TOPICS, normalize_doi
from synthesis import OUT, flat, routes

FIRST_REPORT = date(2026, 12, 9)
YEARS = tuple(map(str, range(2020, 2028)))
ARXIV = re.compile(r"https?://arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?/?$", re.I)
ROUTES = {"paste", "feature", "gan", "diffusion", "other"}


def provider(doi, venue):
    if doi.startswith("10.1109/") or "IEEE" in venue:
        return "IEEE"
    if venue.startswith("Nature "):
        return "Nature Portfolio"
    for prefixes, name in (
        ("10.1038/", "Nature Portfolio"), (("10.1007/", "10.1186/"), "Springer"),
        ("10.1016/", "Elsevier"), ("10.1145/", "ACM"), ("10.3390/", "MDPI"),
        ("10.3389/", "Frontiers"), (("10.1002/", "10.1111/"), "Wiley"),
        ("10.1080/", "Taylor & Francis"),
    ):
        if doi.startswith(prefixes):
            return name
    return "其他"


def arxiv_url(url):
    match = ARXIV.fullmatch(url)
    return "https://arxiv.org/abs/" + match[1] if match else ""


def signature(title):
    return flat(title).replace(" ", "")


def record(item, preprint, today):
    """Both collectors classify abstracts before stripping them from their output."""
    title, day = item["title"].strip(), item["date"]
    if not 12 <= len(title) <= 500 or day[:4] not in YEARS or date.fromisoformat(day) > today:
        return None
    topics = [g for g in TOPICS if g in item["domains"]]
    tags = []
    if "AS" in topics:
        if not OUT.search(flat(title)) and not NON_PAPER.search(flat(title)):
            tags = list(dict.fromkeys(r for r in item.get("routes", []) if r in ROUTES))
            tags = tags or routes(title)
        if not tags:
            topics.remove("AS")
    if not topics:
        return None
    if preprint:
        url = arxiv_url(item["url"])
        venue = publisher = source = "arXiv"
    else:
        doi = normalize_doi(item.get("doi") or item["url"])
        if not doi:
            return None
        url = "https://doi.org/" + quote(doi, safe="/:;()")
        venue, source = item["venue"], item["source"]
        publisher = provider(doi, venue)
    if not url:
        return None
    row = dict(t=title, d=day, u=url, v=venue, p=publisher, s=source,
               g=topics, k="預印本" if preprint else "其他" if "zenodo." in url else "期刊")
    if tags:
        row["r"] = tags
    if item.get("authors"):
        row["a"] = ", ".join(item["authors"][:4])
    return row


def combine(old, new):
    """Keep the publication as the primary link and protect manually curated routes."""
    promote = old["k"] == "預印本" and new["k"] in ("期刊", "會議與專書")
    upgrade = (old["s"] == "OpenAlex" and new["s"] == "Crossref"
               and old["k"] == new["k"] and not old.get("m"))
    main, other = (new, old) if promote or upgrade else (old, new)
    # Preserve the field order of existing records on repeated scans.
    result = {**old, **other, **main}
    if main is new and (new["t"], new["u"]) != (old["t"], old["u"]):
        result.pop("b", None)
    result["g"] = list(dict.fromkeys(main["g"] + other["g"]))
    if "AS" in result["g"]:
        if old.get("m"):
            result["r"] = old.get("r") or other.get("r") or ["other"]
        else:
            tags = dict.fromkeys(main.get("r", []) + other.get("r", []))
            result["r"] = [t for t in tags if t != "other"] or ["other"]
    if main["k"] != "預印本" and arxiv_url(other["u"]):
        result.setdefault("alt", arxiv_url(other["u"]))
    return result


class Catalog:
    def __init__(self, existing):
        self.rows = {}
        self.urls = {}
        self.titles = defaultdict(set)
        for i, row in enumerate(existing):
            self.rows[i] = row
            self.index(i, row)
        self.serial = len(self.rows)

    def index(self, i, row):
        for url in (row["u"], row.get("alt")):
            if url:
                self.urls[(arxiv_url(url) or url).lower()] = i
        self.titles[signature(row["t"])].add(i)

    def add(self, row):
        url, title = row["u"].lower(), signature(row["t"])
        i = self.urls.get(url)
        matches = self.titles.get(title, set())
        if len(matches) == 1:
            j = next(iter(matches))
            prev = self.rows[j]
            # Short generic titles recur in unrelated papers. Require corroborating authors.
            if len(title) > 34 or (row.get("a") and flat(row["a"]) == flat(prev.get("a"))):
                if i is None:
                    i = j
                elif i != j and "預印本" in (prev["k"], self.rows[i]["k"]):
                    # A revised arXiv title can bridge a preprint and an existing DOI.
                    self.rows[i] = combine(self.rows[i], self.rows.pop(j))
                    for key, target in self.urls.items():
                        if target == j:
                            self.urls[key] = i
                    for group in self.titles.values():
                        if j in group:
                            group.remove(j)
                            group.add(i)
        if i is None:
            i = self.serial
            self.serial += 1
            self.rows[i] = row
        else:
            self.rows[i] = combine(self.rows[i], row)
        self.index(i, row)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data, compact=False):
    options = {"separators": (",", ":")} if compact else {"indent": 2}
    content = json.dumps(data, ensure_ascii=False, **options) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    stage = path.with_suffix(".json.tmp")
    stage.write_text(content, encoding="utf-8", newline="\n")
    os.replace(stage, path)


def merge(root, arxiv, today, proceedings=None):
    archive = root / "archive"
    index = archive / "index.json"
    recent = archive / "recent.json"
    info = load(index)
    existing = []
    for year in YEARS:
        path = archive / (year + ".json")
        # Never silently replace a missing or truncated shard with a partial daily feed.
        rows = load(path) if path.exists() else []
        if len(rows) != info["counts"].get(year, 0) or any(r["d"][:4] != year for r in rows):
            raise ValueError(f"Archive/index mismatch for {year}")
        existing.extend(rows)
    catalog = Catalog(existing)
    cutoff = max(FIRST_REPORT, today - timedelta(days=44)).isoformat()
    feed = {}

    def remember(row):
        url = arxiv_url(row["u"])
        day = row["d"]
        if url and len(day) == 10 and cutoff <= day <= today.isoformat():
            feed[url] = dict(title=row["t"], url=url, date=day, venue="arXiv", domains=row["g"])

    # A journal promotion may have moved the preprint to alt yesterday.
    for item in load(recent) if recent.exists() else []:
        remember(dict(t=item["title"], d=item["date"], u=item["url"], g=item["domains"]))
    for row in existing:
        remember(row)
    for item in load(arxiv) if arxiv and arxiv.exists() else []:
        row = record(item, True, today)
        if row:
            remember(row)
            catalog.add(row)
    for item in load(proceedings) if proceedings and proceedings.exists() else []:
        row = record(item, False, today)
        if row:
            row["k"] = "會議與專書"
            catalog.add(row)
    for item in load(root / "journal_data.json")["papers"]:
        row = record(item, False, today)
        if row:
            catalog.add(row)

    groups = defaultdict(list)
    info.update(updated=today.isoformat(), counts={}, domains=Counter(), providers=Counter(), sources=Counter())
    for row in catalog.rows.values():
        groups[row["d"][:4]].append(row)
    for year in YEARS:
        path = archive / (year + ".json")
        if not groups[year] and not path.exists():
            continue
        rows = sorted(groups[year], key=lambda r: r["d"], reverse=True)
        info["counts"][year] = len(rows)
        for row in rows:
            info["domains"].update(row["g"])
            info["providers"][row["p"]] += 1
            info["sources"][row["s"]] += 1
        write(path, rows, compact=True)
    write(recent, sorted(feed.values(), key=lambda r: (r["date"], r["url"]), reverse=True))
    write(index, info)
    print(f"{len(catalog.rows)} archived, {len(feed)} recent arXiv papers")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arxiv", type=Path, help="Optional arxiv_history.py output")
    parser.add_argument("--proceedings", type=Path)
    args = parser.parse_args()
    merge(Path(__file__).resolve().parents[1], args.arxiv, datetime.now(timezone(timedelta(hours=8))).date(), args.proceedings)
