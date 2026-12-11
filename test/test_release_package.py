from pathlib import Path
import importlib.util,json,tempfile,unittest,zipfile
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('release_package',ROOT/'scripts'/'package_release.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

class ReleasePackageTests(unittest.TestCase):
    def test_missing_pruned_art_fails_before_output_without_backup_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);gallery=root/'gallery';gallery.mkdir();out=root/'out'
            selection={'selection':'test','items':[{'source':'removed.gif','destination':'sample.gif','title':'Removed'}]}
            with self.assertRaises(FileNotFoundError):module.build_release(ROOT,gallery,selection,out)
            self.assertFalse(out.exists())

    def test_explicit_selection_only_and_duplicate_or_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);gallery=root/'gallery';gallery.mkdir()
            (gallery/'good.gif').write_bytes(b'GIF89a');(gallery/'candidate.gif').write_bytes(b'GIF89a')
            row={'source':'good.gif','destination':'good.gif','title':'Good'}
            selection={'selection':'test','items':[row]}
            module.curate_gallery(gallery,selection,root/'showcase')
            self.assertEqual(set(p.name for p in (root/'showcase').iterdir()),{'good.gif','manifest.json'})
            with self.assertRaises(ValueError):module.selected_files(gallery,{'items':[row,row]})
            with self.assertRaises(ValueError):module.selected_files(gallery,{'items':[{**row,'source':'../bad.gif'}]})

    def test_snapshot_has_runtime_skill_sources_not_history_or_study_downloads(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);gallery=root/'gallery';gallery.mkdir()
            selection=json.loads((ROOT/'scripts'/'showcase-selection.json').read_text())
            for row in selection['items']:(gallery/row['source']).write_bytes(b'GIF89a')
            # The fixture uses real source files but no real gallery or public mutations.
            result=module.build_release(ROOT,gallery,selection,root/'out')
            with zipfile.ZipFile(result['zip']) as archive:
                paths=archive.namelist()
                self.assertIn('Glimmercell/src/project.mjs',paths)
                self.assertIn('Glimmercell/skills/glimmercell-pixel-art/SKILL.md',paths)
                self.assertIn('Glimmercell/studio/fonts/ReadMe.txt',paths)
                self.assertFalse(any('/research/' in p or '/showcase/reference-' in p or '/__pycache__/' in p for p in paths))
                manifest=json.loads(archive.read('Glimmercell/release-manifest.json'))
                self.assertFalse(manifest['published'])
                self.assertIn('docs/showcase/skyward-liner.gif',manifest['files'])

if __name__=='__main__':unittest.main()
