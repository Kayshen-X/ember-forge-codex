"""Offline tests for the portable plugin and the helper contracts."""
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/ember-forge"
SKILLS = PLUGIN / "skills"


def load(skill, filename):
    path = SKILLS / ("godot-" + skill) / "scripts" / (filename + ".py")
    spec = importlib.util.spec_from_file_location(filename, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


starter = load("prototype", "create_slice")
compare = load("combat", "compare_runs")
catalog = load("story", "audit_po")
release = load("release", "archive_audit")
check = load("release", "godot_check")


class ForgeTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.base = Path(self.folder.name)

    def tearDown(self):
        self.folder.cleanup()

    def test_entrypoints(self):
        portable = json.loads((PLUGIN / "plugin.json").read_text())
        legacy = json.loads((PLUGIN / ".codex-plugin/plugin.json").read_text())
        marketplace = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        entry = marketplace["plugins"][0]
        self.assertEqual((ROOT / entry["source"]["path"]).resolve(), PLUGIN)
        for key in ("name", "description", "version"):
            self.assertEqual(portable[key], legacy[key])
        self.assertEqual(portable["name"], entry["name"])
        ui = portable["extensions"]["com.openai"]["interface"]
        self.assertEqual(ui, legacy["interface"])
        for image in [ui["logo"], ui["composerIcon"], *ui["screenshots"]]:
            self.assertTrue((PLUGIN / image).read_bytes().startswith(b"\x89PNG"))
        self.assertEqual(len(list(SKILLS.glob("*/SKILL.md"))), 6)
        for doc in SKILLS.rglob("*.md"):
            for link in re.findall(r"\]\(([^) ]+)\)", doc.read_text()):
                target = (doc.parent / link).resolve()
                self.assertTrue(target.is_relative_to(PLUGIN) and target.is_file(), link)

    def test_generator_in_unicode_folder(self):
        dest = self.base / "简单 原型"
        result = Path(starter.create(dest, "Moon Gate"))
        self.assertTrue(result.is_file())
        self.assertEqual(check.identify(self.base), dest)
        self.assertEqual(check.inspect(dest)["name"], "Moon Gate")
        self.assertEqual(check.inspect(dest)["main"], "res://watch.tscn")
        self.assertTrue((dest/"tests/play.gd").is_file())
        with self.assertRaises(FileExistsError):
            starter.create(dest, "Replace")
        self.assertEqual(check.inspect(dest)["name"], "Moon Gate")
        with self.assertRaises(ValueError):
            starter.create(dest/"nested", "Unsafe")

    def test_comparison_keeps_losses(self):
        a = self.base / "before"
        b = self.base / "after"
        def sample(seed, end, time):
            return "SAMPLE " + json.dumps(dict(seed=seed, tier=0, time=time, end=end)) + "\n"
        a.write_text("log\n" + sample(1, "win", 5) + sample(2, "win", 9))
        b.write_text(sample(2, "loss", 2) + sample(1, "win", 7))
        result = compare.summarize(compare.read_runs(a), compare.read_runs(b))
        self.assertEqual(result["after_wins"], 1)
        self.assertEqual(result["both_won"]["metrics"]["time"]["mean_delta"], 2)
        self.assertEqual(result["changed_outcomes"][0]["seed"], 2)
        self.assertIn("driver",result["unverified_keys"])
        b.write_text(sample(1, "win", 3))
        with self.assertRaises(ValueError):
            compare.summarize(compare.read_runs(a), compare.read_runs(b))
        b.write_text(sample(1, "win", 3) * 2)
        with self.assertRaises(ValueError):
            compare.read_runs(b)

    def test_translations(self):
        f = self.base / "messages.po"
        def po(k, v):
            return 'msgid ' + json.dumps(k) + '\nmsgstr ' + json.dumps(v) + '\n\n'
        source = po("a","b") + po("重击 %d","Hit %d") + po("+20%","+20% damage")
        f.write_text(source)
        reference, _ = catalog.parse_po(f)
        self.assertFalse(catalog.audit(reference, f)["problems"])
        f.write_text(po("重击 %d","Hit %s") + '#, fuzzy\n'+po("a",""))
        issues = {i["error"] for i in catalog.audit(reference,f)["problems"]}
        self.assertTrue({"fuzzy","empty msgstr","missing","placeholder mismatch msgstr"}.issubset(issues))
        f.write_text(source + po("a","duplicate"))
        with self.assertRaises(ValueError):
            catalog.parse_po(f)

    def test_context_and_plurals(self):
        f = self.base / "plural.po"
        body = (
            'msgid ""\nmsgstr ""\n"Plural-Forms: nplurals=2; plural=n!=1;\\n"\n\n'
            'msgctxt "inventory"\nmsgid "%d coin"\nmsgid_plural "%d coins"\n'
            'msgstr[0] "%d pièce"\nmsgstr[1] "%d "\n"pièces"\n\n'
            'msgctxt "label"\nmsgid "%d coin"\nmsgstr "%d pièce"\n'
        )
        f.write_text(body)
        reference, _ = catalog.parse_po(f)
        self.assertEqual(len(reference), 2)
        self.assertFalse(catalog.audit(reference,f)["problems"])
        f.write_text(body.replace('msgstr[1] "%d "', 'msgstr[1] "%s "'))
        self.assertTrue(catalog.audit(reference, f)["problems"])

    def test_archive_and_runner_fail_closed(self):
        path = self.base/"bad.zip"
        with zipfile.ZipFile(path,"w") as z:
            z.writestr("../outside",b"a")
            z.writestr("game/.env",b"sample")
            z.writestr("game/game.x86_64",b"wrong architecture")
        result = release.audit(path, required=["missing"])
        self.assertGreaterEqual(len(result["problems"]), 4)
        self.assertFalse(result["passed"])
        self.assertFalse((self.base.parent/"outside").exists())
        with self.assertRaises(ValueError):
            release.audit(path, max_bytes=1)
        import sys, os
        for i, message in enumerate(["SCRIPT ERROR: bad", "OK errors=3", "not complete"]):
            res=check.invoke([sys.executable,"-c",f"print({message!r})"],self.base,os.environ,self.base,str(i),10,"OK")
            self.assertFalse(res["passed"])

if __name__=="__main__":unittest.main()
