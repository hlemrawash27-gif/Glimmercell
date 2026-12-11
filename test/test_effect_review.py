import copy
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/glimmercell-pixel-art/scripts'))
from review_effects import inspect_effect, write_effect_review


class EffectReviewTests(unittest.TestCase):
    def project(self):
        return {'name':'test impact','width':3,'height':3,'palette':['#ff6a1a'],
            'layers':[{'id':key,'name':key,'visible':True} for key in ['flash','smoke']],
            'frames':[{'duration':duration,'cels':{'flash':[-1]*9,'smoke':[-1]*9}} for duration in [40,40,80,160]],
            'rig':{'loop':False,'effectTimeline':{'endState':'empty','tracks':[
                {'layer':'flash','activeFrames':[2]},{'layer':'smoke','activeFrames':[3]}],
                'events':[{'name':'contact','frame':2,'origin':[1,1],'layers':['flash'],'radius':0}]}}}

    def valid(self):
        p=self.project(); p['frames'][1]['cels']['flash'][4]=0; p['frames'][2]['cels']['smoke'][1]=0; return p

    def test_independent_lifetimes_and_event_time_are_measured_without_editing(self):
        p=self.valid(); original=copy.deepcopy(p); report=inspect_effect(p)
        self.assertTrue(report['passed']); self.assertEqual(report['events'][0]['start_ms'],40)
        self.assertEqual(report['tracks'][1]['actual_active_frames'],[3]); self.assertEqual(p,original)

    def test_catches_early_flash_missing_phase_origin_and_stale_ending(self):
        p=self.valid(); p['frames'][0]['cels']['flash'][4]=0; p['frames'][1]['cels']['flash']=[-1]*9
        p['frames'][-1]['cels']['smoke'][0]=0
        issues={f['issue'] for f in inspect_effect(p)['findings']}
        self.assertTrue({'unexpected-activity','missing-activity','missing-event-origin-paint','nonempty-ending'}<=issues)

    def test_residue_and_loop_are_explicit_and_not_forced_to_empty(self):
        p=self.valid(); plan=p['rig']['effectTimeline']; plan['endState']='residue'; plan['residueLayers']=['smoke']
        plan['tracks'][1]['activeFrames']=[3,4]; p['frames'][3]['cels']['smoke'][1]=0
        self.assertTrue(inspect_effect(p)['passed'])
        plan['endState']='loop'; p['rig']['loop']=True
        self.assertTrue(inspect_effect(p)['passed'])

    def test_contact_binding_rejects_an_early_flash_even_if_frame_list_is_wrong(self):
        p=self.valid(); p['rig']['effectTimeline']['tracks'][0].update(startEvent='contact',activeFrames=[1,2])
        p['frames'][0]['cels']['flash'][4]=0
        self.assertIn('event-onset-mismatch',{f['issue'] for f in inspect_effect(p)['findings']})

    def test_invalid_plan_references_fail(self):
        for mutation in [lambda p:p['rig']['effectTimeline']['tracks'][0].update(activeFrames=[0]),
                         lambda p:p['rig']['effectTimeline']['tracks'][0].update(activeFrames=[2,2]),
                         lambda p:p['rig']['effectTimeline']['tracks'][0].update(layer='missing'),
                         lambda p:p['rig']['effectTimeline']['events'][0].update(origin=[4,1]),
                         lambda p:p['rig']['effectTimeline'].update(endState='residue',residueLayers=[])]:
            p=self.valid(); mutation(p)
            with self.assertRaises(ValueError): inspect_effect(p)

    def test_output_protection_and_hidden_track_findings(self):
        p=self.valid(); p['layers'][0]['visible']=False
        self.assertIn('hidden-effect-track',{f['issue'] for f in inspect_effect(p)['findings']})
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)/'review'; write_effect_review(p,out)
            self.assertTrue((out/'effect-timing.png').is_file())
            with self.assertRaises(FileExistsError): write_effect_review(p,out)


if __name__=='__main__': unittest.main()
