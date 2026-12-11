import importlib.util
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/glimmercell-pixel-art/scripts'))
from review_rig import inspect_rig
from review_changes import cluster_summary

spec = importlib.util.spec_from_file_location('motion_studies', ROOT / 'skills/glimmercell-pixel-art/examples/motion-craft/build_studies.py')
study = importlib.util.module_from_spec(spec); spec.loader.exec_module(study)


class MotionStudyTests(unittest.TestCase):
    def sequence(self, running):
        frames, poses, phases = [], [], []
        for i, pose in enumerate(study.RUN if running else study.WALK):
            parts, joints, phase = study.courier_pose(pose, i, running)
            frames.append(parts); poses.append(joints); phases.append(phase)
        return frames, poses, phases

    def test_guide_points_bind_to_paint_and_stance_is_fixed_in_world_space(self):
        for running in (False, True):
            frames, poses, phases = self.sequence(running)
            project = study.make_project('study', study.COURIER, [[0,1,2],[3,4,5],[6,7,8],[9]],
                frames, [80 if running else 110]*8, study.courier_rig(poses, phases, running))
            self.assertEqual(inspect_rig(project)['findings'], [])

    def test_walk_keeps_support_while_run_has_authored_flight_and_different_shapes(self):
        walk, _, _ = self.sequence(False); run, _, _ = self.sequence(True)
        ground = lambda parts: any(parts[key].getchannel('A').getbbox()[3]-1 == 22 for key in ('near_leg','far_leg'))
        self.assertTrue(all(ground(parts) for parts in walk))
        self.assertFalse(ground(run[3])); self.assertFalse(ground(run[7]))
        self.assertTrue(ground(run[0])); self.assertTrue(ground(run[4]))
        self.assertTrue(all(study.composite(a).tobytes() != study.composite(b).tobytes() for a,b in zip(walk,run)))

    def test_cape_stays_connected_and_pinned_while_motion_phase_travels(self):
        frames = [study.cape_pose(i) for i in range(12)]
        clasp = frames[0][0]['clasp'].tobytes()
        centers = {row: [] for row in (10,18,26)}
        for parts, bounds in frames:
            self.assertEqual(parts['clasp'].tobytes(), clasp)
            for point in ((24,6),(25,6)): self.assertEqual(study.composite(parts).getpixel(point), (255,220,145,255))
            raw = parts['cloth'].getchannel('A').tobytes()
            summary = cluster_summary([0 if a else -1 for a in raw], ['#ffffff'], 32, 32, 4)
            self.assertEqual(summary['components'], 1)
            for y,left,right in bounds:
                if y in centers: centers[y].append((left+right)/2)
        peaks = [max(range(12), key=lambda i: values[i]) for values in centers.values()]
        self.assertEqual(len(set(peaks)), 3)
        self.assertEqual(study.composite(study.cape_pose(0)[0]).tobytes(), study.composite(study.cape_pose(12)[0]).tobytes())


if __name__ == '__main__': unittest.main()
