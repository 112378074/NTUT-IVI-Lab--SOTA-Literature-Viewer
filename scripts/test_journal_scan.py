"""Offline tests: python -B -m unittest discover -s scripts -p test_journal_scan.py"""
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

import journal_scan as js

START = date(2026, 11, 13)
TODAY = date(2026, 12, 12)


def article(**kwargs):
    row = {
        "title": ["<jats:italic>Visual</jats:italic> Anomaly Detection &amp; Defect Synthesis"],
        "container-title": ["Test Journal"],
        "DOI": "https://doi.org/10.1234/Paper.1",
        "author": [{"given": "Example", "family": "Author"}],
        "published-online": {"date-parts": [[2026, 11, 13]]},
        "published": {"date-parts": [[2027, 1, 1]]},
    }
    row.update(kwargs)
    return row


def paper(**kwargs):
    return dict(js.metadata(article(), "Crossref", START, TODAY), **kwargs)


class Criteria(unittest.TestCase):
    def test_four_topics(self):
        cases = {
            "Industrial anomaly localization": ["AD"],
            "Multi-class 3D anomaly detection": ["AD"],
            "Surface defect detection using transformers": ["AD"],
            "Detecting visual anomalies with diffusion": ["AD"],
            "Real-Time 3D Object Detection": ["OD"],
            "Few-shot object detectors": ["OD"],
            "Salient object detection for RGB-D images": ["OD"],
            "Zero-shot image classification": ["CLS"],
            "Fine-grained visual recognition": ["CLS"],
            "Nonparametric defect image generation": ["AS"],
            "Synthetic defects for visual anomaly detection": ["AD", "AS"],
            "Generating realistic industrial anomalies": ["AS"],
            "Synthesis of anomalous images": ["AS"],
            "Industrial anomaly detection with synthetic anomalies": ["AD", "AS"],
        }
        for text, tags in cases.items():
            with self.subTest(title=text):
                self.assertEqual(js.classify(text), tags)
        self.assertEqual(js.classify("Defect synthesis via diffusion", "Surface images from MVTec AD"), ["AS"])

    def test_noise(self):
        for title in (
            "Retraction: Visual anomaly detection", "Erratum to Image Classification",
            "A Survey of Object Detection", "Systematic review of image classification",
            "Financial time-series anomaly detection using image embeddings",
            "Malware anomaly detection with vision transformers",
            "Vibration signals for anomaly detection", "Catalysis via defect generation in metal oxides",
            "Defect synthesis for photoelectrochemistry", "Infrared object tracking",
            "Anomaly detection in wireless sensor networks", "3D semantic segmentation",
            "Unsupervised industrial anomaly detection of sensor signals",
            "Visual classification of animal breeds in regional herds",
            "Metal object detection by inductive sensor",
            "Identification of cosmic chronometers using anomaly detection",
        ):
            with self.subTest(title=title):
                self.assertEqual(js.classify(title), [])
        self.assertEqual(js.classify("Industrial anomaly detection", "Learning from sensor streams"), [])

    def test_synthesis_context(self):
        title = "Industrial anomaly detection"
        self.assertEqual(js.classify(title, "Generating defect heatmaps for images"), ["AD"])
        self.assertEqual(js.classify(title, "The algorithm generates anomaly scores from images"), ["AD"])
        self.assertEqual(js.classify(title, "The model synthesizes unseen defect features"), ["AD", "AS"])
        self.assertEqual(js.classify("Using rendered synthetic images for weld defect detection"), ["AD", "AS"])
        self.assertEqual(js.classify("Multi-signal industrial anomaly detection",
                                     "Pseudo-anomaly synthesis on MVTec AD"), ["AD", "AS"])

    def test_journal_filter(self):
        for venue in ("EPJ Web of Conferences", "ITM Web of Conferences",
                      "Journal of Physics: Conference Series", "Proceedings of the HI-AM Conference",
                      "Applied and Computational Engineering", "AIP Conference Proceedings"):
            with self.subTest(venue=venue):
                self.assertIsNone(js.metadata(article(**{"container-title": [venue]}), "Crossref", START, TODAY))
        self.assertIsNotNone(js.metadata(article(**{"container-title": ["Proceedings of the IEEE"]}),
                                         "Crossref", START, TODAY))

    def test_crossref_requires_real_publication_day(self):
        result = paper()
        self.assertEqual(result["date"], START.isoformat())
        self.assertEqual(result["added"], TODAY.isoformat())
        self.assertEqual(result["title"], "Visual Anomaly Detection & Defect Synthesis")
        self.assertEqual(result["url"], "https://doi.org/10.1234/paper.1")
        self.assertEqual(result["authors"], ["Example Author"])
        for parts in ([2026, 11], [2026], [2026, 12, 13], [2026, 11, 12]):
            row = article(**{"published-online": {"date-parts": [parts]},
                             "created": {"date-parts": [[2026, 12, 11]]}})
            self.assertIsNone(js.metadata(row, "Crossref", START, TODAY))
        self.assertIsNone(js.metadata(article(DOI="https://other.example/test"), "Crossref", START, TODAY))

    def test_openalex_context_and_metadata(self):
        row = {
            "doi": "https://doi.org/10.1234/AbC", "title": "Learning defect generation",
            "publication_date": TODAY.isoformat(),
            "primary_location": {"source": {"display_name": "Journal B"}},
            "authorships": [{"author": {"display_name": "First Author"}}],
            "abstract_inverted_index": {"images": [1], "defective": [0]},
        }
        item = js.metadata(row, "OpenAlex", START, TODAY)
        self.assertEqual(item["domains"], ["AS"])
        self.assertEqual(item["venue"], "Journal B")
        self.assertEqual(item["authors"], ["First Author"])
        self.assertEqual(item["doi"], "10.1234/abc")
        row["is_retracted"] = True
        self.assertIsNone(js.metadata(row, "OpenAlex", START, TODAY))

    def test_merge_by_doi_or_normalized_title(self):
        first = paper(added="2026-12-01", source="OpenAlex", authors=[], domains=["AD"])
        again = paper(title="Visual anomaly detection & defect-synthesis", doi="10.1234/ABC")
        alternate = paper(title="Different capitalization", doi="https://doi.org/10.1234/PAPER.1")
        papers = js.merge([first, again, alternate])
        self.assertEqual(len(papers), 1)
        self.assertEqual(papers[0]["added"], "2026-12-01")
        self.assertEqual(papers[0]["source"], "Crossref")
        self.assertEqual(papers[0]["domains"], ["AD", "AS"])
        self.assertEqual(js.merge(papers + [again]), papers)

    def test_alias_bridge(self):
        a = paper(title="Title A")
        b = paper(title="Title B", doi="10.1234/other", added="2026-11-30")
        bridge = dict(a, title=b["title"])
        rows = js.merge([a, b, bridge, b])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["added"], "2026-11-30")


class Retrieval(unittest.TestCase):
    def test_query_windows(self):
        filters = [parse_qs(urlsplit(url).query)["filter"][0]
                   for url in js.requests_for("Crossref", START, TODAY)]
        for field in ("created-date", "online-pub-date"):
            self.assertIn(f"type:journal-article,from-{field}:{START},until-{field}:{TODAY}", filters)
        for url in js.requests_for("OpenAlex", START, TODAY):
            params = parse_qs(urlsplit(url).query)
            self.assertIn("primary_location.source.type:journal", params["filter"][0])
            self.assertIn("is_retracted:false", params["filter"][0])

    def test_retry_is_bounded_and_recovers(self):
        fetch = Mock(side_effect=[HTTPError("", 429, "rate", {"Retry-After": "4"}, None),
                                  {"results": []}, {"results": []}, {"results": []}, {"results": []}])
        pause = Mock()
        summary, rows = js.harvest("OpenAlex", START, TODAY, fetch, pause)
        pause.assert_any_call(4)
        self.assertEqual(summary["status"], "ok")
        self.assertEqual(rows, [])

    def test_partial_harvest_and_circuit_break(self):
        fetch = Mock(side_effect=[{"message": {"items": [article(), {}, {"title": []}]}}] +
                                 [TimeoutError()] * 6)
        summary, rows = js.harvest("Crossref", START, TODAY, fetch, Mock())
        self.assertEqual(len(rows), 1)
        self.assertEqual(summary["status"], "partial")
        self.assertEqual(fetch.call_count, 7)

    def test_source_failure_keeps_files_unchanged(self):
        fail = Mock(return_value=({"name": "mock", "status": "failed"}, []))
        with tempfile.TemporaryDirectory() as folder, redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            path = Path(folder) / "output.json"
            self.assertEqual(js.scan(path, 14, TODAY, fail), 1)
            self.assertFalse(path.exists())
            before = b'{"papers":[]}\n'
            path.write_bytes(before)
            self.assertEqual(js.scan(path, 14, TODAY, fail), 1)
            self.assertEqual(path.read_bytes(), before)

    def test_scan_preserves_history_and_is_idempotent(self):
        def collect(source, start, end):
            self.assertEqual(start, START)
            self.assertEqual(end, TODAY)
            if source == "Crossref":
                return dict(name=source, status="ok"), [paper()]
            return dict(name=source, status="failed"), []

        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            path = Path(folder) / "output.json"
            old = paper(title="Old image classification", doi="10.1234/old",
                        date="2025-12-01", added="2025-12-01")
            path.write_text(json.dumps({"papers": [old]}), encoding="utf-8")
            self.assertEqual(js.scan(path, 30, TODAY, collect), 0)
            saved = path.read_bytes()
            self.assertEqual(json.loads(saved)["papers"], [paper(), old])
            self.assertEqual(js.scan(path, 30, TODAY, collect), 0)
            self.assertEqual(saved, path.read_bytes())


if __name__ == "__main__":
    unittest.main()
