"""Offline checks for the Unity Web export and single-page packager."""
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from offline import bundle
from pages import PROJECT, publication_settings, stage, stage_gallery, loading_screen


class WebExport(unittest.TestCase):
    def test_settings(self):
        original=(PROJECT/'ProjectSettings/ProjectSettings.asset').read_text()
        out=publication_settings(original)
        self.assertEqual(out,publication_settings(out))
        for key,expected in [('webGLDecompressionFallback',1),('webGLNameFilesAsHashes',1),
                             ('webGLCompressionFormat',0)]:
            self.assertIn(f'  {key}: {expected}\n',out)
            for bad in (original.replace(key,'gone'),original+'\n  '+key+': 0\n'):
                with self.assertRaisesRegex(ValueError,key):
                    publication_settings(bad)

    def test_loading_screen(self):
        template=(PROJECT/'Assets/WebGLTemplates/Frunze/index.html').read_text()
        with TemporaryDirectory() as tmp:
            page=loading_screen(template,Path(tmp))
        self.assertEqual(page.count('id="recovery"'),1)
        self.assertIn('releases/latest',page)
        self.assertIn('lang="ru"', page)
        self.assertIn('>Фрунзе</h1>', page)
        self.assertIn('Загрузка прервалась', page)
        self.assertIn('windows|', page)
        outings = (PROJECT / 'Assets/Frunze/World/Outings.cs').read_text()
        slugs = re.findall(r'At\("([a-z0-9]+)",', outings)
        self.assertEqual(len(set(slugs)), 10)
        for slug in slugs:
            self.assertIn('|' + slug + '|', page)
        self.assertIn('dawn|morning|day|sunset|night', page)
        self.assertIn('>Повторить</button>', page)
        self.assertIn('document.getElementById("recovery").hidden=false;',page)
        self.assertNotIn(r'\n  launch.classList',page)
        self.assertIn('url("vista.webp")',page)

    def test_gallery_requires_matching_pairs(self):
        with TemporaryDirectory() as tmp,patch('pages.ROOT', Path(tmp)):
            gallery=Path(tmp)/'tools/architecture/review'
            gallery.mkdir(parents=True)
            out=Path(tmp)/'public'
            out.mkdir()
            (gallery/'poses.csv').write_text('key,east,north\ncorner,1,2\n')
            (gallery/'views.js').write_text(" ['street','title','caption']")
            with self.assertRaisesRegex(ValueError,'must match'):
                stage_gallery(out)
            (gallery/'views.js').write_text(' ["corner","title","caption"]')
            (gallery/'index.html').write_text('https://frunze.pukhanov.ru/#view=')
            (gallery/'corner-after.jpg').write_bytes(b'sample')
            with self.assertRaisesRegex(ValueError,'corner-before.jpg'):
                stage_gallery(out)

    def test_player(self):
        with TemporaryDirectory() as work:
            root=Path(work)
            source=root/'Unity'
            (source/'Build').mkdir(parents=True)
            files={}
            for index,suffix in enumerate(('loader.js','framework.js.unityweb','data.unityweb','wasm.unityweb')):
                files[suffix]='Build/'+str(index)*32+'.'+suffix
                (source/files[suffix]).write_bytes(b'placeholder')
            page=('<head><style></style></head><footer></footer>\n'
                  f'<script src="{files["loader.js"]}"></script>\n'
                  '<script>if(location.protocol==="file:")error()\nelse if(true)fail()\nelse createUnityInstance(canvas,'
                  f'{{dataUrl: "{files["data.unityweb"]}",codeUrl: "{files["wasm.unityweb"]}",'
                  f'frameworkUrl: "{files["framework.js.unityweb"]}"}}).then(player=>{{}})</script>')
            (source/'index.html').write_text(page)
            (source/'frunze.png').write_bytes(b'icon')
            (source/'local-only').write_bytes(b'excluded')
            out=root/'public'
            stage(source,out)
            self.assertFalse((out/'local-only').exists())
            self.assertEqual((out/'CNAME').read_text(), 'frunze.pukhanov.ru\n')
            for filename, path in [('index.html',''), ('credits.html','credits.html'), ('buildings/index.html','buildings/')]:
                self.assertIn(f'rel="canonical" href="https://frunze.pukhanov.ru/{path}"', (out/filename).read_text())
            self.assertEqual((out/files['loader.js']).read_bytes(),b'placeholder')
            self.assertNotIn('frunze-parts',(out/'index.html').read_text())
            gallery=out/'buildings'
            self.assertIn('../#view=',(gallery/'index.html').read_text())
            self.assertEqual(len(list(gallery.glob('*-before.jpg'))),len(list(gallery.glob('*-after.jpg'))))
            self.assertTrue((gallery/'packages-after.jpg').is_file())
            self.assertEqual({p.name for p in gallery.iterdir() if p.suffix!='.jpg'},{'index.html','views.js'})
            self.assertIn('href="buildings/"',(out/'index.html').read_text())
            self.assertTrue((out/'vista.webp').is_file())
            self.assertIn('url("vista.webp")', (out/'index.html').read_text())
            self.assertIn('OpenStreetMap',(out/'credits.html').read_text())
            with self.assertRaises(ValueError):
                stage(source,out)
            offline=root/'Frunze.html'
            bundle(out,offline)
            body=offline.read_text()
            self.assertIn('localResource("data"',body)
            self.assertNotIn('Build/',body)
            self.assertNotIn('credits.html',body)
            self.assertNotIn('vista.webp',body)
            self.assertIn('data:image/webp;base64,',body)
            self.assertNotIn('href="buildings/"',body)
            self.assertIn('https://frunze.pukhanov.ru/buildings/',body)
            with self.assertRaises(ValueError):
                bundle(out,offline)
            multipart=root/'parts'
            with patch('pages.SPLIT_AT',8), patch('pages.PART_SIZE',4):
                stage(source,multipart)
            page=(multipart/'index.html').read_text()
            self.assertIn('else launchFrunze(canvas,',page)
            self.assertIn('frunze-parts',page)
            self.assertFalse((multipart/files['data.unityweb']).exists())
            self.assertFalse((multipart/files['loader.js']).exists())
            loader,=(multipart/'Build').glob('*.loader.js')
            self.assertIn('Build/'+loader.name,page)
            self.assertEqual(loader.name,hashlib.sha256(loader.read_bytes()).hexdigest()[:32]+'.loader.js')
            self.assertIn('launch.frunzeChunks = true',loader.read_text())
            self.assertNotIn('/* UNITY_LOADER */',loader.read_text())
            keys=sorted((multipart/'Build').glob('*.data.*.unityweb'))
            self.assertEqual(len(keys),3)
            self.assertEqual(b''.join(file.read_bytes() for file in keys),b'placeholder')
            parts=json.loads(re.search(r'id="frunze-parts">([^<]+)</script>',page)[1])
            self.assertEqual(parts,[dict(name='Build/'+f.name,size=f.stat().st_size,
                                         sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in keys])
            rebuilt=root/'combined.html'
            bundle(multipart,rebuilt)
            self.assertNotIn('frunze-parts',rebuilt.read_text())
            self.assertIn('else createUnityInstance(canvas,',rebuilt.read_text())
            self.assertIn(loader.read_text(),rebuilt.read_text())
            self.assertIn('createUnityInstance.frunzeChunks',rebuilt.read_text())
            missing=keys[1].rename(root/'saved')
            with self.assertRaisesRegex(ValueError,'Damaged data part'):
                bundle(multipart,root/'missing.html')
            self.assertFalse((root/'missing.html').exists())
            missing.rename(keys[1])
            keys[1].write_bytes(b'edit')
            with self.assertRaisesRegex(ValueError,'Damaged data part'):
                bundle(multipart,root/'damaged.html')
            self.assertFalse((root/'damaged.html').exists())
            (source/files['data.unityweb']).write_bytes(b'')
            with self.assertRaises(ValueError):
                stage(source,root/'incomplete')


if __name__=='__main__':
    unittest.main()
