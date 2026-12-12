"""Fixture-only tests for the daily metadata job."""
from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from merge_recent import load, merge


TITLE = "Visual anomaly detection with synthetic defects in industrial imagery"


def preprint(number, day, title=TITLE, **updates):
    return dict(dict(title=title, date=day, url=f"https://arxiv.org/abs/{number}",
                     domains=["AD", "AS"], authors=["Li Wu"], routes=["diffusion"]), **updates)


def journal(day="2026-12-13", **updates):
    return dict(dict(title=TITLE, date=day, doi="10.1109/demo", venue="IEEE TIP",
                     source="Crossref", domains=["AD"], authors=["Li Wu"]), **updates)


class TestMergeRecent(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.archive = self.base / "archive"
        self.archive.mkdir()
        self.ax = self.base / "candidates.json"
        self.seed()

    def seed(self, **years):
        for year, records in years.items():
            (self.archive / f"{year}.json").write_text(json.dumps(records), encoding="utf-8")
        counts = {year: len(records) for year, records in years.items()}
        (self.archive / "index.json").write_text(json.dumps({"counts": counts}), encoding="utf-8")

    def run_merge(self, papers=(), new=None, day="2026-12-13"):
        (self.base / "journal_data.json").write_text(json.dumps({"papers": papers}), encoding="utf-8")
        if new is not None:
            self.ax.write_text(json.dumps(new), encoding="utf-8")
        merge(self.base, self.ax, date.fromisoformat(day))
        return load(self.archive / "index.json")

    def test_new_year_promotion_and_idempotence(self):
        old = dict(t=TITLE, d="2026-12-11", u="https://arxiv.org/abs/2612.10001",
                   v="arXiv", k="預印本", g=["AS"], p="arXiv", s="原始文獻",
                   r=["paste"], a="Li Wu", m="Paste")
        legacy = dict(t="Generic object detection", d="2020", u="https://doi.org/10.1109/legacy",
                      v="IEEE", k="期刊", g=["OD"], p="IEEE", s="Crossref")
        self.seed(**{"2020": [legacy], "2026": [old]})
        args = dict(day="2027-01-02", papers=[journal("2027-01-01", title=TITLE.upper())],
                    new=[preprint("2612.10001v2", "2026-12-11")])
        info = self.run_merge(**args)
        self.assertEqual(info["counts"], {"2020": 1, "2026": 0, "2027": 1})
        self.assertEqual(info["domains"], {"AD": 1, "AS": 1, "OD": 1})
        self.assertEqual(info["sources"], {"Crossref": 2})
        self.assertEqual(info["providers"], {"IEEE": 2})
        self.assertEqual(load(self.archive / "2020.json"), [legacy])
        paper, = load(self.archive / "2027.json")
        self.assertEqual(paper["u"], "https://doi.org/10.1109/demo")
        self.assertEqual(paper["alt"], old["u"])
        self.assertEqual((paper["m"], paper["r"]), ("Paste", ["paste"]))
        item, = load(self.archive / "recent.json")
        self.assertEqual(item, dict(title=TITLE, date="2026-12-11", url=old["u"],
                                    venue="arXiv", domains=["AD", "AS"]))
        before = {p.name: p.read_bytes() for p in self.archive.iterdir()}
        self.run_merge(**args)
        self.assertEqual({p.name: p.read_bytes() for p in self.archive.iterdir()}, before)

    def test_first_report_boundary_then_rolling_window_without_download(self):
        self.run_merge(new=[preprint(f"2612.101{d:02}", f"2026-12-{d:02}", TITLE + str(d))
                            for d in [8, 9, 10, 14]])
        path = self.archive / "recent.json"
        self.assertEqual([p["date"] for p in load(path)], ["2026-12-10", "2026-12-09"])
        self.ax.unlink()
        # 2026-12-10 is 44 days before 2027-01-23.
        self.run_merge(day="2027-01-23", papers=[journal("2027-01-10", title=TITLE + "10")])
        self.assertEqual([p["date"] for p in load(path)], ["2026-12-10"])
        self.run_merge(day="2027-01-23")
        self.assertEqual([p["date"] for p in load(path)], ["2026-12-10"])
        self.run_merge(day="2027-01-24")
        self.assertEqual(load(path), [])
        self.assertEqual(len(load(self.archive / "2026.json")), 2)

    def test_conference_only_feed(self):
        from journal_scan import harvest
        item = {"title": ["Image Classification via Prototype Optimization"],
                "container-title": ["International Conference on Vision"],
                "DOI": "10.1109/demo", "published": {"date-parts": [[2026, 12, 12]]}}
        def fetch(url):
            self.assertIn("proceedings-article", url)
            return {"message": {"items": [item]}}
        day = date(2026, 12, 13)
        summary, papers = harvest("Crossref", date(2026, 12, 1), day, fetch, lambda _: None, True)
        self.assertEqual(summary["status"], "ok")
        (self.base / "journal_data.json").write_text('{"papers":[]}', encoding="utf8")
        path = self.base / "proceedings.json"
        path.write_text(json.dumps(papers), encoding="utf8")
        merge(self.base, None, day, path)
        paper, = load(self.archive / "2026.json")
        self.assertEqual(paper["k"], "會議與專書")
        self.assertEqual(paper["g"], ["CLS"])

    def test_scope_doi_and_arxiv_aliases(self):
        unrelated = journal(title="Crystal defect generation in semiconductor materials",
                            domains=["AS"], routes=["gan"], doi="10.1109/material")
        no_evidence = journal(title="Visual defect detection in industrial camera images",
                              domains=["AD", "AS"], doi="10.1145/other", venue="ACM Computing")
        same_doi = dict(no_evidence, doi="https://doi.org/10.1145/OTHER", domains=["OD"])
        synthesis = journal(title="Industrial defect image synthesis with GAN",
                            domains=["AS"], doi="10.1016/gan", venue="Pattern Recognition")
        result = self.run_merge(papers=[unrelated, no_evidence, same_doi, synthesis],
                                new=[preprint("2612.10101v1", "2026-12-09"),
                                     preprint("2612.10101v2", "2026-12-09")])
        self.assertEqual(result["counts"], {"2026": 3})
        self.assertEqual(result["domains"], {"AD": 2, "OD": 1, "AS": 2})
        self.assertEqual(result["providers"], {"ACM": 1, "Elsevier": 1, "arXiv": 1})
        papers = {row["p"]: row for row in load(self.archive / "2026.json")}
        self.assertEqual(papers["Elsevier"]["r"], ["gan"])
        self.assertNotIn("r", papers["ACM"])
        self.assertEqual(len(load(self.archive / "recent.json")), 1)

    def test_published_first_then_preprint(self):
        self.run_merge(papers=[journal()])
        self.run_merge(new=[preprint("2612.10001", "2026-12-09")])
        paper, = load(self.archive / "2026.json")
        self.assertEqual(paper["k"], "期刊")
        self.assertEqual(paper["alt"], "https://arxiv.org/abs/2612.10001")
        self.assertEqual(paper["r"], ["diffusion"])
        self.run_merge(new=[preprint("2612.10001", "2026-12-09", TITLE + " revised")])
        self.assertEqual(len(load(self.archive / "2026.json")), 1)

    def test_missing_year_must_not_shrink_archive(self):
        bad = {"counts": {"2020": 55}}
        path = self.archive / "index.json"
        path.write_text(json.dumps(bad), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "2020"):
            self.run_merge(papers=[journal()])
        self.assertEqual(load(path), bad)
        self.assertFalse((self.archive / "recent.json").exists())


if __name__ == "__main__":
    unittest.main()
