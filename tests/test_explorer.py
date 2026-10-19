import http.client
import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "mind_palace_explorer"))
from test_gems import make_repo  # noqa: E402
import server  # noqa: E402


class ExplorerTests(unittest.TestCase):
    def test_edges_and_pending_refs(self):
        d = make_repo({"1": {}, "2": {"because": "t.a.99"}})
        data = server.build_data(d)
        ids = {g["id"] for g in data["gems"]}
        self.assertEqual(ids, {"t.a.1", "t.a.2"})
        self.assertIn({"source": "t.a.2", "target": "t.a.99", "type": "because"}, data["edges"])
        self.assertNotIn("t.a.99", ids)

    def test_gem_fields_are_serialisable_and_have_no_paths_objects(self):
        d = make_repo({"1": {}})
        json.dumps(server.build_data(d))

    def test_payload_names_schools_and_scopes_axes_to_them(self):
        d = make_repo({"1": {}})
        data = server.build_data(d)
        self.assertIn("t", {s["id"] for s in data["schools"]})
        self.assertIn("foundation", {s["id"] for s in data["schools"]})
        self.assertTrue(all("school" in a for a in data["axes"]))
        self.assertEqual(data["gems"][0]["school"], "t")

    def test_version_changes_when_a_gem_is_edited(self):
        d = make_repo({"1": {}})
        before = server.tree_version(d)
        p = d / "gems" / "t" / "a" / "1.md"
        p.write_text(p.read_text() + "\nmore notes\n")
        self.assertNotEqual(before, server.tree_version(d))

    def test_server_is_read_only_and_confined_to_static(self):
        d = make_repo({"1": {}})
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.make_handler(server.Cache(d), False))
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            base = "http://127.0.0.1:%d" % port
            self.assertEqual(json.load(urllib.request.urlopen(base + "/api/data"))["gems"][0]["id"], "t.a.1")
            self.assertIn(b"Mind Palace", urllib.request.urlopen(base + "/").read())
            with self.assertRaises(urllib.error.HTTPError) as cm:
                urllib.request.urlopen(urllib.request.Request(base + "/api/data", data=b"x", method="POST"))
            self.assertEqual(cm.exception.code, 501)
            conn = http.client.HTTPConnection("127.0.0.1", port)
            conn.request("GET", "/../server.py")
            self.assertEqual(conn.getresponse().status, 404)
        finally:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    unittest.main()
