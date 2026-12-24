#!/usr/bin/env python3
"""Запуск готовой веб-версии Unity на этом компьютере."""
import argparse
from functools import partial
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import shutil
import threading
from urllib.parse import unquote, urlsplit
import webbrowser


HOST = "127.0.0.1"
PORT = 48375
ID = b"frunze-unity-web/1\n"
TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".wasm": "application/wasm",
    ".data": "application/octet-stream",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".webp": "image/webp",
    ".unityweb": "application/octet-stream",
    ".txt": "text/plain; charset=utf-8",
}
ENC = {".gz": "gzip", ".br": "br"}


def files_in(root):
    """Only the launch page, icon and built game assets are public."""
    index = {}
    if not root.is_dir():
        raise SystemExit("Не удалось найти веб-версию в папке " + str(root))
    candidates = [root / "index.html", root / "frunze.png", root / "vista.webp", root / "credits.html"]
    if not (root / "licenses").is_symlink():
        candidates.extend(root / "licenses" / name for name in ("manrope.txt", "plex.txt", "liberation.txt"))
    gallery = root / "buildings"
    if gallery.is_dir() and not gallery.is_symlink():
        candidates.extend(p for p in gallery.iterdir() if p.name in {"index.html", "views.js"}
                          or re.fullmatch(r"[a-zA-Z0-9_-]+-(?:before|after)\.jpg", p.name))
    build = root / "Build"
    if build.is_dir() and not build.is_symlink():
        candidates.extend(p for p in build.iterdir() if p.suffix not in {".jpg", ".txt"})
    for p in candidates:
        if not p.is_file() or p.is_symlink() or p.name.startswith("."):
            continue
        encoding = ENC.get(p.suffix)
        suffix = p.with_suffix("").suffix if encoding else p.suffix
        if suffix in TYPES:
            index["/" + p.relative_to(root).as_posix()] = (p, TYPES[suffix], encoding)
    if "/index.html" not in index or not any(i.endswith(".loader.js") for i in index):
        raise SystemExit("Поместите программу запуска рядом с файлом index.html и папкой Build.")
    index["/"] = index["/index.html"]
    if "/buildings/index.html" in index:
        index["/buildings/"] = index["/buildings/index.html"]
    if "/frunze.png" in index:
        index["/favicon.ico"] = index["/frunze.png"]
    return index


class Game(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def __init__(self, *args, index, **kwargs):
        self.index = index
        super().__init__(*args, **kwargs)

    def log_message(self, *args):
        pass

    def do_HEAD(self):
        self.reply(False)

    def do_GET(self):
        self.reply(True)

    def headers_for(self, mime, size, encoding=None):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(size))
        if encoding:
            self.send_header("Content-Encoding", encoding)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.end_headers()

    def reply(self, send):
        port = self.server.server_port
        if self.headers.get("Host", "").lower() not in (f"{HOST}:{port}", f"localhost:{port}"):
            self.send_error(403)
            return
        path = unquote(urlsplit(self.path).path)
        if path == "/health":
            self.headers_for("text/plain; charset=utf-8", len(ID))
            if send:
                self.wfile.write(ID)
            return
        item = self.index.get(path)
        if not item or item[0].is_symlink() or not item[0].is_file():
            self.send_error(404)
            return
        asset, mime, encoding = item
        try:
            with asset.open("rb") as stream:
                self.headers_for(mime, asset.stat().st_size, encoding)
                if send:
                    shutil.copyfileobj(stream, self.wfile, 256 * 1024)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True


def running(port):
    client = HTTPConnection(HOST, port, timeout=1.5)
    try:
        client.request("GET", "/health")
        response = client.getresponse()
        return response.status == 200 and response.read(128) == ID
    except (OSError, HTTPException):
        return False
    finally:
        client.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--open", action="store_true", help="Открыть игру в браузере")
    opt = ap.parse_args()
    if not 1024 <= opt.port <= 65535:
        ap.error("Укажите порт от 1024 до 65535.")
    address = f"http://{HOST}:{opt.port}/"
    handler = partial(Game, index=files_in(opt.root.resolve()))
    try:
        httpd = ThreadingHTTPServer((HOST, opt.port), handler)
    except OSError as error:
        if not running(opt.port):
            raise SystemExit(f"Не удаётся открыть {address} ({error}). Укажите другой порт через --port.")
        print("Игра уже запущена по адресу " + address)
        if opt.open:
            webbrowser.open(address)
        return
    with httpd:
        print("Фрунзе · Ярославль   " + address, flush=True)
        print("Не закрывайте это окно во время игры. Для остановки нажмите Control-C.", flush=True)
        if opt.open:
            threading.Timer(.2, webbrowser.open, (address,)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
