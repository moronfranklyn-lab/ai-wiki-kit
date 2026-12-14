import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from recall import ROOT, lookup, FAIL


class RecallTests(unittest.TestCase):
    def test_demo(self):
        text = lookup("月报导出失败", demo=True)
        self.assertIn(FAIL, text)
        self.assertEqual(text.count("导出复盘.md"), 1)
        self.assertNotIn("deprecated", text)

    def test_outside_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "private").mkdir()
            cards = [dict(status="working", keywords=["导出"], source=p)
                     for p in (str(ROOT / "README.md"), "missing.md")]
            (root / "private/cards.json").write_text(json.dumps(cards))
            self.assertNotIn("候选资料", lookup("导出", root))

    def test_hook_scope(self):
        for cwd in (ROOT, ROOT.parent):
            data = dict(cwd=str(cwd), hook_event_name="UserPromptSubmit", prompt="失败 SAMPLE")
            out = subprocess.check_output([sys.executable, str(ROOT / "scripts/recall.py"), "--hook"],
                                          input=json.dumps(data), text=True)
            self.assertEqual(bool(out), cwd == ROOT)
            self.assertNotIn("SAMPLE", out)


if __name__ == "__main__":
    unittest.main()
