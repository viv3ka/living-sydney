"""The archive of published files (tools/archive.py): a copy stands in when, and only when, the site fails."""
import contextlib, http.server, io, os, sys, tempfile, threading, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import archive


class Site(http.server.BaseHTTPRequestHandler):
    status, body = 200, b''
    def do_GET(self): self.send_response(Site.status); self.end_headers(); self.wfile.write(Site.body)
    def log_message(self, *a): pass


class ArchiveTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(); self.addCleanup(self.dir.cleanup)
        was = os.environ.get('LIVING_ARCHIVE'); os.environ['LIVING_ARCHIVE'] = os.path.join(self.dir.name, 'archive')
        self.addCleanup(lambda: os.environ.pop('LIVING_ARCHIVE') if was is None else os.environ.__setitem__('LIVING_ARCHIVE', was))
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Site); threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close); self.addCleanup(srv.shutdown)
        self.url = f'http://127.0.0.1:{srv.server_port}/trees.csv'; self.path = os.path.join(self.dir.name, 'trees.csv')
        Site.status, Site.body = 200, b'id,name\n1,Fig\n'

    def get(self):
        if os.path.exists(self.path): os.remove(self.path)
        err = io.StringIO()
        with contextlib.redirect_stderr(err): archive.download(self.url, self.path)
        with open(self.path, 'rb') as f: return f.read(), err.getvalue()

    def test_stands_in_while_the_site_is_down(self):
        self.assertEqual(self.get(), (b'id,name\n1,Fig\n', ''))
        Site.status = 503
        body, said = self.get()
        self.assertEqual(body, b'id,name\n1,Fig\n'); self.assertIn('using the copy of', said)
        Site.status, Site.body = 200, b'id,name\n1,Fig\n2,Gum\n'
        self.assertEqual(self.get(), (b'id,name\n1,Fig\n2,Gum\n', ''))

    def test_a_notice_answered_200_does_not_replace_the_copy(self):
        self.get(); Site.body = b'<!DOCTYPE html><title>Back soon</title>'
        self.assertEqual(self.get()[0], b'id,name\n1,Fig\n')

    def test_fails_as_before_without_a_copy(self):
        Site.status = 503
        with self.assertRaises(OSError): archive.download(self.url, self.path)
        self.assertFalse(os.path.exists(self.path)); self.assertFalse(os.path.exists(self.path + '.part'))

    def test_a_damaged_copy_is_not_used(self):
        self.get()
        with open(archive.find(self.url)['path'], 'ab') as f: f.write(b'x')
        Site.status = 503
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(OSError): archive.download(self.url, self.path)


if __name__ == '__main__': unittest.main()
