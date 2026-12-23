import unittest
from pathlib import Path
from app import read_gel, compare, measure, Image


class GelTests(unittest.TestCase):
    def test_sample(self):
        gel = read_gel(Path("sample.tif").read_bytes())
        self.assertEqual(compare(gel,60,65,120,40,300,65), [160000,224000,40])

    def test_blank(self):
        self.assertIsNone(compare(Image.new("L",(40,40)),0,5,10,10,20,5)[2])

    def test_edge(self):
        with self.assertRaises(ValueError):
            measure(Image.new("L",(40,40)),0,0,10,10)

    def test_different_backgrounds(self):
        gel = Image.new("L",(40,40),200)
        gel.paste(150,(20,0,40,40))
        gel.paste(120,(0,5,10,15))
        gel.paste(110,(20,5,30,15))
        self.assertEqual(compare(gel,0,5,10,10,20,5)[2], -50)


class NormalizationTests(unittest.TestCase):
    def test_lanes(self):
        from app import normalize
        image = read_gel(Path("lanes.tif").read_bytes())
        boxes = [(x-50,y-18,100,36) for x in (100,300,500) for y in (80,180)]
        rows = normalize(image, boxes)
        self.assertEqual([row[3] for row in rows], [1,1.5,0.5])
        with self.assertRaises(ValueError):
            normalize(image, boxes[:-1])
        with self.assertRaises(ValueError):
            normalize(image, [boxes[0], (50,110,100,30)])
