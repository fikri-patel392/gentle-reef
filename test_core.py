import tempfile
import unittest
from pathlib import Path

from reef import summarize_csv


class ReefSummaryTests(unittest.TestCase):
    def summarize(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "samples.csv"
            path.write_text(text, encoding="utf-8")
            return summarize_csv(path)

    def test_groups_trims_and_sorts_reefs(self):
        result = self.summarize(
            "reef,cover_pct\nSouth,20\n North ,40\nSouth,30\n"
        )
        self.assertEqual(list(result), ["North", "South"])
        self.assertEqual(result, {
            "North": {"samples": 1, "mean_cover_pct": 40.0},
            "South": {"samples": 2, "mean_cover_pct": 25.0},
        })

    def test_rounds_mean_and_accepts_boundaries(self):
        result = self.summarize("reef,cover_pct\nA,0\nA,100\nA,0\n")
        self.assertEqual(result["A"], {
            "samples": 3, "mean_cover_pct": 33.33,
        })

    def test_header_only_returns_empty_summary(self):
        self.assertEqual(self.summarize("reef,cover_pct\n"), {})

    def test_accepts_utf8_bom(self):
        for rows, expected in (
            ("", {}),
            ("A,25\nA,75\n", {
                "A": {"samples": 2, "mean_cover_pct": 50.0},
            }),
        ):
            with self.subTest(rows=rows):
                self.assertEqual(
                    self.summarize("\ufeffreef,cover_pct\n" + rows),
                    expected,
                )

    def test_rejects_invalid_coverage(self):
        for value in ("-1", "101", "nan", "inf", "bad", ""):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.summarize(f"reef,cover_pct\nA,{value}\n")

    def test_requires_columns(self):
        with self.assertRaisesRegex(ValueError, "Required columns"):
            self.summarize("reef,depth\nA,10\n")

    def test_rejects_blank_reef(self):
        with self.assertRaisesRegex(ValueError, "Reef name"):
            self.summarize("reef,cover_pct\n ,25\n")


if __name__ == "__main__":
    unittest.main()
