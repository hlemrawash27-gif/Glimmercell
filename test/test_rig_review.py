import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1]/'skills/glimmercell-pixel-art/scripts'
sys.path.insert(0, str(SCRIPTS))
from review_rig import inspect_rig, write_review


def fixture():
    body, limb = [-1]*256, [-1]*256
    for y in range(5, 9):
        for x in range(6, 10): body[y*16+x] = 0
    for y in range(8, 14): limb[y*16+8] = 1
    return {'format': 'glimmercell/v1', 'name': 'Rig test', 'width': 16, 'height': 16,
            'palette': ['#b35c50', '#6ab28a'],
            'layers': [{'id': n, 'name': n, 'visible': True} for n in ('body', 'leg')],
            'frames': [{'duration': 100, 'cels': {'body': body[:], 'leg': limb[:]}} for _ in range(2)],
            'rig': {'skeleton': {
                'joints': [{'id': 'hip', 'parent': None, 'rest': [8, 8], 'layers': ['body', 'leg'], 'radius': 0},
                           {'id': 'foot', 'parent': 'hip', 'rest': [8, 13], 'layers': ['leg'], 'radius': 0}],
                'poses': [{'hip': [8, 8], 'foot': [8, 13]}, {'hip': [8, 8], 'foot': [8, 13]}],
                'contacts': [{'joint': 'foot', 'frames': [1, 2], 'tolerance': 0}]}}}


class RigReviewTest(unittest.TestCase):
    def test_clean_rig_and_no_mutation(self):
        project = fixture(); before = copy.deepcopy(project)
        self.assertEqual(inspect_rig(project)['findings'], [])
        self.assertEqual(project, before)

    def test_detects_local_gap_even_if_layers_touch_elsewhere(self):
        project = fixture()
        project['frames'][1]['cels']['leg'][8*16+8] = -1
        project['frames'][1]['cels']['leg'][6*16+6] = 1
        findings = inspect_rig(project)['findings']
        self.assertTrue(any(f['issue'] == 'missing-paint-at-joint' and f['joint'] == 'hip'
                            and f['frame'] == 2 for f in findings))

    def test_length_and_support_drift(self):
        project = fixture()
        project['rig']['skeleton']['poses'][1]['foot'] = [8, 15]
        issues = {f['issue'] for f in inspect_rig(project)['findings']}
        self.assertTrue({'bone-length', 'support-drift', 'missing-paint-at-joint'} <= issues)

    def test_in_place_walk_world_contact(self):
        project = fixture(); skeleton = project['rig']['skeleton']
        for j in skeleton['joints']: j['layers'] = []
        skeleton['poses'][1] = {'hip': [7, 8], 'foot': [7, 13]}
        skeleton['worldOffsets'] = [[0, 0], [1, 0]]
        skeleton['contacts'][0]['space'] = 'world'
        self.assertEqual(inspect_rig(project)['findings'], [])
        del skeleton['worldOffsets']
        with self.assertRaises(ValueError): inspect_rig(project)

    def test_bad_schema_rejected(self):
        for mutation in ('cycle', 'missing-pose', 'unknown-layer', 'unknown-parent', 'fractional', 'bad-length'):
            project = fixture(); skeleton = project['rig']['skeleton']
            if mutation == 'cycle': skeleton['joints'][0]['parent'] = 'foot'
            if mutation == 'missing-pose': skeleton['poses'].pop()
            if mutation == 'unknown-layer': skeleton['joints'][0]['layers'] = ['ghost']
            if mutation == 'unknown-parent': skeleton['joints'][1]['parent'] = 'ghost'
            if mutation == 'fractional': skeleton['poses'][0]['hip'] = [8.5, 8]
            if mutation == 'bad-length': skeleton['joints'][1]['minLength'] = 99
            with self.subTest(mutation=mutation), self.assertRaises(ValueError): inspect_rig(project)

    def test_cli_exports_and_protects_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp); source = path/'fixture.json'; output = path/'review'
            source.write_text(json.dumps(fixture()), encoding='utf-8')
            command = [sys.executable, str(SCRIPTS/'review_rig.py'), str(source), '--output-dir', str(output)]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            with Image.open(output/'skeleton-01.png') as image:
                self.assertEqual(image.size, (544, 153))
            self.assertEqual(json.loads((output/'rig-report.json').read_text())['findings'], [])
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(command+['--force'], capture_output=True).returncode, 0)


if __name__ == '__main__':
    unittest.main()
