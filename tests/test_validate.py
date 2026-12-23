import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate_bank as v  # noqa: E402

HTML = (ROOT / "index.html").read_text("utf-8")
BANK = json.loads(v.BANK_RE.search(HTML).group(1))


class ValidateTest(unittest.TestCase):
    def errors(self, change):
        bank = copy.deepcopy(BANK)
        change(bank["questions"], bank)
        return " | ".join(v.validate_bank(bank)[0])

    def test_shipped_file_is_clean(self):
        errors, warnings, bank = v.validate_html(HTML)
        self.assertEqual((errors, warnings), ([], []))
        self.assertEqual(v.validate_bank(bank), ([], []))

    def test_format_in_skill_md_is_valid(self):
        # Some AIs only get SKILL.md, so its example must import as is.
        text = (ROOT / "SKILL.md").read_text("utf-8")
        bank = json.loads(text.split("```json\n")[1].split("```")[0])
        self.assertEqual({q["type"] for q in bank["questions"]}, {"single", "multi", "tf", "fill", "essay"})
        self.assertEqual(v.validate_bank(bank), ([], []))

    def test_rejects_bad_banks(self):
        cases = {
            "invalid single": lambda q, b: q[0].update(answer=True),
            "invalid multi": lambda q, b: q[1].update(answer=[]),
            "duplicate options": lambda q, b: q[0].update(options=["a", "a", "b"]),
            "2 text options": lambda q, b: q[0].pop("options"),
            "duplicate question id": lambda q, b: q[1].update(id=q[0]["id"]),
            "status must be": lambda q, b: q[0]["source"].update(status="banana"),
            "https url": lambda q, b: q[0]["source"].pop("url"),
            "allowed_domains": lambda q, b: q[0]["source"].update(url="https://example.com/"),
            "YYYY-MM-DD": lambda q, b: q[0]["source"].update(checked_date="soon"),
            "in the future": lambda q, b: q[0]["source"].update(checked_date="2999-01-01"),
            "rubric[0]": lambda q, b: q[5]["rubric"][0].pop("points"),
            "status 'upload'": lambda q, b: b["meta"].update(source_mode="upload_only"),
        }
        for expected, change in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, self.errors(change))

    def test_html_checks(self):
        for bad in (HTML.replace("connect-src 'none'", "connect-src *"),
                    HTML.replace("</head>", '<script src="https://cdn.example.com/x.js"></script></head>'),
                    HTML.replace("'use strict';", "fetch('/x');", 1),
                    HTML.replace("為何？", "<b>為何？", 1)):
            self.assertTrue(v.validate_html(bad)[0])


if __name__ == "__main__":
    unittest.main()
