"""Collect recent CV journal metadata, separate from verified benchmark scores.

Run from the project root: python scripts/journal_scan.py --days 30
Both APIs are public. Bounded relevance searches intentionally sample candidates
across all journals. A local title/context check decides what appears in the feed.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta, timezone
from html import unescape
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
import time
import unicodedata
from urllib.error import HTTPError
from urllib.parse import quote, unquote, urlencode
from urllib.request import Request, urlopen
from synthesis import TERMS, routes


TOPICS = ("AD", "OD", "CLS", "AS")
SEARCHES = (
    "visual anomaly detection", "industrial anomaly detection", "surface defect detection",
    "object detection", "image classification", "fine grained visual classification",
    "anomaly synthesis", "defect generation", "anomaly generation", "defect synthesis",
    "defect image generation", "synthetic anomalies", "3D anomaly detection",
    "lesion synthesis", "synthetic lesions", "tumor synthesis", "defect image synthesis",
    "pseudo anomalies", "feature level anomaly synthesis",
)
OPENALEX_TERMS = (
    ("visual anomaly detection", "industrial anomaly detection", "anomaly localization",
     "anomaly segmentation", "surface defect detection", "industrial defect detection"),
    ("object detection", "object detector", "detecting objects"),
    ("image classification", "visual classification", "image recognition", "classifying images"),
    TERMS + ("defect generation", "generating anomalies"),
)


def clean(text):
    """Keep only plain metadata, including when Crossref supplies JATS."""
    if not isinstance(text, str):
        return ""
    return " ".join(re.sub(r"<[^>]+>", " ", unescape(text)).split())


def words(text):
    return re.sub(r"[\W_]+", " ", unicodedata.normalize("NFKC", text).casefold()).strip()


def normalize_doi(value):
    doi = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", clean(value), flags=re.I)
    doi = unquote(doi).strip().lower()
    return doi if re.fullmatch(r"10\.\d{4,9}/[^\s<>]+", doi) else ""


NON_PAPER = re.compile(
    r"\b(review|survey|erratum|corrigendum|retraction|retracted|withdrawn|editorial|"
    r"meta analysis|bibliometric|correction to|author correction|publisher correction|"
    r"expression of concern|call for papers)\b|^correction\b"
)
PROCEEDINGS = re.compile(
    r"\b(conferences?|symposia|symposium|workshops?|lecture notes in|procedia|"
    r"proceedings of spie|aip proceedings|iop conference series)\b|"
    r"^(applied and computational engineering|"
    r"transactions on computer science and intelligent systems research)$"
)
NON_CV = re.compile(
    r"\b(network traffic|network intrusion|cybersecurity|cyber attacks?|malware|financial|"
    r"fraud|log anomaly|time series|power grid|transaction|wireless sensor network|"
    r"acoustic anomaly|vibration signals?|sensor signals?|industrial sensor|inductive sensors?|"
    r"crystal defects?|lattice defects?|semiconductor physics|microservices?|scada|"
    r"cosmolog\w*|cosmic chronometers?|quantum limits|electromagnetic induction)\b"
)
VISION = re.compile(
    r"\b(visual|vision|images?|imaging|video|pixels?|mvtec\w*|btad|visa dataset|"
    r"surface (?:defect|anomal\w*)|texture|camera|point clouds?|3d anomal\w*|rgb|yolo\w*|"
    r"imagenet|cifar|industrial defects?|"
    r"industrial inspection|photorealistic|stable diffusion|inpainting|text to image)\b"
)
ANOMALY = re.compile(
    r"\b(?:anomal(?:y|ies|ous regions?)|defects?) (?:\w+ ){0,2}"
    r"(?:detection|segmentation|locali[sz]ation|inspection|recognition)\b|"
    r"\b(?:detecting|locali[sz]ing|segmenting|detection of) (?:\w+ ){0,2}(?:anomalies|defects)\b"
)
SYNTHESIS = re.compile(
    r"\b(?:anomal(?:y|ous)|defect|defective)(?: (?:image|sample|data|mask)s?)? "
    r"(?:synthesis|generation|simulation|synthesi[sz]er|generator)s?\b|"
    r"\b(?:synthesi[sz](?:ing|ed|es)|generating|generates|generation of|simulation of|synthesis of|"
    r"simulating|synthetic|simulated|pseudo) (?:\w+ ){0,2}(?:anomalies|anomaly|defects?|"
    r"anomalous (?:images?|samples?)|defective (?:images?|samples?))\b"
    r"(?! (?:heat ?maps?|scores?|saliency|predictions?|responses?|probabilities|labels?|maps?)\b)"
)
CV_METHOD = re.compile(
    r"\b(model|network|learning|neural|transformers?|algorithm|cnn|convolutional|"
    r"computer vision|architecture|transformer|clip|few shot|zero shot|classifier|"
    r"deep|multimodal|fine grained|automatic|automated|robots?|robotic|digital)\b"
)


def classify(title, abstract=""):
    t = words(title)
    if NON_PAPER.search(t) or NON_CV.search(t):
        return []
    summary = words(abstract)
    context = t + " " + summary
    visual = VISION.search(context)
    if not visual and re.search(r"\bindustrial anomal", t):
        # Several industrial papers are indexed without abstracts. Retain
        # these unless the available abstract points to non-visual sensors.
        visual = not re.search(r"\b(sensor streams?|iot|time series|process signals?|"
                               r"sensor data|vibration|sensor readings|sensor networks?)\b", summary)
    tags = []
    if visual and ANOMALY.search(t):
        tags.append("AD")
    if re.search(r"\b(objects? detect(?:ion|ors?)|detecting (?:\w+ ){0,2}objects|"
                 r"detection of (?:\w+ ){0,2}objects)\b", t):
        tags.append("OD")
    if (re.search(r"\b(images?|scene) (?:classification|recognition|classifier)s?\b|"
                  r"\b(?:classifying|classification of) (?:\w+ ){0,2}images\b", t)
            or (re.search(r"\bvisual (classification|recognition)\b", t) and CV_METHOD.search(context))):
        tags.append("CLS")
    if routes(title, abstract):
        tags.append("AS")
    return tags


def crossref_date(row):
    # Prefer the original online day to a later print issue. Never promote a
    # registration date, a partial month/year or a future date to a release.
    for key in ("published-online", "published", "published-print"):
        parts = (row.get(key) or {}).get("date-parts", [[]])[0]
        if len(parts) == 3:
            return date(*parts)
    return None


def metadata(row, source, start, today, conference=False):
    if source == "Crossref":
        title = clean(row["title"][0])
        venue = clean(row["container-title"][0])
        doi = normalize_doi(row["DOI"])
        day = crossref_date(row)
        authors = [clean(f"{a.get('given') or ''} {a.get('family') or ''}") or clean(a.get("name"))
                   for a in row.get("author") or []]
        abstract = clean(row.get("abstract"))
    else:
        if row.get("is_retracted"):
            return None
        title = clean(row["title"])
        venue = clean(row["primary_location"]["source"]["display_name"])
        doi = normalize_doi(row["doi"])
        day = date.fromisoformat(row["publication_date"])
        authors = [clean((a.get("author") or {}).get("display_name")) for a in row.get("authorships") or []]
        index = row.get("abstract_inverted_index") or {}
        abstract = clean(" ".join(token for _, token in sorted(
            (pos, token) for token, positions in index.items() for pos in positions if pos < 600
        )))
    if not (title and venue and doi and day and start <= day <= today) or (not conference and PROCEEDINGS.search(words(venue))):
        return None
    tags = classify(title, abstract)
    if not tags:
        return None
    return dict(title=title, doi=doi, url="https://doi.org/" + quote(doi, safe="/:;()"),
                venue=venue, date=day.isoformat(), domains=tags,
                authors=[a for a in authors if a], source=source, added=today.isoformat(),
                routes=routes(title,abstract) if 'AS' in tags else [])


def requests_for(source, start, today):
    if source == "Crossref":
        for date_field in ("created-date", "online-pub-date"):
            for term in SEARCHES:
                yield "https://api.crossref.org/works?" + urlencode({
                    "query.title": term, "rows": 100,
                    "filter": f"type:journal-article,from-{date_field}:{start},until-{date_field}:{today}",
                    "select": "title,DOI,container-title,published,published-online,published-print,author,abstract"
                })
    else:
        for group in OPENALEX_TERMS:
            yield "https://api.openalex.org/works?" + urlencode({
                "search.title_and_abstract": " OR ".join(f'"{term}"' for term in group),
                "filter": ("type:article,primary_location.source.type:journal,is_retracted:false,"
                           f"from_publication_date:{start},to_publication_date:{today}"),
                "per_page": 100,
                "select": "title,doi,primary_location,publication_date,authorships,abstract_inverted_index"
            })


def fetch_json(url):
    request = Request(url, headers={"User-Agent": "CVJournalScan/1.0", "Accept": "application/json"})
    with urlopen(request, timeout=15) as response:
        limit = 12 * 1024 * 1024
        body = response.read(limit + 1)
        if len(body) > limit:
            raise ValueError("API response exceeded size limit")
        return json.loads(body)


def harvest(source, start, today, fetch=fetch_json, pause=time.sleep, conference=False):
    urls = list(requests_for(source, start, today))
    if conference:
        urls = [url.replace("journal-article", "proceedings-article") for url in urls
                if "created-date" in url]
    records, errors = [], []
    completed = candidates = consecutive_failures = 0
    for n, url in enumerate(urls):
        if n:
            pause(1.05)
        for attempt in range(2):
            try:
                body = fetch(url)
                items = body["message"]["items"] if source == "Crossref" else body["results"]
                if not isinstance(items, list):
                    raise ValueError("invalid result list")
                break
            except (OSError, HTTPException, ValueError, KeyError, TypeError) as exc:
                code = exc.code if isinstance(exc, HTTPError) else None
                if attempt or (code and code < 500 and code != 429):
                    errors.append(f"query {n + 1}: {code or type(exc).__name__}")
                    items = None
                    break
                retry = exc.headers.get("Retry-After", "") if code and exc.headers else ""
                if retry.isdigit() and int(retry) > 30:
                    errors.append(f"query {n + 1}: {code}, long Retry-After")
                    items = None
                    consecutive_failures = 2
                    break
                pause(max(2, int(retry)) if retry.isdigit() else 3)
        if items is None:
            consecutive_failures += 1
            if consecutive_failures >= 3:
                break
            continue
        completed += 1
        consecutive_failures = 0
        candidates += len(items)
        for row in items:
            try:
                record = metadata(row, source, start, today, conference=conference)
            except (ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError):
                # A malformed or incomplete record should not abort a whole query.
                continue
            if record:
                records.append(record)
    status = "failed" if not completed else "partial" if errors else "ok"
    return dict(name=source, status=status, queries=completed, planned=len(urls),
                candidates=candidates, matched=len({p["doi"] for p in records}),
                errors=errors), records


def combine(previous, item):
    best = previous if previous["source"] == "Crossref" else item
    if previous.get("verified_by") and (previous.get("checked_title"), previous["doi"]) == (best["title"], best["doi"]):
        best = dict(best, **{k: previous[k] for k in ("verified_by", "record_url", "checked_title")})
        if previous["doi"] in ("10.55041/ijsrem69802", "10.5281/zenodo.24726989"):
            best["venue"] = previous["venue"]
    return dict(best, added=min(previous["added"], item["added"]),
                domains=[t for t in TOPICS if t in previous["domains"] or t in item["domains"]],
                authors=best["authors"] or item["authors"] or previous["authors"])


def merge(records):
    """Keep one entry per DOI or normalized title and retain original discovery dates."""
    aliases, papers = {}, {}
    for item in records:
        doi = normalize_doi(item["doi"])
        title = words(item["title"]).replace(" ", "")
        if not doi or not title:
            raise ValueError("invalid stored DOI or title")
        doi_key, title_key = aliases.get(doi), aliases.get(title)
        key = doi_key or title_key or doi
        if key in papers:
            item = combine(papers[key], item)
        if doi_key and title_key and doi_key != title_key:
            # A later record may bridge two previously separate alias groups.
            item = combine(item, papers.pop(title_key))
            for alias, target in aliases.items():
                if target == title_key:
                    aliases[alias] = key
        papers[key] = item
        aliases[doi] = aliases[title] = key
    return sorted(papers.values(), key=lambda p: (p["date"], p["doi"]), reverse=True)


def scan(output, days, today, collect=harvest):
    start = today - timedelta(days=days - 1)
    existing = json.loads(output.read_text(encoding="utf-8-sig"))["papers"] if output.exists() else []
    sources = []
    records = list(existing)
    for name in ("Crossref", "OpenAlex"):
        summary, rows = collect(name, start, today)
        print(json.dumps(summary), flush=True)
        sources.append(summary)
        records.extend(rows)
    if not any(s["status"] != "failed" for s in sources):
        print("All journal sources failed. Previous feed left unchanged.", file=sys.stderr)
        return 1
    papers = merge(records)
    payload = dict(updated=today.isoformat(), sources=sources, papers=papers)
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = NamedTemporaryFile("w", dir=output.parent, encoding="utf-8", delete=False)
    try:
        with temp:
            json.dump(payload, temp, ensure_ascii=False, indent=2)
            temp.write("\n")
        os.replace(temp.name, output)
    finally:
        Path(temp.name).unlink(missing_ok=True)
    print(f"{len(papers)} papers across {len({p['venue'] for p in papers})} journals.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=14, help="inclusive publication window (default: 14)")
    parser.add_argument("--output", type=Path, default=Path("journal_data.json"))
    parser.add_argument("--proceedings", type=Path, help="Optional temporary conference file")
    args = parser.parse_args()
    if not 1 <= args.days <= 365:
        parser.error("--days must be between 1 and 365")
    today = datetime.now(timezone(timedelta(hours=8))).date()
    status = scan(args.output, args.days, today)
    if args.proceedings:
        summary, rows = harvest("Crossref", today - timedelta(days=args.days-1), today, conference=True)
        print("Proceedings", json.dumps(summary))
        if summary["status"] != "failed":
            args.proceedings.write_text(json.dumps(merge(rows), ensure_ascii=False), encoding="utf8")
    sys.exit(status)
