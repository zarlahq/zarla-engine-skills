"""Serve a folder of static site files on this machine, with clean addresses
(/about finds about.html or about/index.html). Used by the other scripts."""
import functools, http.server, os, threading, urllib.parse


def find_file(root, path):
    """The file a site address points at, or None."""
    root = os.path.realpath(root)
    path = urllib.parse.unquote(path.split('?')[0].split('#')[0]).lstrip('/')
    base = os.path.realpath(os.path.join(root, path))
    if base != root and not base.startswith(root + os.sep):
        return None
    for c in (base, base.rstrip('/') + '.html', os.path.join(base, 'index.html')):
        if os.path.isfile(c):
            return c
    return None


def pages(root):
    """Every page as (address, file path), home page first."""
    out = []
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.lower().endswith(('.html', '.htm')):
                p = os.path.join(d, f)
                rel = os.path.relpath(p, root).replace(os.sep, '/')
                a = '/' + rel.rsplit('.', 1)[0]
                if a.endswith('/index'):
                    a = a[:-5]
                out.append((a if a == '/' else a.rstrip('/'), p))
    return sorted(out, key=lambda t: (t[0] != '/', t[0]))


class _H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return find_file(self.directory, path) or os.path.join(self.directory, '__missing__')

    def send_head(self):
        if not find_file(self.directory, self.path):
            self.send_error(404)
            return None
        return super().send_head()

    def log_message(self, *a):
        pass


def serve(root):
    """Start serving; returns (server, 'http://127.0.0.1:PORT')."""
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(_H, directory=os.path.realpath(root)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, f'http://127.0.0.1:{s.server_port}'
