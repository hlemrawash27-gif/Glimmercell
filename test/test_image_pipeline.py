import importlib.util
import json
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'skills' / 'glimmercell-pixel-art' / 'scripts'


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


converter = load_script('convert_generated')
reviewer = load_script('review_animation')


class ImagePipelineTest(unittest.TestCase):
    def test_magenta_background_becomes_transparent_editable_draft(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = Image.new('RGB', (96, 96), '#ff00ff')
            draw = ImageDraw.Draw(source)
            draw.polygon([(29, 15), (66, 15), (73, 79), (21, 79)], fill='#315c83')
            draw.rectangle((34, 25, 60, 31), fill='#f0cb79')
            input_path = base / 'concept.png'
            source.save(input_path)
            out = base / 'draft'
            converter.convert(Namespace(input=input_path, output_dir=out, name='Test figure',
                                        size=(32, 32), colors=8, background='magenta',
                                        bg_tolerance=48, padding=2, cleanup='auto',
                                        outline_color=None, force=False))
            art = Image.open(out / 'pixel.png').convert('RGBA')
            project = json.loads((out / 'pixel.glimmercell.json').read_text(encoding='utf-8'))
            self.assertEqual(art.size, (32, 32))
            self.assertEqual(art.getpixel((0, 0))[3], 0)
            self.assertEqual(len(project['frames'][0]['cels']['generated-draft']), 32*32)
            self.assertLessEqual(len(project['palette']), 8)
            self.assertEqual(project['paletteLighting'], {'mode': 'locked', 'ramps': []})
            reconstructed = reviewer.render_frame(project, project['frames'][0])[0]
            background = Image.new('RGBA', art.size, '#142638')
            self.assertEqual(Image.alpha_composite(background, reconstructed).tobytes(),
                             Image.alpha_composite(background, art).tobytes())
            self.assertGreater(sum(index >= 0 for index in project['frames'][0]['cels']['generated-draft']), 100)

    def test_review_flags_head_jump_and_stalled_frame(self):
        project = {
            'name': 'Jump test', 'width': 40, 'height': 40,
            'palette': ['#334455'],
            'layers': [{'id': 'body', 'name': 'Body', 'visible': True},
                       {'id': 'head', 'name': 'Head', 'visible': True}],
            'frames': []
        }
        for head_x in (12, 29, 29):
            body = [-1] * 1600
            head = [-1] * 1600
            for y in range(19, 26):
                for x in range(13, 20): body[y*40+x] = 0
            for y in range(11, 16):
                for x in range(head_x, head_x+4): head[y*40+x] = 0
            project['frames'].append({'duration': 100, 'cels': {'body': body, 'head': head}})
        rendered = [reviewer.render_frame(project, frame) for frame in project['frames']]
        report = reviewer.compare(project, [item[0] for item in rendered],
                                  [item[2] for item in rendered], project['layers'][1], project['layers'][0])
        self.assertTrue(any('moves the head' in warning for warning in report['warnings']))
        self.assertTrue(any('identical' in warning for warning in report['warnings']))

    def test_small_sprite_review_locates_strays_and_declared_joint_gaps(self):
        def cel(points):
            result = [-1] * 64
            for x, y, color in points:
                result[y*8+x] = color
            return result

        body = cel([(2, 3, 0), (3, 3, 0), (2, 4, 0), (3, 4, 0)])
        first_head = cel([(2, 1, 1)])
        second_head = cel([(2, 0, 1)])
        stray = cel([(7, 7, 2)])
        project = {
            'format': 'glimmercell/v1', 'name': 'Tiny review', 'width': 8, 'height': 8,
            'palette': ['#445566', '#445566', '#465768', '#ff0000'],
            'layers': [{'id': 'body', 'name': 'Body', 'visible': True},
                       {'id': 'head', 'name': 'Head', 'visible': True},
                       {'id': 'spark', 'name': 'Spark', 'visible': True}],
            'frames': [{'duration': 100, 'cels': {'body': body, 'head': first_head, 'spark': stray}},
                       {'duration': 100, 'cels': {'body': body, 'head': second_head, 'spark': stray}}],
            'rig': {'loop': False, 'attachments': [{'parent': 'body', 'child': 'head', 'maxGap': 0}]}
        }
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / 'tiny.glimmercell.json'
            source.write_text(json.dumps(project), encoding='utf-8')
            out = base / 'review'
            reviewer.review(Namespace(project=source, output_dir=out, zoom=6, columns=2,
                                      grid=False, head_layer=None, body_layer=None, force=False))
            report = json.loads((out / 'motion-report.json').read_text(encoding='utf-8'))
            quality = report['pixel_quality']
            self.assertIn([7, 7], quality['frames'][0]['isolated_opaque'])
            self.assertEqual(quality['palette']['duplicate_used_indices'], [[0, 1]])
            self.assertEqual(quality['palette']['unused_indices'], [3])
            self.assertEqual(len(quality['attachments']), 2)
            self.assertFalse(any(item['loop_seam'] for item in quality['transitions']))
            self.assertTrue((out / 'silhouette-native-01.png').is_file())
            with Image.open(out / 'playback-native.gif') as playback:
                self.assertNotIn('loop', playback.info)


if __name__ == '__main__':
    unittest.main()
