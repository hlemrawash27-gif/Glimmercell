import importlib.util
from pathlib import Path
import tempfile
import unittest

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1]/'skills/glimmercell-pixel-art/scripts/validate_native_concept.py'
spec = importlib.util.spec_from_file_location('native_contract', SCRIPT)
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)


class NativeGenerationTest(unittest.TestCase):
    def test_converted_candidate_cannot_hide_wrong_raw_size(self):
        with tempfile.TemporaryDirectory() as temp:
            raw, candidate = Path(temp)/'raw.png', Path(temp)/'candidate.png'
            Image.new('RGBA', (1024, 1024), '#c56742').save(raw)
            Image.new('RGBA', (64, 64), '#c56742').save(candidate)
            self.assertTrue(native.inspect(candidate, (64, 64), 24)['valid'])
            report = native.inspect(candidate, (64, 64), 24, raw, True)
            self.assertFalse(report['valid'])
            self.assertEqual(report['raw_size'], [1024, 1024])
            self.assertEqual(report['size'], [64, 64])

    def test_strict_requires_raw_and_accepts_native_raw(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp)/'raw.png'
            Image.new('RGBA', (64, 64), '#c56742').save(raw)
            self.assertFalse(native.inspect(raw, (64, 64), 24, require_native_generation=True)['valid'])
            self.assertTrue(native.inspect(raw, (64, 64), 24, raw, True)['valid'])


if __name__ == '__main__':
    unittest.main()
