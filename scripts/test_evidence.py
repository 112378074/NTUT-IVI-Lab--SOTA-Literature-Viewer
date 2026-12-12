"""Check the public evidence bundles without importing the original workbooks."""
from collections import Counter
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def bundle(name):
    text = (ROOT / (name + ".js")).read_text(encoding="utf-8-sig")
    head, value = text.split(" = ", 1)
    assert head == "const " + name.upper()
    return json.loads(value.strip().removesuffix(";"))


class EvidenceTest(unittest.TestCase):
    def test_rankings(self):
        boards = bundle("boards")
        self.assertEqual({b["area"] for b in boards}, {"AD", "AS", "CLS", "OD"})
        for b in boards:
            with self.subTest(area=b["area"], dataset=b["dataset"], protocol=b["protocol"]):
                self.assertTrue(b["evidence"] and b["url"].startswith("https://"))
                self.assertIn(b["direction"], ("higher", "lower"))
                values = [e["value"] for e in b["entries"]]
                self.assertGreaterEqual(len(values), 2)
                self.assertEqual(values, sorted(values, reverse=b["direction"] == "higher"))
                self.assertEqual(len(values), len({e["method"] for e in b["entries"]}))

    def test_sources(self):
        records = bundle("evidence")["records"]
        self.assertEqual(len(records), len({r["id"] for r in records}))
        for r in records:
            if r.get("verified"):
                self.assertIn(r["status"], ("matched", "reference", "software"))
                self.assertTrue(r["fields"] and r["ref"].startswith("https://"), r["id"])
            if r["scored"] and not r.get("verified"):
                self.assertTrue(r.get("why") or r.get("note"))

    def test_archive(self):
        base = ROOT / "archive"
        index = json.loads((base / "index.json").read_text(encoding="utf-8"))
        domains, providers, sources = Counter(), Counter(), Counter()
        seen = set()
        for year, n in index["counts"].items():
            rows = json.loads((base / (year + ".json")).read_text(encoding="utf-8"))
            self.assertEqual(n, len(rows))
            for r in rows:
                self.assertTrue(r["d"].startswith(year))
                self.assertTrue(r["u"].startswith("https://"))
                self.assertNotIn(r["u"].casefold(), seen)
                seen.add(r["u"].casefold())
                domains.update(r["g"])
                providers[r["p"]] += 1
                sources[r["s"]] += 1
                if "AS" in r["g"]:
                    self.assertTrue(r.get("r"))
        self.assertEqual(index["domains"], domains)
        self.assertEqual(index["providers"], providers)
        self.assertEqual(index["sources"], sources)
