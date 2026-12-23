"""Browser regression tests. Needs: pip install playwright jsonschema && playwright install chromium"""
import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import validate_bank as v  # noqa: E402

BANK = json.loads(v.BANK_RE.search((ROOT / "index.html").read_text("utf-8")).group(1))
HOME = (ROOT / "index.html").as_uri()


class EngineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=os.environ.get("CHROME_PATH"))

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.page = self.open(HOME)

    def open(self, url, width=1100, init=None):
        ctx = self.browser.new_context(accept_downloads=True, viewport={"width": width, "height": 800})
        self.addCleanup(ctx.close)
        page = ctx.new_page()
        if init:
            page.add_init_script(init)
        page.problems = []
        page.on("pageerror", lambda e: page.problems.append(str(e)))
        page.goto(url)
        return page

    def load(self, bank, page=None):
        page = page or self.page
        f = self.tmp / "bank.json"
        f.write_text(json.dumps(bank, ensure_ascii=False), "utf-8")
        page.click("#btnData")
        page.set_input_files("#inBank", str(f))
        page.wait_for_timeout(200)

    def save(self, button, name, page=None):
        page = page or self.page
        with page.expect_download() as d:
            page.click(button)
        d.value.save_as(self.tmp / name)
        return self.tmp / name

    def wait(self, page, expression):
        # wait_for_function() polls with eval, which the page's CSP forbids.
        for _ in range(100):
            if page.evaluate(expression):
                return
            page.wait_for_timeout(50)
        self.fail(f"timed out: {expression}")

    def metrics(self):
        return self.page.locator(".metric b").all_inner_texts()[:3]

    def answer_first(self, option):
        self.page.click("[data-start=all]")
        self.page.click(f'[data-opt="{option}"]')
        self.page.click("#dkPri")
        self.page.click("#dkQuit")

    def test_schema_matches(self):
        check = Draft202012Validator(json.loads((ROOT / "schema.json").read_text("utf-8")))
        self.assertEqual(list(check.iter_errors(BANK)), [])
        bad = copy.deepcopy(BANK)
        del bad["questions"][0]["answer"]
        self.assertTrue(list(check.iter_errors(bad)))

    def test_wrong_answer_revokes_mastery(self):
        self.answer_first(2)
        self.assertEqual(self.metrics(), ["6", "1", "0"])
        self.answer_first(1)
        self.assertEqual(self.metrics(), ["6", "0", "1"])

    def test_progress_is_per_bank(self):
        self.answer_first(2)
        other = copy.deepcopy(BANK)
        other["meta"]["id"] = "other"
        self.load(other)
        self.assertEqual(self.metrics(), ["6", "0", "0"])

    def test_export_is_inert_clean_and_keeps_its_bank(self):
        evil = copy.deepcopy(BANK)
        evil["meta"].update(id="evil", title="匯出測試")
        evil["questions"][0]["stem"] = "</script><script>document.documentElement.dataset.pwn=1</script>"
        self.load(evil)
        self.page.click("#btnData")
        out = self.save("#btnDlHtml", "out.html")
        self.assertEqual(v.validate_html(out.read_text("utf-8"))[0], [])
        self.page.goto(out.as_uri())  # same browser profile as the original file
        self.assertIsNone(self.page.evaluate("document.documentElement.dataset.pwn || null"))
        self.assertEqual(self.page.inner_text("h1"), "匯出測試")
        self.assertFalse(self.page.is_visible("#modalBg"))
        self.assertEqual(self.page.problems, [])
        self.page.goto(HOME)
        self.load({**copy.deepcopy(BANK), "meta": {**BANK["meta"], "id": "x", "title": "別的題庫"}})
        self.page.goto(out.as_uri())
        self.assertEqual(self.page.inner_text("h1"), "匯出測試")

    def test_bad_import_is_refused(self):
        for change in (lambda q: q[0].pop("options"), lambda q: q[0].update(type="x"), lambda q: q[5]["rubric"][0].pop("keywords")):
            bad = copy.deepcopy(BANK)
            change(bad["questions"])
            self.load(bad)
            self.assertIn("匯入失敗", self.page.inner_text("#ask"))
            self.page.click("#askYes")
            self.page.keyboard.press("Escape")
        self.assertEqual(self.page.problems, [])

    def test_essay_needs_more_than_one_keyword(self):
        for text, expected in (("我不知道，不需要測定，也不用公告、確認、點名", "0 / 20 分"), (BANK["questions"][5]["model_answer"], "20 / 20 分")):
            self.page.goto(HOME)
            self.page.click("[data-start=essay]")
            self.page.fill("#essayIn", text)
            self.page.click("#dkPri")
            self.assertEqual(self.page.inner_text(".fb-ans"), expected)

    def test_exam_flow(self):
        self.answer_first(2)
        self.page.click("[data-start=exam]")
        self.assertEqual(self.page.locator(".rail-dot.ok,.rail-dot.bad").count(), 0)
        self.page.click('[data-opt="2"]')
        self.page.click('[data-jump="5"]')
        self.page.fill("#essayIn", BANK["questions"][5]["model_answer"])
        self.page.click("#dkPri")
        self.page.click("#askYes")
        self.assertIn("33 分", self.page.inner_text(".res-score"))
        self.page.click("#resHome")
        self.assertEqual(self.metrics(), ["6", "2", "4"])

    def test_sync_code(self):
        big = {"bankId": BANK["meta"]["id"], "done": {f"q{i}-{i * 7919 % 100003}": 1 for i in range(60000)}, "wrong": ["ehs-02"], "essayScores": {}}
        self.page.evaluate("s => localStorage.setItem('oes-state-v3:tw-ehs-demo-v1', s)", json.dumps(big))
        self.page.reload()
        self.page.click("#btnData")
        self.page.click("[data-tab=sync]")
        self.page.click("#btnGenSync")
        self.wait(self.page, "document.querySelector('#syncBox').value.length > 100")
        code = self.page.input_value("#syncBox")
        other = self.open(HOME)
        other.click("#btnData")
        other.click("[data-tab=sync]")
        other.fill("#syncBox", "R1.eyJmb28iOjF9")
        other.click("#btnApplySync")
        other.wait_for_timeout(200)
        self.assertIn("無法解析", other.inner_text("#ask"))
        other.click("#askYes")
        other.fill("#syncBox", code)
        other.click("#btnApplySync")
        other.wait_for_timeout(500)
        self.assertEqual(other.locator(".metric b").nth(2).inner_text(), "1")
        self.assertEqual(self.page.problems + other.problems, [])

    def test_map_exports_valid_svg(self):
        self.page.click("#btnMap")
        svg = self.save("#mmExport", "map.svg")
        self.page.goto(svg.as_uri())
        self.assertEqual(self.page.locator("parsererror").count(), 0)
        self.assertEqual(self.page.locator("path:not([fill=none])").count(), 0)

    def test_keyboard(self):
        self.page.click("[data-start=all]")
        self.page.keyboard.press("3")
        self.page.focus("#dkQuit")
        self.page.keyboard.press("Enter")
        self.assertTrue(self.page.is_visible(".metrics"))
        self.page.focus("#btnData")
        self.page.keyboard.press("Enter")
        self.assertTrue(self.page.evaluate("document.querySelector('#modal').contains(document.activeElement)"))
        self.page.keyboard.press("Shift+Tab")
        self.page.keyboard.press("Tab")
        self.assertTrue(self.page.evaluate("document.querySelector('#modal').contains(document.activeElement)"))
        self.page.keyboard.press("Escape")
        self.assertEqual(self.page.evaluate("document.activeElement.id"), "btnData")
        self.page.click("#btnMap")
        self.page.focus("[data-open-qid=ehs-02]")
        self.page.keyboard.press("Enter")
        self.assertIn("八小時", self.page.inner_text(".q-stem"))

    def test_ai_grading_in_host(self):
        stub = """window.calls=0; window.saved=[]; window.claude={use:async n=>n==='sample'
          ?{json:async()=>{if(!window.calls++)throw {code:'rate_limited'};return {items:[true,false,true,false].map(hit=>({hit,reason:'<b>理由</b>'})),comment:'建議'}}}
          :{save:async f=>window.saved.push([f.filename,await f.data.text()])}}"""
        page = self.open(HOME, init=stub)
        page.click("[data-start=essay]")
        page.fill("#essayIn", "作答")
        page.click("#dkPri")
        page.click("#btnAi")
        self.assertIn("用量已達上限", page.inner_text(".ai-sum"))
        page.click("#btnAi")
        page.wait_for_selector(".ai-why")
        self.assertEqual(page.inner_text(".fb-ans"), "10 / 20 分")
        self.assertEqual(page.locator(".ai-why b").count(), 0)
        page.click("#btnData")
        page.click("#btnDlHtml")
        self.wait(page, "window.saved.length")
        self.assertEqual(v.validate_html(page.evaluate("window.saved[0][1]"))[0], [])
        self.assertEqual(page.problems, [])

    def test_rerender_keeps_scroll_position(self):
        page = self.open(HOME, width=390)
        page.click("[data-start=essay]")
        page.fill("#essayIn", "作答")
        page.click("#dkPri")
        page.locator("#btnModel").scroll_into_view_if_needed()
        page.evaluate("scrollBy(0, 150)")
        before = page.evaluate("scrollY")
        page.evaluate("document.querySelector('#btnModel').click()")
        page.wait_for_timeout(500)
        self.assertGreater(before, 200)
        self.assertAlmostEqual(page.evaluate("scrollY"), before, delta=2)

    def test_ai_button_absent_offline(self):
        self.page.click("[data-start=essay]")
        self.page.fill("#essayIn", "作答")
        self.page.click("#dkPri")
        self.assertEqual(self.page.locator("#btnAi").count(), 0)

    def test_primary_button_readable_on_hover(self):
        self.page.click("[data-start=all]")
        self.page.click('[data-opt="2"]')
        look = "getComputedStyle(document.querySelector('#dkPri')).backgroundColor"
        before = self.page.evaluate(look)
        self.page.hover("#dkPri")
        self.page.wait_for_timeout(300)
        self.assertEqual(self.page.evaluate(look), before)


if __name__ == "__main__":
    unittest.main()
