"""Exact export color checks, including later animation frames and hidden cels."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/glimmercell-pixel-art/scripts'))
import check_palette as checker


class PaletteCheckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.lock = self.root / 'palette.json'
        self.lock.write_text('["#FF6A1A", "#3b120c"]')

    def run_cli(self, *files):
        with contextlib.redirect_stdout(io.StringIO()):
            return checker.main(['--palette', str(self.lock), *map(str, files)])

    def test_transparent_rgb_ignored_and_hex_case_normalized(self):
        path = self.root / 'sprite.png'
        im = Image.new('RGBA', (2, 1))
        im.putdata([(255, 106, 26, 255), (123, 124, 125, 0)])
        im.save(path)
        self.assertEqual(self.run_cli(path), 0)

    def test_one_channel_drift_fails_and_reports_exact_coordinate(self):
        path = self.root / 'sprite.png'
        im = Image.new('RGBA', (2, 1), '#ff6a1a')
        im.putpixel((1, 0), (255, 106, 27, 255))
        im.save(path)
        before = path.read_bytes()
        result = checker.check_image(path, checker.load_lock(self.lock))
        self.assertFalse(result['passed'])
        self.assertEqual(result['frames'][0]['off_palette_colors'], {'#ff6a1b': 1})
        self.assertEqual(result['frames'][0]['samples'][0]['x'], 1)
        self.assertEqual(self.run_cli(path), 1)
        self.assertEqual(path.read_bytes(), before)

    def test_checks_later_gif_and_apng_frames(self):
        a = Image.new('RGBA', (2, 2), '#ff6a1a')
        b = Image.new('RGBA', (2, 2), '#ffffff')
        for extension in ('gif', 'png'):
            with self.subTest(extension=extension):
                path = self.root / f'anim.{extension}'
                a.save(path, save_all=True, append_images=[b], duration=80, loop=0)
                result = checker.check_image(path, checker.load_lock(self.lock))
                self.assertEqual(len(result['frames']), 2)
                self.assertEqual(result['frames'][0]['off_palette_pixels'], 0)
                self.assertEqual(result['frames'][1]['off_palette_pixels'], 4)
                self.assertEqual(self.run_cli(path), 1)

    def test_partial_alpha_rgb_is_still_checked(self):
        path = self.root / 'partial.png'
        Image.new('RGBA', (1, 1), (1, 2, 3, 1)).save(path)
        result = checker.check_image(path, checker.load_lock(self.lock))
        self.assertFalse(result['passed'])
        self.assertEqual(result['frames'][0]['partial_alpha_pixels'], 1)

    def test_hidden_layer_and_unused_palette_drift(self):
        path = self.root / 'sprite.glimmercell.json'
        project = {'format': 'glimmercell/v1', 'width': 1, 'height': 1,
                   'palette': ['#ff6a1a', '#abcdef'],
                   'layers': [{'id': 'hidden', 'name': 'hidden', 'visible': False}],
                   'frames': [{'duration': 80, 'cels': {'hidden': [1]}}]}
        path.write_text(json.dumps(project))
        result = checker.check_project(path, checker.load_lock(self.lock))
        self.assertEqual(result['findings'][0]['layer'], 'hidden')
        self.assertEqual(self.run_cli(path), 1)
        project['frames'][0]['cels']['hidden'] = [-1]
        path.write_text(json.dumps(project))
        result = checker.check_project(path, checker.load_lock(self.lock))
        self.assertEqual(result['findings'], [])
        self.assertFalse(result['passed'])

    def test_invalid_input_and_output_collision_exit_two(self):
        path = self.root / 'bad.png'
        path.write_bytes(b'not a PNG')
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                self.run_cli(path)
            self.assertEqual(error.exception.code, 2)
            before = self.lock.read_bytes()
            with self.assertRaises(SystemExit) as error:
                checker.main(['--palette', str(self.lock), str(path), '--report', str(self.lock)])
            self.assertEqual(error.exception.code, 2)
            self.assertEqual(self.lock.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
