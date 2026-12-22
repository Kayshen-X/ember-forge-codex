"""Build a clean marketplace archive and portable plugin ZIP from this tree."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "ember-forge"
EXCLUDED = {".DS_Store", ".git", ".godot", "__pycache__", ".pytest_cache", ".venv"}
SUFFIXES = {".json", ".md", ".yaml", ".png", ".gd", ".py", ".tscn", ".godot", ".js", ".css", ".html", ".cmd", ".command"}


def allowed(base):
    for f in sorted(base.rglob("*")):
        name = f.relative_to(base)
        if EXCLUDED.intersection(name.parts):
            continue
        if f.is_symlink():
            raise ValueError("No symlinks allowed in release: " + str(name))
        if f.is_file() and f.suffix in SUFFIXES:
            yield f


def package(dest):
    dest = dest.resolve()
    if dest.is_relative_to(ROOT):
        raise ValueError("Choose an output outside the plugin checkout")
    version = json.loads((PLUGIN/"plugin.json").read_text())["version"]
    if version != json.loads((PLUGIN/".codex-plugin/plugin.json").read_text())["version"]:
        raise ValueError("Manifest version mismatch")
    dest.mkdir(parents=True,exist_ok=False)
    common = list(allowed(PLUGIN))
    extra = [ROOT / p for p in ("README.md","README.en.md","VERIFICATION.md",".agents/plugins/marketplace.json",
                                  "tools/package.py","tests/test_plugin.py","tests/test_studio.py","tests/ui_input.gd")]
    lines = []
    for tag, base, files in (("marketplace", ROOT, common+extra), ("plugin", PLUGIN, common)):
        result = dest / f"ember-forge-{version}-{tag}.zip"
        with zipfile.ZipFile(result, "x", zipfile.ZIP_DEFLATED, compresslevel=7) as z:
            for f in files:
                relative = f.relative_to(base).as_posix()
                if tag == "marketplace":
                    relative = f"ember-forge-codex/{relative}"
                z.write(f,relative)
        with zipfile.ZipFile(result) as z:
            if z.testzip() is not None:raise ValueError("Archive failed CRC check")
        lines.append(hashlib.sha256(result.read_bytes()).hexdigest()+"  "+result.name)
        print(result)
    (dest/"SHA256SUMS.txt").write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    package(parser.parse_args().output)
