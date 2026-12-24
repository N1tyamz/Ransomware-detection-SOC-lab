import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulator"))
import ransim


class RansimTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.box = Path(self.tmp.name) / "box"

    def tearDown(self):
        self.tmp.cleanup()

    def test_attack_and_restore(self):
        ransim.setup(self.box, 5)
        before = (self.box / "invoice_001.txt").read_bytes()
        (self.box / "mine.txt").write_text("keep")
        self.assertEqual(ransim.attack(self.box, 0), 5)
        self.assertTrue((self.box / ("invoice_001.txt" + ransim.EXT)).exists())
        self.assertEqual((self.box / "mine.txt").read_text(), "keep")
        self.assertEqual(ransim.restore(self.box), 5)
        self.assertEqual((self.box / "invoice_001.txt").read_bytes(), before)

    def test_refuses_foreign_folder(self):
        self.box.mkdir()
        (self.box / "real.docx").write_text("x")
        with self.assertRaises(SystemExit):
            ransim.setup(self.box, 5)


if __name__ == "__main__":
    unittest.main()
