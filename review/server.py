#!/usr/bin/env python3
"""Loopback-only map review server. Requires Python 3.9+ on macOS or Linux."""
import argparse
import contextlib
import datetime
import fcntl
import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HOST = '127.0.0.1'
LIMIT = 8 * 1024 * 1024
EMPTY = b'{\n  "type": "FeatureCollection",\n  "features": []\n}\n'
ASSETS = {
    '/manrope.woff2': (ROOT / 'assets/manrope.woff2', 'font/woff2'),
    '/mono.woff2': (ROOT / 'assets/mono.woff2', 'font/woff2'),
    '/map.osm.json.gz': (ROOT / 'tools/map.osm.json.gz', 'application/json'),
    '/world.json.gz': (ROOT / 'assets/world.json.gz', 'application/json'),
}
for name in ('index.html', 'frunze.svg', 'style.css', 'app.js', 'icons.js', 'geo.js',
             'atlas.js', 'cartography.js', 'view.js', 'overlay.js', 'store.js',
             'sites.js', 'buildings.js', 'buildings.css'):
    mime = {'html': 'text/html', 'css': 'text/css', 'js': 'text/javascript',
            'svg': 'image/svg+xml'}[name.split('.')[-1]]
    ASSETS['/' + name] = (HERE / name, mime + '; charset=utf-8')
ASSETS['/'] = ASSETS['/index.html']
# Only the shared catalog and complete pairs of generated game frames.
# Do not expose the tools directory, reference photographs or note files.
GALLERY = ROOT / 'tools/architecture/review'
ASSETS['/views.js'] = (GALLERY / 'views.js', 'text/javascript; charset=utf-8')


def asset_for(url):
    # A model can gain a new viewpoint while the reviewer is still open.
    # Recheck both files on demand so a refresh sees each complete pair.
    if url in ASSETS:
        return ASSETS[url]
    frame = re.fullmatch(r'/frames/([a-z0-9]{1,30})-(before|after)\.jpg', url)
    if not frame:
        return None
    key, side = frame.groups()
    pair = {s: GALLERY / f'{key}-{s}.jpg' for s in ('before', 'after')}
    if all(p.is_file() and not p.is_symlink() for p in pair.values()):
        return pair[side], 'image/jpeg'
    return None


def etag(content):
    return '"' + hashlib.sha256(content).hexdigest() + '"'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def valid_point(p):
    return (isinstance(p, list) and len(p) == 2
            and all(type(x) in (float, int) for x in p)
            and -180 <= p[0] <= 180 and -90 <= p[1] <= 90)


def validate(data):
    require(isinstance(data, dict) and data.get('type') == 'FeatureCollection',
            'Expected a GeoJSON FeatureCollection.')
    features = data.get('features')
    require(isinstance(features, list) and len(features) <= 5000,
            'Expected a list of at most 5,000 reviews.')
    seen = set()
    for item in features:
        require(isinstance(item, dict) and item.get('type') == 'Feature', 'Invalid feature.')
        key = item.get('id')
        require(isinstance(key, str) and re.fullmatch(r'[A-Za-z0-9_.:-]{1,128}', key)
                and key not in seen, 'Review IDs must be unique and valid.')
        seen.add(key)
        g = item.get('geometry')
        p = item.get('properties')
        require(isinstance(g, dict) and isinstance(p, dict), 'Missing geometry or properties.')
        kind = p.get('kind')
        require(kind in ('pin', 'area', 'extension'), 'Invalid review kind.')
        points = g.get('coordinates')
        if kind == 'pin':
            require(g.get('type') == 'Point' and valid_point(points), 'Invalid pin coordinates.')
        else:
            require(g.get('type') == 'Polygon' and isinstance(points, list) and len(points) == 1,
                    'Expected one polygon without holes.')
            ring = points[0]
            require(isinstance(ring, list) and 4 <= len(ring) <= 10001
                    and all(valid_point(pt) for pt in ring) and ring[0] == ring[-1],
                    'Invalid polygon. Use a closed ring with 3 to 10,000 vertices.')
            require(len({tuple(pt) for pt in ring[:-1]}) == len(ring)-1,
                    'Polygon vertices must be distinct.')
            x, y = ring[0]
            area = math.fsum((a-x)*(d-y) - (b-y)*(c-x)
                             for (a, b), (c, d) in zip(ring, ring[1:]))
            require(abs(area) > 1e-16, 'Polygon has zero area.')
        require(p.get('status') in ('open', 'in_progress', 'resolved'), 'Invalid review status.')
        require(p.get('priority') in ('normal', 'high'), 'Invalid review priority.')
        require(isinstance(p.get('comment'), str) and len(p['comment']) <= 10000,
                'Expected a comment of at most 10,000 characters.')
        for field in ('createdAt', 'updatedAt'):
            stamp = p.get(field)
            require(isinstance(stamp, str) and len(stamp) <= 40, 'Missing timestamp.')
            parsed = datetime.datetime.fromisoformat(stamp.replace('Z', '+00:00'))
            require(parsed.tzinfo is not None, 'Timestamps must include a timezone.')


def checked(content):
    require(len(content) <= LIMIT, 'The review file exceeds 8 MiB.')
    data = json.loads(content.decode('utf-8'))
    validate(data)
    encoded = (json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + '\n').encode()
    require(len(encoded) <= LIMIT, 'The formatted review file exceeds 8 MiB.')
    return encoded


class Feedback:
    """Only the fixed feedback file is writable, regardless of the request path."""
    def __init__(self, scratch):
        self.mode = 'scratch' if scratch else 'local'
        self.folder = HERE / ('.scratch' if scratch else 'data')
        self.folder.mkdir(mode=0o700, exist_ok=True)
        if self.folder.is_symlink():
            raise OSError('Refusing a symbolic link for the review directory.')
        self.file = self.folder / 'feedback.geojson'
        self.lock = threading.Lock()
        with self.exclusive():
            if not self.file.exists() and not self.file.is_symlink():
                self.replace(EMPTY)

    @contextlib.contextmanager
    def exclusive(self):
        # Serialize writers, including two local server instances on different ports.
        with self.lock:
            fd = os.open(self.folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX)
                yield
            finally:
                os.close(fd)

    def current(self):
        with os.fdopen(os.open(self.file, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise OSError('Expected a regular GeoJSON file.')
            content = stream.read(LIMIT + 1)
        checked(content)  # Refuse to overwrite a damaged or manually edited invalid file.
        return content

    def replace(self, content):
        tmp = tempfile.NamedTemporaryFile(dir=self.folder, prefix='.feedback-', delete=False)
        try:
            with tmp:
                tmp.write(content)
                tmp.flush()
                os.fsync(tmp.fileno())
            os.replace(tmp.name, self.file)
        finally:
            Path(tmp.name).unlink(missing_ok=True)

    def update(self, expected, content):
        with self.exclusive():
            if etag(self.current()) != expected:
                return False
            self.replace(content)
            return True


class Handler(BaseHTTPRequestHandler):
    # One bounded request per connection. No CORS, directory listing or path dispatch.
    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def log_request(self, code='-', size='-'):
        pass

    def send(self, status, body=b'', mime='application/json', tag=None, compressed=False):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('Referrer-Policy', 'strict-origin-when-cross-origin')
        self.send_header('Content-Security-Policy',
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "img-src 'self' https://tile.openstreetmap.org; "
                         "object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.send_header('X-Review-Mode', self.server.feedback.mode)
        if tag:
            self.send_header('ETag', tag)
        if compressed:
            self.send_header('Content-Encoding', 'gzip')
        self.end_headers()
        if self.command != 'HEAD' and body:
            self.wfile.write(body)

    def fail(self, code, reason):
        self.send(code, json.dumps({'error': reason}).encode())

    def allowed(self):
        host = f'{HOST}:{self.server.server_port}'
        if self.headers.get('Host') != host:
            self.fail(403, 'Use the local 127.0.0.1 address.')
            return False
        origin = self.headers.get('Origin')
        if (origin and origin != 'http://' + host) or (
                self.path.startswith('/api/') and self.headers.get('Sec-Fetch-Site') not in
                (None, 'none', 'same-origin')):
            self.fail(403, 'Only this local review page can access the data.')
            return False
        return True

    def do_GET(self):
        if not self.allowed():
            return
        if self.path == '/api/feedback':
            try:
                with self.server.feedback.exclusive():
                    data = self.server.feedback.current()
            except (OSError, ValueError, RecursionError):
                self.fail(500, 'Cannot read the review GeoJSON. Check the file before saving.')
                return
            tag = etag(data)
            if tag == self.headers.get('If-None-Match'):
                self.send(304, tag=tag)
            else:
                self.send(200, data, 'application/geo+json', tag=tag)
        elif self.path == '/game':
            # The browser preserves the location fragment on this fixed redirect.
            # No review data is sent to the game server.
            if game_available():
                self.send_response(302)
                self.send_header('Location', 'http://127.0.0.1:48375/')
                self.send_header('Referrer-Policy', 'no-referrer')
                self.send_header('Cache-Control', 'no-store')
                self.send_header('Content-Length', '0')
                self.end_headers()
            else:
                page = """<!doctype html><html lang="en"><meta charset="utf-8">
                  <meta name="viewport" content="width=device-width, initial-scale=1">
                  <title>Open Frunze</title>
                  <style>body{font:17px/1.55 system-ui;background:#111b20;color:#f7f5ec;padding:8vw}
                  main{max-width:30em;margin:auto}strong{color:#ffc260}a{color:#9de6c9}</style>
                  <main><h1>Start Frunze</h1><p>Open <strong>Play Frunze.command</strong> in the
                  <strong>Frunze Web</strong> folder. Then reload this tab to visit your location.</p>
                  <p>Your map stays open in its own tab.</p></main></html>"""
                self.send(200, page.encode(), 'text/html; charset=utf-8')
        elif self.path == '/api/instance':
            self.send(200, json.dumps({'instance': INSTANCE}).encode())
        elif asset := asset_for(self.path):
            path, mime = asset
            try:
                data = path.read_bytes()
            except OSError:
                self.fail(404, 'Missing local asset.')
                return
            self.send(200, data, mime, compressed=path.suffix == '.gz')
        else:
            self.fail(404, 'Not found.')

    do_HEAD = do_GET

    def do_PUT(self):
        if not self.allowed():
            return
        if self.path != '/api/feedback':
            self.fail(404, 'Not found.')
            return
        if self.headers.get_content_type() not in ('application/json', 'application/geo+json'):
            self.fail(415, 'Expected GeoJSON.')
            return
        expected = self.headers.get('If-Match')
        if not expected:
            self.fail(428, 'Refresh to get the latest revision before saving.')
            return
        length = self.headers.get('Content-Length', '')
        if not re.fullmatch(r'[0-9]{1,9}', length) or self.headers.get('Transfer-Encoding'):
            self.fail(411, 'Expected Content-Length.')
            return
        if int(length) > LIMIT:
            self.fail(413, 'Reviews must fit in 8 MiB.')
            return
        try:
            incoming = self.rfile.read(int(length))
            require(len(incoming) == int(length), 'Incomplete request.')
            data = checked(incoming)
        except (ValueError, RecursionError) as exc:
            self.fail(400, str(exc))
            return
        try:
            if not self.server.feedback.update(expected, data):
                self.fail(412, 'Another edit was saved first.')
                return
        except (OSError, ValueError, RecursionError):
            self.fail(500, 'Cannot save. Check the current file and folder permissions.')
            return
        self.send(200, data, 'application/geo+json', tag=etag(data))


INSTANCE = hashlib.sha256(str(HERE).encode()).hexdigest()


def game_available():
    conn = http.client.HTTPConnection(HOST, 48375, timeout=1)
    try:
        conn.request('GET', '/health')
        result = conn.getresponse()
        return result.status == 200 and result.read(64) == b'frunze-unity-web/1\n'
    except (OSError, http.client.HTTPException):
        return False
    finally:
        conn.close()


def already_running(port, scratch):
    conn = http.client.HTTPConnection(HOST, port, timeout=2)
    try:
        conn.request('GET', '/api/instance')
        res = conn.getresponse()
        return (res.status == 200 and res.getheader('X-Review-Mode') == ('scratch' if scratch else 'local')
                and json.loads(res.read(1024)) == {'instance': INSTANCE})
    except (OSError, ValueError, http.client.HTTPException):
        return False
    finally:
        conn.close()


def launch(url):
    if sys.platform == 'darwin':
        subprocess.run(['/usr/bin/open', url], check=False)
    else:
        webbrowser.open(url)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=48377)
    parser.add_argument('--scratch', action='store_true', help='Use .scratch/feedback.geojson for testing')
    parser.add_argument('--open', action='store_true', help='Open the review page in your browser')
    args = parser.parse_args()
    url = f'http://{HOST}:{args.port}/'
    try:
        server = ThreadingHTTPServer((HOST, args.port), Handler)
    except OSError:
        if args.open and already_running(args.port, args.scratch):
            launch(url)
            return
        raise SystemExit(f'Could not bind to {url} Try another --port.')
    with server:
        server.feedback = Feedback(args.scratch)
        url = f'http://{HOST}:{server.server_port}/'
        print(f'Frunze map review · {url}\nSaving to {server.feedback.file}\nPress Control-C to stop.', flush=True)
        if args.open:
            threading.Thread(target=launch, args=(url,), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()

