"""Pack a staged Frunze player into one local HTML file, with no server required."""
import argparse
import base64
import hashlib
import html
import json
import re
from pathlib import Path

# Each block is relatively small, to avoid building one enormous JS source
# string in either the HTML parser or the JS engine.
CHUNK = 3 * 128 * 1024
BEGIN = """
<script>
const frunzeFiles = Object.create(null);
function addPart(name, encoded) {
  const bytes = typeof Uint8Array.fromBase64 === 'function'
    ? Uint8Array.fromBase64(encoded)
    : Uint8Array.from(atob(encoded), ch => ch.charCodeAt(0));
  (frunzeFiles[name] ||= []).push(bytes);
  document.currentScript.remove();
}
const frunzeURLs = [];
function localResource(name, type) {
  if (name === 'data' && createUnityInstance.frunzeChunks) {
    const chunks = frunzeFiles[name];
    delete frunzeFiles[name];
    return chunks;
  }
  const url = URL.createObjectURL(new Blob(frunzeFiles[name], {type}));
  frunzeURLs.push(url);
  delete frunzeFiles[name];
  return url;
}
function doneLoading(){
  frunzeURLs.forEach(url => URL.revokeObjectURL(url));
  frunzeURLs.length = 0;
}
</script>
"""


def bundle(site, destination):
    if destination.exists():
        raise ValueError('Choose a new filename for the player')
    page = (site / 'index.html').read_text()
    match = re.search(r'<script src="(Build/[a-f0-9]{32}\.loader\.js)"></script>', page)
    if not match:
        raise ValueError('Stage the Pages player before packaging it')
    loader = (site / match[1]).read_text()
    if '</script' in loader.lower():
        raise ValueError('The loader requires escaping before it can be inlined')
    parts = []
    block = re.search(r'<!-- frunze-transport -->(.*?)<!-- /frunze-transport -->', page, re.S)
    if block:
        manifest = re.search(r'id="frunze-parts">([^<]+)</script>', block[1])
        parts = json.loads(manifest[1]) if manifest else []
        if not parts or 'else launchFrunze(canvas,' not in page:
            raise ValueError('Invalid multipart data manifest')
        page = page.replace(block[0], '').replace('else launchFrunze(canvas,', 'else createUnityInstance(canvas,')
    head, tail = page.split(match[0])
    icon = 'data:image/png;base64,' + base64.b64encode((site / 'frunze.png').read_bytes()).decode()
    head = head.replace('"frunze.png"', '"' + icon + '"')
    vista = base64.b64encode((site / 'vista.webp').read_bytes()).decode()
    head = head.replace('"vista.webp"', '"data:image/webp;base64,' + vista + '"')
    head = head.replace('Preparing the district…', 'Opening the offline district…')
    head = head.replace('href="credits.html" target="_blank" rel="noopener"',
                        'href="#credits" onclick="event.preventDefault();document.getElementById(\'credits\').showModal()"')
    gallery = 'href="https://vpukhanov.github.io/Frunze/buildings/"'
    head = head.replace('href="buildings/"', gallery)
    if 'credits.html' in head:
        raise ValueError('Unexpected credits link')
    credits = (site / 'credits.html').read_text().split('<main>')[1].split('</main>')[0]
    credits = credits.replace('href="buildings/"', gallery)
    credits = credits.replace('<a href="./">Play the game</a> · ', '')
    for name in ('manrope', 'plex', 'liberation'):
        license_text = html.escape((site / 'licenses' / (name + '.txt')).read_text())
        credits = re.sub(r'<a href="licenses/' + name + r'\.txt">([^<]+)</a>', r'\1', credits)
        credits += f'<details><summary>{name.title()}</summary><pre>{license_text}</pre></details>'
    credits = credits.replace('href="buildings/"', gallery)
    credits = credits.replace('<a href=', '<a target="_blank" rel="noopener noreferrer" href=')
    head += ('<style>dialog{color:#f4f6ef;background:#10181b;border:0;border-radius:18px;'
             'width:min(88vw,640px);max-height:86vh;padding:1.5rem;overflow:auto;touch-action:pan-y}'
             'dialog a{color:#ffc15a}dialog button{float:right;padding:8px 18px}dialog summary{margin:12px 0}'
             'dialog p{margin-bottom:16px}dialog pre{white-space:pre-wrap}dialog h1{font-size:42px}</style>'
             '<dialog id="credits"><form method="dialog"><button>Close</button></form>' + credits + '</dialog>')
    tail, n = re.subn(r'if\(location\.protocol==="file:"\)[^\n]*\nelse if', 'if', tail)
    if n != 1:
        raise ValueError('Unexpected file launcher guard')
    payloads = {}
    for name, suffix in (('data', 'data'), ('code', 'wasm'), ('framework', 'framework.js')):
        pattern = name + r'Url: "(Build/[0-9a-f]{32}\.' + re.escape(suffix) + r'\.unityweb)"'
        found = re.search(pattern, tail)
        if not found:
            raise ValueError(f'Missing {name} in player')
        if name == 'data' and parts:
            paths = []
            for index, part in enumerate(parts):
                filename = found[1][:-9] + f'.{index:03}.unityweb'
                if part['name'] != filename:
                    raise ValueError('Unexpected data part path')
                path = site / filename
                if path.is_symlink() or not path.is_file() or path.stat().st_size != part['size'] or (
                        hashlib.sha256(path.read_bytes()).hexdigest() != part['sha256']):
                    raise ValueError(f'Damaged data part {filename}')
                paths.append(path)
            payloads[name] = paths
        else:
            payloads[name] = [site / found[1]]
        tail = tail.replace(found[0], name + 'Url: localResource("' + name + '","application/octet-stream")')
    tail = tail.replace("The download stopped. Check your connection, then try again.",
                        "The offline file could not load. Extract the complete HTML file from the ZIP and try again.")
    tail = tail.replace('then(player=>{', 'then(player=>{\n  doneLoading();')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('x') as out:
        out.write(head + BEGIN + '<script>' + loader + '\n</script>\n')
        for name, paths in payloads.items():
            for path in paths:
                with path.open('rb') as file:
                    while block := file.read(CHUNK):
                        out.write('<script>addPart("' + name + '","' + base64.b64encode(block).decode()
                                  + '")</script>\n')
        out.write(tail)
    print(f'{destination.name} ready, {destination.stat().st_size/1000000:.1f} MB')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', type=Path, required=True, help='A site staged by pages.py')
    parser.add_argument('--out', type=Path, required=True, help='Output HTML file')
    args = parser.parse_args()
    bundle(args.site, args.out)


if __name__ == '__main__':
    main()
