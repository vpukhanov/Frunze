"""Build a clean Unity Web Player and stage a small static GitHub Pages tree."""
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'Unity' / 'Frunze'
PROFILE = 'Assets/Settings/Build Profiles/WebGL.asset'
REPOSITORY = 'https://github.com/vpukhanov/Frunze'
DOMAIN = 'frunze.pukhanov.ru'
HOME = f'https://{DOMAIN}/'
CREDITS = """<!doctype html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="canonical" href="{home}credits.html">
<title>Фрунзе · Об игре</title>
<style>
body{background:#10181b;color:#f4f6ef;max-width:40em;padding:12vh 6%;margin:auto;font:1.05rem/1.55 system-ui,sans-serif}
h1{font-size:clamp(40px,10vw,74px);letter-spacing:-.055em;line-height:1;margin:0 0 .5em}
h2{font-size:1.07em;margin:2em 0 0}a{color:#ffc15a;text-underline-offset:.18em}
</style>
<main><h1>Фрунзе</h1><a href="./">Играть</a> · <a href="{repo}">Код и управление</a>
<h2>Улицы и здания</h2>
<p><a href="buildings/">Сравните фасады до и после доработки</a> и выберите, откуда начать прогулку.</p>
<p>Карта © <a href="https://www.openstreetmap.org/copyright">участники OpenStreetMap</a>,
лицензия <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>.
Доступны <a href="{repo}/blob/main/assets/world.json.gz">обработанные геоданные</a>
и <a href="{repo}/blob/main/SOURCES.md">источники для реконструкции</a>. Некоторые детали зданий, рельефа и движения транспорта воссозданы приблизительно.</p>
<h2>Рельеф</h2>
<p>По материалам Yufeng Ho и Tom Hengl, OpenGeoHub,
<a href="https://doi.org/10.5281/zenodo.18887460">GEDTM30 v1.2.0</a>,
<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.
Для игры вырезали фрагмент карты высот, изменили его разрешение, местами выровняли поверхность и воссоздали берег реки.</p>
<h2>Шрифты</h2><p><a href="licenses/manrope.txt">Manrope</a> ·
<a href="licenses/plex.txt">IBM Plex</a> · <a href="licenses/liberation.txt">Liberation Sans</a>.
Лицензия SIL Open Font License.</p></main></html>
"""


def publication_settings(source):
    """Use Brotli and Unity's JavaScript fallback on the temporary copy.

    GitHub Pages does not set Unity-specific Content-Encoding headers.
    Changing the copy leaves incremental development builds on gzip.
    """
    for key,value in [('webGLDecompressionFallback', 1), ('webGLNameFilesAsHashes', 1),
                      ('webGLCompressionFormat', 0)]:
        source, edits = re.subn(r'(?m)^(  ' + key + r': )[012]$', r'\g<1>' + str(value), source)
        if edits != 1:
            raise ValueError(f'Expected exactly one {key} setting')
    return source


def build(folder):
    project = folder / 'Frunze'
    for name in ('Assets', 'Packages', 'ProjectSettings'):
        shutil.copytree(PROJECT / name, project / name)
    settings = project / 'ProjectSettings/ProjectSettings.asset'
    settings.write_text(publication_settings(settings.read_text()))
    result = folder / 'Web'
    subprocess.run(['unity', 'build', '.', '--profile', PROFILE, '--output', str(result),
                    '--format', 'json', '--non-interactive', '--no-tail',
                    '--timeout', '2400', '--allow-dirty-build'], cwd=project, check=True)
    return result


# A Unity data file grows as the survey expands. Small parallel parts
# stay within static-host limits and allow a single failed request to retry.
PART_SIZE = 8 * 1024 ** 2
SPLIT_AT = 48 * 1024 ** 2


def write_parts(page, source, out, name):
    launch = 'else createUnityInstance(canvas,'
    marker = '<script src="Build/'
    if page.count(launch)!=1 or page.count(marker)!=1 or f'dataUrl: "{name}"' not in page:
        raise ValueError('Expected the Frunze Unity player template')
    parts = []
    with (source/name).open('rb') as payload:
        while part := payload.read(PART_SIZE):
            filename = name[:-9] + f'.{len(parts):03}.unityweb'
            (out/filename).write_bytes(part)
            parts.append(dict(name=filename, size=len(part), sha256=hashlib.sha256(part).hexdigest()))
    manifest = json.dumps(parts, separators=(',', ':'))
    script = Path(__file__).with_name('web_parts.js').read_text()
    block = ('<!-- frunze-transport -->\n'
             f'<script type="application/json" id="frunze-parts">{manifest}</script>\n'
             f'<script>\n{script}\n</script>\n<!-- /frunze-transport -->\n')
    page = page.replace(launch, 'else launchFrunze(canvas,')
    return page.replace(marker, block + marker)


def stream_loader(page, source, out, name):
    """Wrap the unmodified Unity loader for this publication only."""
    template = Path(__file__).with_name('web_loader.js').read_text()
    loader = (source / name).read_text()
    if template.count('/* UNITY_LOADER */') != 1 or page.count(name) != 1:
        raise ValueError('Unexpected Unity loader template')
    body = template.replace('/* UNITY_LOADER */', loader + '\n').encode()
    target = 'Build/' + hashlib.sha256(body).hexdigest()[:32] + '.loader.js'
    (out / target).write_bytes(body)
    return page.replace(name, target)


def stage_gallery(out):
    """Include public, matched Unity renders only. Never copy the local review desk."""
    directory = ROOT / 'tools/architecture/review'
    target = out / 'buildings'
    with (directory / 'poses.csv').open(newline='') as f:
        keys = [row['key'] for row in csv.DictReader(f)]
    views = (directory / 'views.js').read_text()
    ids = re.findall(r"""(?m)^\s*\[\s*['"]([a-zA-Z0-9_-]+)['"]\s*,""", views)
    if not ids or len(set(ids)) != len(ids) or sorted(ids) != sorted(keys):
        raise ValueError('Gallery labels and Unity poses must match')
    page = (directory / 'index.html').read_text()
    play_url = HOME + '#view='
    if page.count(play_url) != 1:
        raise ValueError('Expected a gallery link to the game')
    target.mkdir()
    (target / 'index.html').write_text(page.replace(play_url, '../#view='))
    (target / 'views.js').write_text(views)
    for key in ids:
        for phase in ('before', 'after'):
            path = directory / f'{key}-{phase}.jpg'
            if path.is_symlink() or not path.is_file() or not 0 < path.stat().st_size < 5 * 1024**2:
                raise ValueError(f'Invalid gallery image {path.name}')
            shutil.copyfile(path, target / path.name)


def loading_screen(page, out):
    # Keep the Unity template usable on its own. Add the captured view
    # and recovery links only when packaging a public or offline player.
    css = Path(__file__).with_name('loading.css').read_text()
    shutil.copyfile(ROOT / 'Unity/Images/Vista.webp', out / 'vista.webp')
    page = page.replace('</style>', css + '\n</style>', 1)
    page = re.sub(r'(<img src="frunze.png" alt="">)(<h1>Фрунзе</h1><small>)',
                  r'\2\1', page, count=1)
    recovery = ('<div hidden id="recovery"><button type="button" onclick="location.reload()">Повторить</button>'
                f'<a href="{REPOSITORY}/releases/latest" target="_blank" rel="noopener noreferrer">Скачать для игры без сети ↗</a></div>')
    page = page.replace('</section><footer>', recovery + '</section><footer>', 1)
    failure = ('const launch=document.getElementById("launch");\n'
               '  launch.classList.add("failed");\n'
               '  document.getElementById("recovery").hidden=false;\n'
               '  statusLine.textContent = /data part|fetch|network|aborted|loader unavailable/i.test(String(error))\n'
               '    ? "Загрузка прервалась. Проверьте подключение и повторите попытку."\n'
               '    : "Не удалось запустить игру. Используйте браузер с WebGL 2 и аппаратным ускорением.";')
    return re.sub(r'statusLine.textContent="Не удалось запустить игру[^"]*";', lambda m:failure, page, count=1)


def stage(source, out):
    if out.exists() and any(out.iterdir()):
        raise ValueError('Pick a new output folder to avoid publishing stale or private files.')
    page = (source / 'index.html').read_text()
    names = re.findall(r'"Build/([a-f0-9]{32}\.(?:loader\.js|(?:data|wasm|framework\.js)\.unityweb))"', page)
    if len(names) != 4 or {s[32:] for s in names} != {
            '.loader.js', '.wasm.unityweb', '.data.unityweb', '.framework.js.unityweb'}:
        raise ValueError('Expected a Web build with hashed names and decompression fallback')
    files = ['frunze.png'] + ['Build/' + s for s in names]
    data = next(name for name in files if name.endswith('.data.unityweb'))
    for name in files:
        path = source / name
        limit = 900 if name == data else 100
        if not path.is_file() or path.is_symlink() or not 0 < path.stat().st_size < limit * 1024 ** 2:
            raise ValueError(f'Check Git file size and type of {name}')
    if page.count('<footer>') != 1 or page.count('</footer>') != 1:
        raise ValueError('Expected a Frunze loading screen')
    page = re.sub(r'<footer>.*?</footer>', '<footer>Карта © <a href="https://www.openstreetmap.org/copyright" '
                  'target="_blank" rel="noopener noreferrer">участники OpenStreetMap</a> · '
                  'Рельеф GEDTM30 · <a href="credits.html" target="_blank" rel="noopener">Об игре</a> · '
                  '<a href="buildings/" target="_blank" rel="noopener">Здания</a> · '
                  f'<a href="{REPOSITORY}" target="_blank" rel="noopener noreferrer">Код</a></footer>', page, flags=re.S)
    page = page.replace('</style>', 'footer a{color:inherit;text-underline-offset:.2em}</style>')
    (out / 'Build').mkdir(parents=True)
    split = (source / data).stat().st_size > SPLIT_AT
    for name in files:
        if split and name == data:
            page = write_parts(page, source, out, name)
        elif split and name.endswith('.loader.js'):
            page = stream_loader(page, source, out, name)
        else:
            shutil.copyfile(source / name, out / name)
    (out / 'licenses').mkdir()
    for name in ('manrope.txt', 'plex.txt'):
        shutil.copyfile(ROOT / 'licenses' / name, out / 'licenses' / name)
    shutil.copyfile(PROJECT / 'Assets/TextMesh Pro/Fonts/LiberationSans - OFL.txt', out / 'licenses/liberation.txt')
    page = page.replace('</head>', f'<link rel="canonical" href="{HOME}">\n</head>', 1)
    (out / 'index.html').write_text(loading_screen(page, out))
    (out / 'credits.html').write_text(CREDITS.replace('{repo}', REPOSITORY).replace('{home}', HOME))
    stage_gallery(out)
    (out / 'CNAME').write_text(DOMAIN + '\n')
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
