import datetime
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

    def test_payload_pairs_carry_their_kind_and_gems_carry_weighs(self):
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "opposes:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. cannot both hold\n"}, "2": {"axes": "x-vs-y:y"},
                       "3": {"axes": "x-vs-y:x", "opposes": "weighs:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. both hold, weigh them\n"}})
        data = server.build_data(d)
        kinds = {frozenset((p["a"], p["b"])): p["kind"] for p in data["pairs"]}
        self.assertEqual(kinds[frozenset(("t.a.1", "t.a.2"))], "clash")
        self.assertEqual(kinds[frozenset(("t.a.3", "t.a.2"))], "tension")
        by_id = {g["id"]: g for g in data["gems"]}
        self.assertEqual(by_id["t.a.3"]["weighs"], ["t.a.2: %sboth hold, weigh them" % "Case: one situation where both apply at once and one actor must choose. "])
        self.assertEqual(by_id["t.a.1"]["weighs"], [])
        json.dumps(data)

    def test_payload_builds_with_zero_clashes_and_zero_tensions(self):
        d = make_repo({"1": {"axes": "x-vs-y:x"}, "2": {"axes": "x-vs-y:y"}})
        data = server.build_data(d)
        self.assertEqual(data["pairs"], [])
        self.assertEqual([r["status"] for r in data["axes"] if r["name"] == "x-vs-y"], ["NO ROUTER"])

    def test_payload_with_only_tensions_has_no_clash_pairs(self):
        d = make_repo({"1": {"axes": "x-vs-y:x", "opposes": "weighs:\n  - t.a.2: Case: one situation where both apply at once and one actor must choose. weigh\n"}, "2": {"axes": "x-vs-y:y"}})
        data = server.build_data(d)
        self.assertEqual([p["kind"] for p in data["pairs"]], ["tension"])

    def test_payload_carries_parsed_doubt_and_null_without(self):
        d = make_repo({"1": {"opposes": "doubt: 0.55 :: the extra premise is a guess\n"}, "2": {}})
        by_id = {g["id"]: g for g in server.build_data(d)["gems"]}
        self.assertEqual(by_id["t.a.1"]["doubt"], {"confidence": 0.55, "reason": "the extra premise is a guess"})
        self.assertIsNone(by_id["t.a.2"]["doubt"])
        json.dumps(by_id["t.a.1"])

    def test_version_changes_when_a_gem_is_edited(self):
        d = make_repo({"1": {}})
        before = server.tree_version(d)
        p = d / "gems" / "t" / "a" / "1.md"
        p.write_text(p.read_text() + "\nmore notes\n")
        self.assertNotEqual(before, server.tree_version(d))

    def test_server_confines_files_to_static_and_has_no_generic_write_path(self):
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
            self.assertEqual(cm.exception.code, 404)
            with self.assertRaises(urllib.error.HTTPError) as cm:
                urllib.request.urlopen(urllib.request.Request(base + "/api/data", method="DELETE"))
            self.assertEqual(cm.exception.code, 501)
            conn = http.client.HTTPConnection("127.0.0.1", port)
            conn.request("GET", "/../server.py")
            self.assertEqual(conn.getresponse().status, 404)
        finally:
            httpd.shutdown()
            httpd.server_close()


FOUNDATION = """---
id: foundation.p1
title: "Hold beliefs as degrees of confidence"
name: "Bayesian"
plain: Be as sure as the evidence deserves.
layer: foundation
status: proposed
kind: invariant
provenance: mine
ref: Bayesian
applies_when: you form a belief
prescribes: proportion confidence to evidence
evidence: proof
because: []
falsifier: A rival that predicts better
created: 2026-10-19
---
"""
TENET = """---
id: t.tenets.ten
title: "Look for what is wrong in your own ideas"
name: "Attack your ideas"
plain: Argue against your favorite idea.
layer: tenet
grounding: derived
status: proposed
kind: heuristic
provenance: t
ref: Tenet 1
applies_when: you hold an idea
prescribes: seek disconfirming evidence
evidence: none
because: [foundation.p1]
falsifier: Ideas attacked this way do no better
created: 2026-10-19
---
"""


class WriteApiTests(unittest.TestCase):
    def setUp(self):
        self.d = make_repo({"1": {}})
        (self.d / "gems" / "foundation").mkdir()
        (self.d / "gems" / "foundation" / "p1.md").write_text(FOUNDATION)
        (self.d / "gems" / "t" / "tenets").mkdir()
        (self.d / "gems" / "t" / "tenets" / "ten.md").write_text(TENET)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.make_handler(server.Cache(self.d, reviewer="Test Reviewer"), False))
        self.port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()

    def call(self, method, path, body=None, token=True, host=None, origin=None, ctype="application/json", raw=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port)
        headers = {"Host": host or "127.0.0.1:%d" % self.port}
        if token is True:
            headers["X-MP-Token"] = self.token()
        elif token:
            headers["X-MP-Token"] = token
        if origin:
            headers["Origin"] = origin
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        if data is not None:
            headers["Content-Type"] = ctype
        conn.request(method, path, data, headers)
        r = conn.getresponse()
        out = r.read()
        try:
            out = json.loads(out)
        except ValueError:
            pass
        hdrs = {k.lower() for k, _ in r.getheaders()}
        conn.close()
        return r.status, out, hdrs

    def token(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port)
        conn.request("GET", "/api/token", headers={"Host": "127.0.0.1:%d" % self.port})
        t = json.loads(conn.getresponse().read())["token"]
        conn.close()
        return t

    def queue_ids(self):
        return [i["id"] for i in self.call("GET", "/api/review", token=False)[1]["items"]]

    def log(self):
        p = self.d / "audits" / "reviews" / "log.jsonl"
        return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []

    def future(self, days=30):
        return (datetime.date.today() + datetime.timedelta(days=days)).isoformat()

    def prediction(self, **kw):
        body = {"claim": "The test index closes higher next month", "p": 0.7, "resolve_by": self.future(), "criteria": "Closing price on the resolve date versus today",
                "principles": ["foundation.p1"], "domain": "testing", "why": "momentum"}
        body.update(kw)
        return body

    # ----- the guard -----
    def test_missing_or_wrong_token_is_rejected(self):
        self.assertEqual(self.call("POST", "/api/review", {"gem": "foundation.p1", "verdict": "checked"}, token=False)[0], 403)
        self.assertEqual(self.call("POST", "/api/review", {"gem": "foundation.p1", "verdict": "checked"}, token="nope")[0], 403)
        self.assertEqual(self.log(), [])

    def test_bad_host_is_rejected_for_reads_and_writes(self):
        self.assertEqual(self.call("POST", "/api/review", {"gem": "foundation.p1", "verdict": "checked"}, host="evil.example:80")[0], 403)
        self.assertEqual(self.call("GET", "/api/token", host="evil.example:80", token=False)[0], 403)
        self.assertEqual(self.call("GET", "/api/data", host="rebind.example", token=False)[0], 403)

    def test_foreign_origin_is_rejected_and_no_cors_headers_are_sent(self):
        self.assertEqual(self.call("POST", "/api/ledger/add", self.prediction(), origin="http://evil.example")[0], 403)
        self.assertEqual(self.call("POST", "/api/ledger/add", self.prediction(), origin="null")[0], 403)
        st, _, hdrs = self.call("GET", "/api/data", token=False, origin="http://127.0.0.1:%d" % self.port)
        self.assertEqual(st, 200)
        self.assertFalse([h for h in hdrs if h.startswith("access-control-")])
        self.assertFalse((self.d / "ledger").exists())

    def test_body_must_be_json_object_and_small(self):
        self.assertEqual(self.call("POST", "/api/review", raw=b"{}", ctype="text/plain")[0], 415)
        self.assertEqual(self.call("POST", "/api/review", raw=b"not json")[0], 400)
        self.assertEqual(self.call("POST", "/api/review", raw=b"[1]")[0], 400)
        self.assertEqual(self.call("POST", "/api/review", raw=b"x" * (server.MAX_BODY + 1))[0], 413)

    def test_only_the_three_write_routes_exist(self):
        for path in ("/api/ledger/edit", "/api/ledger/delete", "/api/review/undo", "/api/gems"):
            self.assertEqual(self.call("POST", path, {})[0], 404)
        self.assertEqual(self.call("PUT", "/api/ledger/add", {})[0], 501)
        self.assertEqual(self.call("DELETE", "/api/ledger/add")[0], 501)

    # ----- review -----
    def test_queue_lists_drafts_biggest_first_and_names_them(self):
        ids = self.queue_ids()
        self.assertEqual(ids, ["foundation.p1", "t.tenets.ten"])
        item = self.call("GET", "/api/review", token=False)[1]["items"][0]
        self.assertEqual((item["name"], item["kind"], item["blast"]), ("Bayesian", "foundation", 1))

    def set_doubt(self, rel, conf, reason="the derivation is a guess"):
        p = self.d / "gems" / rel
        text = p.read_text()
        key = "falsifier:"
        p.write_text(text.replace(key, "doubt: %s :: %s\n%s" % (conf, reason, key), 1))

    def test_queue_puts_unsure_gems_first_least_sure_first(self):
        self.assertEqual(self.queue_ids(), ["foundation.p1", "t.tenets.ten"])
        self.set_doubt("t/tenets/ten.md", 0.55)
        self.assertEqual(self.queue_ids(), ["t.tenets.ten", "foundation.p1"])
        items = {i["id"]: i for i in self.call("GET", "/api/review", token=False)[1]["items"]}
        self.assertEqual(items["t.tenets.ten"]["doubt"], {"confidence": 0.55, "reason": "the derivation is a guess"})
        self.assertIsNone(items["foundation.p1"]["doubt"])
        self.set_doubt("foundation/p1.md", 0.4)
        self.assertEqual(self.queue_ids(), ["foundation.p1", "t.tenets.ten"])

    def test_verdicts_log_my_confidence_from_the_doubt_or_null(self):
        self.set_doubt("t/tenets/ten.md", 0.55)
        self.assertEqual(self.call("POST", "/api/review", {"gem": "t.tenets.ten", "verdict": "checked"})[0], 200)
        self.assertEqual(self.call("POST", "/api/review", {"gem": "foundation.p1", "verdict": "sent_back", "reason": "other", "note": "too broad"})[0], 200)
        first, second = self.log()
        self.assertEqual((first["gem"], first["my_confidence"]), ("t.tenets.ten", 0.55))
        self.assertEqual((second["gem"], second["my_confidence"]), ("foundation.p1", None))

    def test_checked_verdict_records_the_check_and_logs_it_but_never_accepts(self):
        before = (self.d / "gems" / "foundation" / "p1.md").read_text()
        st, out, _ = self.call("POST", "/api/review", {"gem": "foundation.p1", "verdict": "checked", "note": "read it", "status": "accepted"})
        self.assertEqual(st, 200, out)
        text = (self.d / "gems" / "foundation" / "p1.md").read_text()
        self.assertIn("  - Test Reviewer :: %s :: read it" % datetime.date.today().isoformat(), text)
        self.assertIn("status: proposed", text)
        self.assertNotIn("accepted", text)
        self.assertEqual(text.replace(text[text.index("checked_by:"):text.index("created:")], ""), before)
        (entry,) = self.log()
        self.assertEqual((entry["gem"], entry["reviewer"], entry["verdict"], entry["reason"], entry["note"]), ("foundation.p1", "Test Reviewer", "checked", "", "read it"))
        self.assertTrue(entry["ts"].endswith("Z"))
        self.assertIn("rubric_version", entry)
        self.assertIsInstance(entry["lint"], list)
        self.assertEqual(self.queue_ids(), ["t.tenets.ten"])
        self.assertEqual(self.call("POST", "/api/review", {"gem": "foundation.p1", "verdict": "checked"})[0], 404)

    def test_sent_back_needs_a_reason_and_a_note_and_changes_no_gem(self):
        before = (self.d / "gems" / "t" / "tenets" / "ten.md").read_text()
        self.assertEqual(self.call("POST", "/api/review", {"gem": "t.tenets.ten", "verdict": "sent_back", "note": "too vague"})[0], 400)
        self.assertEqual(self.call("POST", "/api/review", {"gem": "t.tenets.ten", "verdict": "sent_back", "reason": "other", "note": " "})[0], 400)
        self.assertEqual(self.call("POST", "/api/review", {"gem": "t.tenets.ten", "verdict": "sent_back", "reason": "made-up-id", "note": "x"})[0], 400)
        st, out, _ = self.call("POST", "/api/review", {"gem": "t.tenets.ten", "verdict": "sent_back", "reason": "other", "note": "Does not follow from the principle"})
        self.assertEqual(st, 200, out)
        self.assertEqual((self.d / "gems" / "t" / "tenets" / "ten.md").read_text(), before)
        (entry,) = self.log()
        self.assertEqual((entry["verdict"], entry["reason"], entry["note"]), ("sent_back", "other", "Does not follow from the principle"))
        items = self.call("GET", "/api/review", token=False)[1]["items"]
        self.assertEqual([i["id"] for i in items], ["foundation.p1", "t.tenets.ten"])
        self.assertEqual(items[-1]["sent_back"]["note"], "Does not follow from the principle")

    def test_log_is_append_only_across_verdicts(self):
        self.call("POST", "/api/review", {"gem": "t.tenets.ten", "verdict": "sent_back", "reason": "other", "note": "first"})
        first = (self.d / "audits" / "reviews" / "log.jsonl").read_text()
        self.call("POST", "/api/review", {"gem": "t.tenets.ten", "verdict": "checked"})
        both = (self.d / "audits" / "reviews" / "log.jsonl").read_text()
        self.assertTrue(both.startswith(first))
        self.assertEqual([e["verdict"] for e in self.log()], ["sent_back", "checked"])

    def test_the_drafter_cannot_check_its_own_work(self):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.make_handler(server.Cache(self.d, reviewer=""), False))
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            def post(body):
                c = http.client.HTTPConnection("127.0.0.1", port)
                c.request("GET", "/api/token", headers={"Host": "127.0.0.1:%d" % port})
                tok = json.loads(c.getresponse().read())["token"]
                c.request("POST", "/api/review", json.dumps(body), {"Host": "127.0.0.1:%d" % port, "X-MP-Token": tok, "Content-Type": "application/json"})
                r = c.getresponse(); r.read(); c.close()
                return r.status
            self.assertEqual(post({"gem": "foundation.p1", "verdict": "checked", "reviewer": "claude"}), 400)
            self.assertEqual(post({"gem": "foundation.p1", "verdict": "checked"}), 400)
            self.assertEqual(post({"gem": "foundation.p1", "verdict": "checked", "reviewer": "Someone Else"}), 200)
        finally:
            httpd.shutdown()
            httpd.server_close()

    def test_an_audit_finding_can_be_checked_too(self):
        f = self.d / "audits" / "x" / "findings"
        f.mkdir(parents=True)
        (f / "F1.md").write_text("---\nid: x.F1\nclass: incomplete\nconfidence: 0.5\nstatus: open\ngems: [t.tenets.ten]\nsteelman: It may be fine\nrouting_rule: Add a test\n---\n\nBody\n")
        item = next(i for i in self.call("GET", "/api/review", token=False)[1]["items"] if i["id"] == "x.F1")
        self.assertEqual((item["kind"], item["rests_on"][0]["name"]), ("finding", "Attack your ideas"))
        st, out, _ = self.call("POST", "/api/review", {"gem": "x.F1", "verdict": "checked", "note": "agree"})
        self.assertEqual(st, 200, out)
        self.assertIn("Test Reviewer ::", (f / "F1.md").read_text())
        self.assertNotIn("x.F1", self.queue_ids())

    def test_unknown_gem_and_bad_verdict(self):
        self.assertEqual(self.call("POST", "/api/review", {"gem": "nope.nope", "verdict": "checked"})[0], 404)
        self.assertEqual(self.call("POST", "/api/review", {"gem": "foundation.p1", "verdict": "accepted"})[0], 400)
        self.assertEqual(self.log(), [])

    # ----- ledger -----
    def test_rubric_endpoint_data_keeps_mechanisms_and_rests_on(self):
        r = server.load_rubric(Path(__file__).resolve().parent.parent)
        self.assertTrue(r["mechanisms"])
        self.assertTrue(all(c.get("rests_on") or c.get("convention") for c in r["criteria"]))

    def test_ledger_add_then_resolve_once(self):
        st, out, _ = self.call("POST", "/api/ledger/add", self.prediction(p="70%"))
        self.assertEqual(st, 200, out)
        (entry,) = out["ledger"]["open"]
        self.assertEqual((entry["p"], entry["principles"], entry["domain"]), (0.7, ["foundation.p1"], "testing"))
        path = next((self.d / "ledger").glob("*.md"))
        st, out, _ = self.call("POST", "/api/ledger/resolve", {"id": entry["id"], "outcome": "yes", "note": "it did"})
        self.assertEqual(st, 200, out)
        done = path.read_text()
        self.assertIn("outcome: yes", done)
        st, out, _ = self.call("POST", "/api/ledger/resolve", {"id": entry["id"], "outcome": "no"})
        self.assertEqual(st, 409)
        self.assertEqual(path.read_text(), done)
        self.assertEqual(self.call("GET", "/api/ledger", token=False)[1]["resolved"][0]["outcome"], "yes")

    def test_ledger_rejects_bad_input_and_writes_nothing(self):
        bad = [self.prediction(p=1), self.prediction(p=0), self.prediction(p="abc"), self.prediction(resolve_by="2001-01-01"), self.prediction(resolve_by="next week"),
               self.prediction(principles=[]), self.prediction(principles=["nope.nope"]), self.prediction(claim="short"), self.prediction(domain="Has Spaces!"),
               self.prediction(claim="x" * 400)]
        for b in bad:
            self.assertEqual(self.call("POST", "/api/ledger/add", b)[0], 400, b)
        self.assertFalse(list((self.d / "ledger").glob("*.md")) if (self.d / "ledger").exists() else [])

    def test_ledger_claim_cannot_inject_front_matter(self):
        st, out, _ = self.call("POST", "/api/ledger/add", self.prediction(claim="Something happens\noutcome: yes\nresolved_on: 2026-01-01"))
        self.assertEqual(st, 200, out)
        text = next((self.d / "ledger").glob("*.md")).read_text()
        self.assertEqual(text.count("\noutcome:"), 1)
        self.assertEqual(out["ledger"]["open"][0]["outcome"], "")

    def test_ledger_progress_says_insufficient_data(self):
        rows = self.call("GET", "/api/ledger", token=False)[1]["progress"]
        self.assertTrue(rows and all("insufficient data" in r["verdict"] for r in rows))


if __name__ == "__main__":
    unittest.main()
