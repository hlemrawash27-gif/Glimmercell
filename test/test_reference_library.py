from pathlib import Path
from PIL import Image
import hashlib,importlib.util,json,sys,tempfile,unittest
SCRIPTS=Path(__file__).resolve().parents[1]/'skills'/'glimmercell-pixel-art'/'scripts'
sys.path.insert(0,str(SCRIPTS))
import study_reference as tool

class ReferenceLibraryTests(unittest.TestCase):
    def test_bundled_frames_keep_verified_size_hashes_and_separate_cc0_provenance(self):
        catalog=json.loads((tool.LIBRARY/'catalog.json').read_text())
        count=0
        for study in catalog['studies']:
            _,record,source,images=tool.load_study(tool.LIBRARY,study['id'])
            self.assertEqual(source['license'],'CC0-1.0')
            for im in images:self.assertEqual(im.size,(16,16));self.assertEqual(tool.measure(im)['partialAlphaPixels'],0)
            count+=len(images)
        self.assertEqual(count,40)

    def test_measure_reports_exact_spans_and_diagonal_cluster_difference(self):
        im=Image.new('RGBA',(3,3));red=(255,0,0,255)
        for xy in [(0,0),(1,0),(2,1)]:im.putpixel(xy,red)
        report=tool.measure(im)
        self.assertEqual(report['boundsXYXY'],[0,0,3,2]);self.assertEqual(report['occupiedPixels'],3)
        self.assertEqual(report['rows'][0]['opaque_spans_inclusive'],[[0,1]])
        self.assertEqual(report['sameColor4Connected']['components'],2)
        self.assertEqual(report['sameColor8Connected']['components'],1)

    def test_offline_review_preserves_source_and_protects_existing_outputs(self):
        _,study,_,images=tool.load_study(tool.LIBRARY,'db32-potion')
        path=tool.LIBRARY/study['frames'][0]['file'];before=path.read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'review';report=tool.write_study(tool.LIBRARY,'db32-potion',out,zoom=4)
            self.assertEqual(report['frames'][0]['occupiedPixels'],112)
            self.assertIn('data:image/png;base64,',(out/'preview.html').read_text())
            with self.assertRaises(FileExistsError):tool.write_study(tool.LIBRARY,'db32-potion',out)
            with self.assertRaises(ValueError):tool.write_study(tool.LIBRARY,'db32-potion',tool.LIBRARY/'bad-output')
        self.assertEqual(path.read_bytes(),before)

if __name__=='__main__':unittest.main()
