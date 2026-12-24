"""Run with python3 -B test_server.py. Uses a fresh, private scratch directory."""
import concurrent.futures
import contextlib
import http.client
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import server

POINT = {"type": "Feature", "id": "alpha", "properties": {
    "kind": "pin", "comment": "Лескова — façade", "priority": "high", "status": "open",
    "createdAt": "2026-01-01T00:00:00.000Z", "updatedAt": "2026-01-01T00:00:00.000Z"},
    "geometry": {"type": "Point", "coordinates": [39.9101, 57.5792]}}


def collection(*features):
    return json.dumps({"type": "FeatureCollection", "features": features}).encode()


@contextlib.contextmanager
def instance():
    with server.ThreadingHTTPServer((server.HOST, 0), server.Handler) as httpd:
        httpd.feedback = server.Feedback(True)
        worker = threading.Thread(target=httpd.serve_forever, args=(.05,), daemon=True)
        worker.start()
        try:
            yield httpd
        finally:
            httpd.shutdown()
            worker.join()


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        scratch = server.HERE / '.scratch'
        scratch.mkdir(exist_ok=True)
        folder = self.stack.enter_context(tempfile.TemporaryDirectory(dir=scratch))
        self.stack.enter_context(patch.object(server, 'HERE', Path(folder)))
        self.server = self.stack.enter_context(instance())

    def request(self, method='GET', path='/api/feedback', body=None, **headers):
        conn = http.client.HTTPConnection(server.HOST, self.server.server_port, timeout=5)
        with contextlib.closing(conn):
            conn.request(method, path, body, headers)
            response = conn.getresponse()
            return response.status, response.headers, response.read()

    def put(self, data, tag):
        return self.request('PUT', body=data, **{'If-Match': tag, 'Content-Type': 'application/geo+json'})

    def test_persistence(self):
        status, headers, data = self.request()
        self.assertEqual((status, headers['X-Review-Mode'], data), (200, 'scratch', server.EMPTY))
        old = headers['ETag']
        self.assertEqual(self.request(**{'If-None-Match': old})[0], 304)
        status, headers, data = self.put(collection(POINT), old)
        self.assertEqual(status, 200)
        self.assertNotEqual(headers['ETag'], old)
        self.assertEqual(json.loads(data)['features'], [POINT])
        self.assertEqual(self.put(collection(), old)[0], 412)
        # A fresh server reads the saved bytes, including their revision.
        with instance() as other:
            self.server = other
            self.assertEqual(self.request()[2], data)
            self.assertEqual(self.request()[1]['ETag'], headers['ETag'])
            self.assertTrue(server.already_running(other.server_port, True))
            self.assertFalse(server.already_running(other.server_port, False))

    def test_concurrent_put(self):
        tag = self.request()[1]['ETag']
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            result = list(pool.map(lambda i: self.put(collection(dict(POINT, id=str(i))), tag), range(4)))
        self.assertEqual(sorted(r[0] for r in result), [200, 412, 412, 412])
        self.assertEqual(self.request()[2], next(r[2] for r in result if r[0] == 200))

    def test_game_link(self):
        with patch.object(server, 'game_available', return_value=False):
            status, headers, body = self.request(path='/game')
            self.assertEqual(status, 200)
            self.assertIn(b'Play Frunze.command', body)
        with patch.object(server, 'game_available', return_value=True):
            status, headers, body = self.request(path='/game')
            self.assertEqual((status, headers['Location'], body), (302, 'http://127.0.0.1:48375/', b''))
            self.assertEqual(self.request(path='/game?url=https://example.org')[0], 404)

    def test_read_only_paths(self):
        self.assertEqual(self.request(path='/')[0], 200)
        for path in ['/../README.md', '/server.py', '/data/feedback.geojson', '/%2e%2e/.git/config']:
            self.assertEqual(self.request(path=path)[0], 404)
            self.assertEqual(self.request('PUT', path, collection())[0], 404)
        for path in ['/frames/tyres6-before.jpg', '/frames/tp849-after.jpg']:
            status, headers, data = self.request(path=path)
            self.assertEqual((status, headers['Content-Type'], data[:2]), (200, 'image/jpeg', b'\xff\xd8'))
        for path in ['/frames/index.html', '/frames/../views.js', '/frames/tyres6-before.jpg/missing']:
            self.assertEqual(self.request(path=path)[0], 404)
        for path in ['/map.osm.json.gz', '/world.json.gz']:
            status, headers, data = self.request(path=path)
            self.assertEqual((status, headers['Content-Encoding'], data[:2]), (200, 'gzip', b'\x1f\x8b'))
        self.assertEqual(self.request(Host='bad.example')[0], 403)
        self.assertEqual(self.request(Origin='http://localhost:48376')[0], 403)
        self.assertEqual(self.request(**{'Sec-Fetch-Site': 'cross-site'})[0], 403)
        self.assertEqual(self.request('PUT', body=collection())[0], 415)
        self.assertEqual(self.request('PUT', body=collection(), **{'Content-Type': 'application/json'})[0], 428)

    def test_new_camera_pair(self):
        with patch.object(server, 'GALLERY', server.HERE):
            base = '/frames/entry23-'
            before = server.HERE / 'entry23-before.jpg'
            after = server.HERE / 'entry23-after.jpg'
            self.assertEqual(self.request(path=base + 'before.jpg')[0], 404)
            before.write_bytes(b'first')
            self.assertEqual(self.request(path=base + 'before.jpg')[0], 404)
            after.write_bytes(b'second')
            self.assertEqual(self.request(path=base + 'after.jpg')[2], b'second')
            self.assertEqual(self.request(path=base + 'before.jpg')[2], b'first')
            after.rename(server.HERE / 'different.jpg')
            self.assertEqual(self.request(path=base + 'before.jpg')[0], 404)
            after.symlink_to('different.jpg')
            self.assertEqual(self.request(path=base + 'after.jpg')[0], 404)
            self.assertEqual(self.request(path=base + 'before.jpg')[0], 404)

    def test_reject_bad_input(self):
        tag = self.request()[1]['ETag']
        for data in [b'{', b'{}', collection(POINT, POINT), collection(dict(POINT, id='../../file')),
                     collection(dict(POINT, properties={})), collection(dict(POINT, geometry=None)),
                     collection(dict(POINT, geometry={'type': 'Point', 'coordinates': [10, 91]})),
                     collection(dict(POINT, geometry={'type': 'Point', 'coordinates': [float('nan'), 42]})),
                     collection(dict(POINT, properties=dict(POINT['properties'], kind='area'))),
                     collection(dict(POINT, properties=dict(POINT['properties'], status='bad')))]:
            self.assertEqual(self.put(data, tag)[0], 400)
        self.assertEqual(self.request()[2], server.EMPTY)

    def test_external_change(self):
        tag = self.request()[1]['ETag']
        file = self.server.feedback.file
        file.write_bytes(collection(POINT))
        self.assertEqual(self.put(collection(), tag)[0], 412)
        self.assertEqual(file.read_bytes(), collection(POINT))
        file.write_bytes(b'corrupt document')
        self.assertEqual(self.request()[0], 500)
        self.assertEqual(self.put(collection(), tag)[0], 500)
        self.assertEqual(file.read_bytes(), b'corrupt document')

    def test_symbolic_link(self):
        file = self.server.feedback.file
        other = file.with_name('other')
        file.rename(other)
        file.symlink_to(other)
        self.assertEqual(self.request()[0], 500)
        self.assertEqual(self.put(collection(POINT), server.etag(server.EMPTY))[0], 500)
        self.assertEqual(other.read_bytes(), server.EMPTY)


def browser_test(engine):
    scratch = server.HERE / '.scratch'
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as folder:
        with patch.object(server, 'HERE', Path(folder)), instance() as httpd:
            subprocess.run(['node', 'test_browser.cjs', engine, str(httpd.server_port)],
                           cwd=Path(__file__).resolve().parent, check=True)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--browser']:
        browser_test(sys.argv[2] if len(sys.argv) == 3 else 'chromium')
    else:
        unittest.main()
