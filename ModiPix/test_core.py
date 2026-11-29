import os
import tempfile
import unittest

from PIL import Image

from core import clamp_rect, compute_cover_size, initial_rect, prepare_for_save


class CoverSizeTests(unittest.TestCase):
    def test_image_paysage(self):
        self.assertEqual(compute_cover_size(1000, 500, 300, 300), (600, 300))

    def test_image_portrait(self):
        self.assertEqual(compute_cover_size(500, 1000, 300, 300), (300, 600))

    def test_agrandissement(self):
        self.assertEqual(compute_cover_size(100, 50, 400, 400), (800, 400))

    def test_couvre_la_cible_en_gardant_les_proportions(self):
        cas = [((1920, 1080), (1080, 1080)), ((333, 777), (200, 100)), ((800, 600), (1024, 768))]
        for (iw, ih), (tw, th) in cas:
            w, h = compute_cover_size(iw, ih, tw, th)
            self.assertGreaterEqual(w, tw)
            self.assertGreaterEqual(h, th)
            ratio = iw / ih
            self.assertAlmostEqual(w / h, ratio, delta=ratio * 0.01 + 1e-9)

    def test_dimensions_invalides(self):
        for args in [(0, 100, 10, 10), (100, 0, 10, 10), (100, 100, 0, 10), (100, 100, 10, -5)]:
            with self.assertRaises(ValueError):
                compute_cover_size(*args)

    def test_trop_grande(self):
        with self.assertRaises(ValueError):
            compute_cover_size(10000, 10000, 20000, 20000)


class RectTests(unittest.TestCase):
    def test_cadre_initial_centre(self):
        self.assertEqual(initial_rect(600, 300, 300, 300), (150, 0, 300, 300))

    def test_clamp_bords(self):
        self.assertEqual(clamp_rect(-10, -5, 100, 100, 200, 200), (0, 0, 100, 100))
        self.assertEqual(clamp_rect(150, 150, 100, 100, 200, 200), (100, 100, 100, 100))

    def test_clamp_cadre_plus_grand_que_l_image(self):
        self.assertEqual(clamp_rect(0, 0, 500, 500, 200, 200), (0, 0, 200, 200))


class SaveTests(unittest.TestCase):
    def test_recadrage_exact_png(self):
        img = Image.new("RGB", (600, 300), (200, 30, 30))
        x, y, w, h = initial_rect(600, 300, 300, 300)
        cropped = img.crop((x, y, x + w, y + h))
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sortie.png")
            prepare_for_save(cropped, "PNG").save(path)
            with Image.open(path) as saved:
                self.assertEqual(saved.size, (300, 300))
                self.assertEqual(saved.format, "PNG")

    def test_rgba_vers_jpeg(self):
        img = Image.new("RGBA", (100, 100), (255, 0, 0, 128))
        out = prepare_for_save(img, "JPEG")
        self.assertEqual(out.mode, "RGB")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sortie.jpg")
            out.save(path, quality=95)
            with Image.open(path) as saved:
                self.assertEqual(saved.format, "JPEG")
                self.assertEqual(saved.size, (100, 100))

    def test_rgb_jpeg_direct(self):
        img = Image.new("RGB", (50, 40), (10, 20, 30))
        self.assertIs(prepare_for_save(img, "JPEG"), img)


if __name__ == "__main__":
    unittest.main()
