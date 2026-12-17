"""media.py asset decision record: route, used_in, why, build + plan tag check (V11 M4)."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import media  # noqa: E402


class DecisionRecord(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = Path(self.tmp.name)
        (self.p / "public").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def entry(self, name, **kw):
        (self.p / "public" / name).write_bytes(b"x")
        media.save(self.p / "media.json", media.load(self.p / "media.json") + [{"file": f"public/{name}", **kw}])

    def test_old_manifest_warns_missing_route(self):
        self.entry("a.png", license="cc0")
        e, w = media.check(self.p)
        self.assertEqual(e, [])
        self.assertTrue(any("no route" in x for x in w), w)

    def test_unknown_route_fails(self):
        self.entry("a.png", license="cc0", route="magic")
        e, _ = media.check(self.p)
        self.assertTrue(any("route 'magic'" in x for x in e), e)

    def test_generated_needs_source(self):
        self.entry("a.png", license="generated", route="generated", source="")
        e, _ = media.check(self.p)
        self.assertTrue(any("generated" in x and "source" in x for x in e), e)
        media.save(self.p / "media.json", [{"file": "public/a.png", "license": "generated", "route": "generated", "source": "img-model v2"}])
        e, w = media.check(self.p)
        self.assertEqual(e, [])
        self.assertTrue(any("terms" in x for x in w), w)

    def test_plan_tags_checked(self):
        plan = '### S1 · "a"\n- Treatment: ui\n\n### S2 · "b"\n'
        self.entry("a.png", license="own", route="user", used_in=["S1", "S9"])
        self.entry("b.png", license="own", route="code", used_in=[])
        e, w = media.check(self.p, plan=plan)
        self.assertTrue(any("S9" in x for x in e), e)
        self.assertFalse(any("S1" in x for x in e), e)
        self.assertTrue(any("b.png" in x and "not used" in x for x in w), w)
        self.assertEqual(media.check(self.p)[0], [])  # no plan given: tags are not checked

    def test_hand_written_used_in_string(self):
        self.entry("a.png", license="own", route="user", used_in="S1, S2")
        self.assertEqual(media.check(self.p, plan="### S1 · a\n### S2 · b\n")[0], [])

    def test_plan_shots_v2_ids(self):
        self.assertEqual(media.plan_shots('### B1 · L1 · "x"\n### B12 · L2 · "y"\n## Notes\n'), {"B1", "B12"})

    def test_build_output_missing_warns(self):
        media.save(self.p / "media.json", [{"file": "public/gen.wav", "license": "own", "route": "code", "build": "python gen.py"}])
        e, w = media.check(self.p)
        self.assertEqual(e, [])
        self.assertTrue(any("python gen.py" in x for x in w), w)

    def test_default_route(self):
        self.assertEqual([media.default_route(l) for l in ("own", "client", "cc0", "generated")],
                         ["user", "user", "licensed", "generated"])
        self.assertTrue(media.rights("generated")["known"] and media.rights("generated")["commercial"])
        self.assertEqual(media.ROUTES[0], "reuse")

    def test_add_cli_records_route(self):
        (self.p / "public/x.svg").write_bytes(b"<svg/>")
        subprocess.run([sys.executable, str(ROOT / "scripts/media.py"), "add", "public/x.svg", "--license", "own",
                        "--route", "code", "--used-in", "S1,S2", "--why", "exact shape", "-p", str(self.p)],
                       cwd=self.p, check=True, capture_output=True)
        m = json.loads((self.p / "media.json").read_text(encoding="utf-8"))[0]
        self.assertEqual((m["route"], m["used_in"], m["why"]), ("code", ["S1", "S2"], "exact shape"))

    def test_add_cli_default_route(self):
        (self.p / "public/y.png").write_bytes(b"x")
        subprocess.run([sys.executable, str(ROOT / "scripts/media.py"), "add", "public/y.png", "--license", "client",
                        "-p", str(self.p)], cwd=self.p, check=True, capture_output=True)
        self.assertEqual(json.loads((self.p / "media.json").read_text(encoding="utf-8"))[0]["route"], "user")

    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/media.py"), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
