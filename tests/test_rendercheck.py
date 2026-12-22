import shutil
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from rendercheck import scan, report, main

class RenderCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
    def tearDown(self):
        self.tmp.cleanup()
    def image(self, name, color=(30,40,50,255), size=(20,30)):
        img = Image.new("RGBA", size, color)
        img.save(self.root / name)
    def test_valid(self):
        self.image("a.png")
        self.assertEqual(scan(self.root,20,30)[0]["issues"], [])
    def test_transparency(self):
        image=Image.new("RGBA",(20,30),(0,0,0,0))
        image.putpixel((5,5),(1,2,3,255))
        image.save(self.root/"ok.png")
        self.assertEqual(scan(self.root,transparent=True)[0]["alpha"], "transparent")
    def test_opaque(self):
        self.image("a.png")
        self.assertIn("no usable transparency",scan(self.root,transparent=True)[0]["issues"])
    def test_empty(self):
        self.image("a.png",(0,0,0,0))
        self.assertIn("fully transparent image",scan(self.root)[0]["issues"])
    def test_dimensions(self):
        self.image("a.png")
        self.assertEqual(len(scan(self.root,15,15)[0]["issues"]),2)
    def test_duplicate(self):
        self.image("a.png")
        shutil.copyfile(self.root/"a.png", self.root/"b.png")
        self.assertIn("duplicate",scan(self.root)[1]["issues"][0])
    def test_corrupt(self):
        (self.root/"bad.png").write_bytes(b"not a png")
        self.assertIn("unable to decode",scan(self.root)[0]["issues"][0])
    def test_csv_no_overwrite(self):
        self.image("a.png")
        dest=self.root/"result.csv"
        report(scan(self.root),dest)
        self.assertTrue(dest.exists())
        with self.assertRaises(FileExistsError):
            report(scan(self.root),dest)
    def test_exit_code(self):
        self.image("a.png")
        self.assertEqual(main([str(self.root),"--width","20"]),0)
        self.assertEqual(main([str(self.root),"--width","21"]),1)

if __name__ == "__main__":
    unittest.main()
