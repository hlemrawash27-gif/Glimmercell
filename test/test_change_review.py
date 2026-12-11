import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/glimmercell-pixel-art/scripts'
sys.path.insert(0, str(SCRIPTS))
from review_changes import change_map, cluster_summary, exposure_timeline, transitions, write_change_review


class ChangeReviewTests(unittest.TestCase):
    palette = ['#ff0000', '#0000ff', '#FF0000']

    def project(self):
        return {'name': 'test', 'width': 2, 'height': 2, 'palette': self.palette,
                'layers': [{'id': 'body', 'name': 'Body', 'visible': False}],
                'frames': [{'duration': 80, 'cels': {'body': [0, -1, 1, 0]}},
                           {'duration': 160, 'cels': {'body': [-1, 0, 0, 2]}}], 'rig': {'loop': True}}

    def test_pixel_categories_separate_recolor_and_same_rgb_reindex(self):
        image, report = change_map([0, -1, 1, 0], [-1, 0, 0, 2], self.palette, 2, 2)
        self.assertEqual(report['counts'], {'added': 1, 'removed': 1, 'recolored': 1, 'reindexed': 1})
        self.assertEqual(report['samples']['removed'], [[0, 0]])
        self.assertEqual(image.getpixel((1, 0)), (41, 229, 106, 255))

    def test_diagonal_contact_differs_from_edge_contact(self):
        cel = [0, -1, -1, 2]
        four = cluster_summary(cel, self.palette, 2, 2, 4)
        eight = cluster_summary(cel, self.palette, 2, 2, 8)
        self.assertEqual(four['components'], 2)
        self.assertEqual(eight['components'], 1)
        self.assertEqual(eight['by_color']['#ff0000']['largest'], 2)

    def test_one_shot_has_no_seam_and_exact_exposure_boundaries(self):
        p = self.project()
        self.assertEqual(transitions(p), [(0, 1, False), (1, 0, True)])
        p['rig']['loop'] = False
        self.assertEqual(transitions(p), [(0, 1, False)])
        self.assertEqual(exposure_timeline(p)['frames'][1], {'frame': 2, 'start_ms': 80, 'duration_ms': 160, 'end_ms': 240})

    def test_hidden_layer_review_is_read_only_and_protects_existing_output(self):
        p = self.project(); original = copy.deepcopy(p)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / 'changes'
            report = write_change_review(p, out, ['Body'], components=True)
            self.assertFalse(report['layers'][0]['visible'])
            self.assertTrue((out / 'timing.png').is_file())
            self.assertTrue((out / report['layers'][0]['pages'][0]).is_file())
            self.assertEqual(json.loads((out / 'change-report.json').read_text())['layers'][0]['transitions'][0]['changed_cells'], 4)
            with self.assertRaises(FileExistsError): write_change_review(p, out)
            with self.assertRaises(ValueError): write_change_review(p, out, ['missing'], force=True)
        self.assertEqual(p, original)

    def test_single_frame_has_clusters_and_timing_without_fake_transition(self):
        p = self.project(); p['frames'] = p['frames'][:1]
        with tempfile.TemporaryDirectory() as folder:
            report = write_change_review(p, Path(folder) / 'review', components=True)
            self.assertEqual(report['layers'][0]['transitions'], [])
            self.assertEqual(report['layers'][0]['pages'], [])
            self.assertEqual(len(report['layers'][0]['clusters']), 1)


if __name__ == '__main__': unittest.main()
