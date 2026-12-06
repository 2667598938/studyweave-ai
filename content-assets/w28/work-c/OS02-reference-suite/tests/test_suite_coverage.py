import csv, importlib, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "reference"
MATRIX = ROOT / "coverage" / "reference-coverage.csv"


class SuiteCoverageTest(unittest.TestCase):
    def test_fifteen_rows(self):
        with MATRIX.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 15)
        self.assertEqual(len({r["point_id"] for r in rows}), 15)
        self.assertEqual(len({r["module"] for r in rows}), 15)

    def test_all_modules_import(self):
        with MATRIX.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            self.assertTrue((REF / f"{r['module']}.py").is_file(), r["module"])
            importlib.import_module(f"reference.{r['module']}")

    def test_no_empty_module(self):
        for p in REF.glob("*.py"):
            if p.name == "__init__.py":
                continue
            self.assertGreater(p.stat().st_size, 300, p.name)


if __name__ == "__main__":
    unittest.main()
