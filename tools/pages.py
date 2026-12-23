"""Build a clean Unity Web Player and stage a small static GitHub Pages tree."""
import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'Unity' / 'Frunze'
PROFILE = 'Assets/Settings/Build Profiles/WebGL.asset'
REPOSITORY = 'https://github.com/vpukhanov/Frunze'
CREDITS = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Frunze · Credits</title>
<style>
body{background:#10181b;color:#f4f6ef;max-width:40em;padding:12vh 6%;margin:auto;font:1.05rem/1.55 system-ui,sans-serif}
h1{font-size:clamp(40px,10vw,74px);letter-spacing:-.055em;line-height:1;margin:0 0 .5em}
h2{font-size:1.07em;margin:2em 0 0}a{color:#ffc15a;text-underline-offset:.18em}
</style>
<main><h1>Frunze</h1><a href="./">Play the game</a> · <a href="{repo}">Source and controls</a>
<h2>Streets and buildings</h2>
<p>Map data © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>,
under the <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>.
See the <a href="{repo}/blob/main/assets/world.json.gz">adapted geographic database</a>
and <a href="{repo}/blob/main/SOURCES.md">reconstruction notes</a>. The models, landscape and simulated traffic include estimates.</p>
<h2>Relief</h2>
<p>Adapted from Yufeng Ho and Tom Hengl, OpenGeoHub,
<a href="https://doi.org/10.5281/zenodo.18887460">GEDTM30 v1.2.0</a>,
<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.
The district uses a cropped, resampled elevation raster with local grading and a reconstructed riverbank.</p>
<h2>Type</h2><p><a href="licenses/manrope.txt">Manrope</a> ·
<a href="licenses/plex.txt">IBM Plex</a> · <a href="licenses/liberation.txt">Liberation Sans</a>.
SIL Open Font License.</p></main></html>
"""


def build(folder):
    project = folder / 'Frunze'
    for name in ('Assets', 'Packages', 'ProjectSettings'):
        shutil.copytree(PROJECT / name, project / name)
    settings = project / 'ProjectSettings/ProjectSettings.asset'
    source = settings.read_text()
    for key in ('webGLDecompressionFallback', 'webGLNameFilesAsHashes'):
        source, edits = re.subn(r'(?m)^(  ' + key + r': )[01]$', r'\g<1>1', source)
        if edits != 1:
            raise ValueError(f'Expected exactly one {key} setting')
    settings.write_text(source)
    result = folder / 'Web'
    subprocess.run(['unity', 'build', '.', '--profile', PROFILE, '--output', str(result),
                    '--format', 'json', '--non-interactive', '--no-tail',
                    '--timeout', '2400', '--allow-dirty-build'], cwd=project, check=True)
    return result


def stage(source, out):
    if out.exists() and any(out.iterdir()):
        raise ValueError('Pick a new output folder to avoid publishing stale or private files.')
    page = (source / 'index.html').read_text()
    names = re.findall(r'"Build/([a-f0-9]{32}\.(?:loader\.js|(?:data|wasm|framework\.js)\.unityweb))"', page)
    if len(names) != 4 or {s[32:] for s in names} != {
            '.loader.js', '.wasm.unityweb', '.data.unityweb', '.framework.js.unityweb'}:
        raise ValueError('Expected a Web build with hashed names and decompression fallback')
    files = ['frunze.png'] + ['Build/' + s for s in names]
    for name in files:
        path = source / name
        if not path.is_file() or path.is_symlink() or not 0 < path.stat().st_size < 100 * 1024 ** 2:
            raise ValueError(f'Check Git file size and type of {name}')
    if page.count('<footer>') != 1 or page.count('</footer>') != 1:
        raise ValueError('Expected a Frunze loading screen')
    page = re.sub(r'<footer>.*?</footer>', '<footer>Map data © <a href="https://www.openstreetmap.org/copyright" '
                  'target="_blank" rel="noopener noreferrer">OpenStreetMap contributors</a> · '
                  'Elevation GEDTM30 · <a href="credits.html" target="_blank" rel="noopener">Credits</a> · '
                  f'<a href="{REPOSITORY}" target="_blank" rel="noopener noreferrer">Source</a></footer>', page, flags=re.S)
    page = page.replace('</style>', 'footer a{color:inherit;text-underline-offset:.2em}</style>')
    page = page.replace('Open the local launcher in a browser', 'Reload the page in a browser')
    (out / 'Build').mkdir(parents=True)
    for name in files:
        shutil.copyfile(source / name, out / name)
    (out / 'licenses').mkdir()
    for name in ('manrope.txt', 'plex.txt'):
        shutil.copyfile(ROOT / 'licenses' / name, out / 'licenses' / name)
    shutil.copyfile(PROJECT / 'Assets/TextMesh Pro/Fonts/LiberationSans - OFL.txt', out / 'licenses/liberation.txt')
    (out / 'index.html').write_text(page)
    (out / 'credits.html').write_text(CREDITS.replace('{repo}', REPOSITORY))
    (out / '.nojekyll').touch()
    print(f'Staged game in {out}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path, help='New or empty static site directory')
    parser.add_argument('--from-build', type=Path, help='Reuse an existing hashed Web build with fallback')
    args = parser.parse_args()
    if args.out.exists() and any(args.out.iterdir()):
        parser.error('Pick a new or empty output directory')
    with tempfile.TemporaryDirectory(prefix='frunze-web-') as temp:
        stage(args.from_build or build(Path(temp)), args.out)


if __name__ == '__main__':
    main()
