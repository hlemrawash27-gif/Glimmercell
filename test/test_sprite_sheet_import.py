import importlib.util
from pathlib import Path
import tempfile
import unittest
import copy
from PIL import Image,ImageSequence

SCRIPT=Path(__file__).resolve().parents[1]/'skills/glimmercell-pixel-art/scripts/import_sprite_sheet.py'
spec=importlib.util.spec_from_file_location('sheet_import',SCRIPT)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


def fixture(alpha=255):
    image=Image.new('RGBA',(12,4))
    for i in range(3):image.putpixel((i*4+1,1),(200,i*40,80,alpha))
    manifest=dict(cellSize=[4,4],columns=3,rows=1,animations=[dict(name='walk',row=0,frames=[0,1,2],durations=[80,100,120],loop=True)])
    return image,manifest


class SheetImportTest(unittest.TestCase):
    def test_png_and_apng_preserve_color_alpha_timing(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);image,manifest=fixture(128);image.save(p/'sheet.png')
            report=module.import_sheet(p/'sheet.png',manifest,p/'out')
            self.assertTrue(report['native_grid_passed'])
            self.assertFalse(report['animations'][0]['project_written'])
            for i in range(3):
                with Image.open(p/'out/walk'/f'{i:03}.png') as cut:
                    self.assertEqual(cut.tobytes(),image.crop((i*4,0,(i+1)*4,4)).tobytes())
            with Image.open(p/'out/walk/animation.png') as anim:
                self.assertEqual(anim.info['loop'],0)
                decoded=[(f.convert('RGBA').copy(),f.info['duration']) for f in ImageSequence.Iterator(anim)]
            self.assertEqual([d for _,d in decoded],[80,100,120])
            for i,(frame,_) in enumerate(decoded):self.assertEqual(frame.tobytes(),image.crop((i*4,0,(i+1)*4,4)).tobytes())

    def test_threshold_is_derived_project_only(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);image,manifest=fixture(128);image.save(p/'sheet.png')
            report=module.import_sheet(p/'sheet.png',manifest,p/'out',alpha_threshold=128)
            self.assertTrue(report['animations'][0]['project_written'])
            import json
            project=json.loads((p/'out/walk/animation.glimmercell.json').read_text())
            self.assertEqual(project['paletteLighting'],{'mode':'locked','ramps':[]})
            self.assertEqual(project['palette'],['#c80050','#c82850','#c85050'])
            with Image.open(p/'out/walk/000.png') as cut:self.assertEqual(cut.getpixel((1,1))[3],128)
            with self.assertRaises(FileExistsError):module.import_sheet(p/'sheet.png',manifest,p/'out')

    def test_size_mismatch_and_guessed_irregular_cuts_fail(self):
        image,manifest=fixture();image=image.resize((25,8))
        with self.assertRaises(ValueError):module.plan(image,manifest)
        with self.assertRaises(ValueError):module.plan(image,manifest,True)
        manifest['rects']=[[0,0,8,8],[8,0,16,8],[16,0,25,8]]
        rects,size,native=module.plan(image,manifest,True)
        self.assertEqual(size,(9,8));self.assertFalse(native)

    def test_bad_layout_and_names_fail(self):
        image,manifest=fixture()
        for case in ('overlap','outside','unsafe-name','timing'):
            bad=copy.deepcopy(manifest)
            if case=='overlap':bad['rects']=[[0,0,4,4],[3,0,8,4],[8,0,12,4]]
            if case=='outside':bad['rects']=[[0,0,4,4],[4,0,8,4],[8,0,13,4]]
            if case=='unsafe-name':bad['animations'][0]['name']='../escape'
            if case=='timing':bad['animations'][0]['durations']=[100]
            with self.subTest(case=case),self.assertRaises(ValueError):module.plan(image,bad)

    def test_white_rgba_and_empty_source_rejected_before_export(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp);_,manifest=fixture()
            for color in [(255,255,255,255),(255,255,255,200),(0,0,0,0)]:
                Image.new('RGBA',(12,4),color).save(p/'sheet.png')
                with self.assertRaises(ValueError):module.import_sheet(p/'sheet.png',manifest,p/'out')
                self.assertFalse((p/'out').exists())


if __name__=='__main__':unittest.main()
