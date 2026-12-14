import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from upgrade import NAME, upgrade, KIT


class TestUpgrade(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "旧库 A"
        self.root.mkdir()
        self.agent = self.root / "AGENTS.md"
        self.folder = self.root / NAME
        self.agent.write_bytes(b"# local\r\n")
        self.out = contextlib.redirect_stdout(io.StringIO())
        self.out.__enter__()
        self.addCleanup(self.out.__exit__, None, None, None)

    def test_cycle(self):
        note = self.root / '记录.md'
        note.write_bytes(b'test')
        upgrade(self.root)
        self.assertEqual(len(list(self.root.iterdir())), 2)
        backup = upgrade(self.root, 'apply')
        installed = self.agent.read_bytes()
        self.assertTrue(installed.startswith(b"# local\r\n"))
        cards = self.folder / 'cards.json'
        cards.write_text('[{"source":"记录.md","keywords":["演示"],"status":"working"}]',encoding='utf8')
        for action in ['check', 'apply']:
            upgrade(self.root, action)
        self.assertEqual(installed, self.agent.read_bytes())
        self.assertIn('记录.md',subprocess.check_output([sys.executable,str(self.folder/'recall.py'),'演示'],text=True))
        upgrade(self.root,'rollback',backup)
        self.assertEqual(note.read_bytes(),b'test')
        self.assertEqual(self.agent.read_bytes(),b"# local\r\n")
        self.assertTrue((backup / NAME / "cards.json").exists())

    def test_no_rules(self):
        self.agent.unlink()
        backup = upgrade(self.root,'apply')
        upgrade(self.root,'rollback',backup)
        self.assertFalse(self.agent.exists())

    def test_preserve_new_rules(self):
        backup = upgrade(self.root,'apply')
        with self.agent.open('ab') as f:
            f.write(b'changed')
        with self.assertRaises(ValueError):
            upgrade(self.root,'rollback',backup)
        self.assertTrue(self.agent.read_bytes().endswith(b'changed'))

    def test_changed_backup(self):
        backup = upgrade(self.root,'apply')
        (backup / "AGENTS.before").write_bytes(b'altered')
        with self.assertRaises(ValueError):
            upgrade(self.root,'rollback',backup)

    def test_collision(self):
        self.folder.mkdir()
        with self.assertRaises(ValueError):
            upgrade(self.root,'apply')
        self.assertEqual(self.agent.read_bytes(),b"# local\r\n")


if __name__ == '__main__':
    unittest.main()
