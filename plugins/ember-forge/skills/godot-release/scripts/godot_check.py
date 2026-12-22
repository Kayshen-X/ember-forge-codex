#!/usr/bin/env python3
"""Check a trusted Godot 4 project on a scratch copy, or load an existing pack."""
import argparse
import configparser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

FAIL = re.compile(r"(?im)^\s*(?:SCRIPT ERROR:|ERROR:|FATAL:|FAIL(?:ED)?\b|.*\b(?:errors|failures)\s*[=:]\s*[1-9]\d*\b)|segmentation fault|crashed with signal")
IGNORE = {".git", ".godot", ".svn", ".hg", "__pycache__", ".DS_Store", ".import", "export_credentials.cfg"}


def engine(explicit):
    value = explicit or os.environ.get("GODOT")
    if value:
        path = Path(value).expanduser()
        if path.suffix == ".app":
            path /= "Contents/MacOS/Godot"
        return str(path.resolve()) if path.is_file() else shutil.which(value)
    for item in ("godot4", "godot", "/Applications/Godot.app/Contents/MacOS/Godot",
                 str(Path.home() / "Applications/Godot.app/Contents/MacOS/Godot")):
        found = shutil.which(item)
        if found:
            return found
    return None


def identify(path):
    if path.is_file() and path.name == "project.godot":
        return path.parent
    if (path / "project.godot").is_file():
        return path
    candidates = [p for p in path.glob("*/project.godot") if not p.parent.name.startswith(".")]
    if len(candidates) != 1:
        raise ValueError("Point to a project.godot, its directory, or a parent with one direct project")
    return candidates[0].parent


def inspect(project):
    src = (project / "project.godot").read_text(encoding="utf-8-sig")
    def field(key):
        m = re.search(r"(?m)^" + re.escape(key) + r"\s*=\s*(.+?)\s*$", src)
        return m[1].strip('"') if m else None
    presets = []
    f = project / "export_presets.cfg"
    if f.exists():
        cfg = configparser.RawConfigParser(strict=False, delimiters=("=",))
        cfg.read_string(f.read_text(encoding="utf-8-sig"))
        for s in cfg.sections():
            if re.fullmatch(r"preset\.\d+", s):
                presets.append({k: cfg.get(s, k, fallback="").strip('"') for k in
                                ("name", "platform", "custom_features", "export_filter", "exclude_filter")})
    return {"name": field("config/name"), "version": field("config/version"),
            "main": field("run/main_scene"), "features": field("config/features"),
            "width": field("window/size/viewport_width"), "height": field("window/size/viewport_height"),
            "renderer": field("renderer/rendering_method"), "presets": presets}


def omit(directory, entries):
    skip = set()
    for n in entries:
        if n in IGNORE or n == ".env" or n.startswith(".env."):
            skip.add(n)
        elif (Path(directory) / n).is_symlink():
            raise ValueError("Scratch import requires real files; symlink found at " + n)
    return skip


def invoke(cmd, home, env, out, prefix, timeout, marker=None):
    try:
        proc = subprocess.run(cmd, cwd=home, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=timeout, text=True, encoding="utf-8", errors="replace")
        text, code = proc.stdout, proc.returncode
    except subprocess.TimeoutExpired as exc:
        text, code = (exc.stdout or b"").decode("utf-8", "replace") + "\nTIMEOUT\n", 124
    text = re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", text)
    (out / (prefix + ".log")).write_text(text, encoding="utf-8")
    errors = [line[:240] for line in text.splitlines() if FAIL.search(line)]
    hit = marker in text if marker else None
    return {"step": prefix, "exit": code, "expected": marker, "found": hit,
            "errors": errors[:8], "warnings": sum("WARNING:" in line for line in text.splitlines()),
            "passed": code == 0 and not errors and hit is not False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--mode", choices=("inspect", "import", "smoke", "test", "capture", "pack"), default="inspect")
    parser.add_argument("--godot", help="Godot executable (or set GODOT)")
    parser.add_argument("--out", type=Path, help="New report directory outside the game project")
    parser.add_argument("--script", type=Path, help="Trusted standalone SceneTree script")
    parser.add_argument("--expect", help="Literal success marker emitted by the game or test")
    parser.add_argument("--timeout", type=int, default=120, help="Timeout per engine step")
    parser.add_argument("--frames", type=int, default=40, help="Smoke/capture duration in frames")
    parser.add_argument("--resolution", default="1280x720")
    parser.add_argument("--render", action="store_true", help="Graphical test or pack with manual rendering")
    pos = sys.argv.index("--") if "--" in sys.argv else len(sys.argv)
    a = parser.parse_args(sys.argv[1:pos])
    flags = sys.argv[pos + 1:]
    src = a.source.expanduser().resolve()
    pack = a.mode == "pack"
    if not src.exists() or (pack and not src.is_file()):
        parser.error("Missing project or pack file")
    if a.timeout <= 0 or a.frames <= 0 or not re.fullmatch(r"[1-9]\d{1,4}x[1-9]\d{1,4}",a.resolution):
        parser.error("Use a positive timeout, frame count and widthxheight")
    if a.mode in ("test","pack") and not (a.expect or "").strip():
        parser.error("--expect is required when testing a scene or pack")
    if a.mode == "capture" and not a.script:
        parser.error("capture mode requires --script pointing to the bundled capture.gd")
    if a.script and (not a.script.is_file() or a.mode not in ("test","capture","pack")):
        parser.error("Use a valid --script with test, capture or pack")
    project = None if pack else identify(src)
    exe = engine(a.godot)
    report = {"mode": a.mode, "source": str(project or src), "engine":exe,
              "host": sys.platform, "steps": []}
    if project:
        report.update(inspect(project))
    if a.mode == "inspect":
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    if not exe or not a.out:
        parser.error("Set --godot or GODOT and give a new --out directory")
    out = a.out.expanduser().resolve()
    if out.exists() or (project and out.is_relative_to(project)):
        parser.error("--out must not exist and must be outside the game directory")
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="ember-forge-") as name:
        work=Path(name)
        env=os.environ.copy()
        for key in ("HOME","USERPROFILE","XDG_DATA_HOME","XDG_CACHE_HOME","XDG_CONFIG_HOME","APPDATA","LOCALAPPDATA"):
            sub=work / ("home" if key in ("HOME","USERPROFILE") else key)
            sub.mkdir(exist_ok=True)
            env[key]=str(sub)
        env.update(EB_CAPTURE_DIR=str(out/"frames"), EF_CAPTURE_DIR=str(out/"frames"), EF_CAPTURE_FRAMES=str(a.frames))
        steps=report["steps"]
        version=subprocess.run([exe,"--version"],env=env,cwd=work,timeout=15,capture_output=True,text=True)
        report["godot_version"]=version.stdout.strip()
        if version.returncode or not re.search(r"(?m)^4\.",version.stdout):
            raise ValueError("This helper requires a Godot 4 editor executable")
        if project:
            if work.is_relative_to(project):
                raise ValueError("Select a narrower project root outside the temporary parent")
            location=work/"game"
            shutil.copytree(project,location,ignore=omit)
            base=[exe,"--path",str(location)]
            steps.append(invoke(base+["--headless","--editor","--import"],work,env,out,"import",a.timeout))
        else:
            base=[exe,"--main-pack",str(src)]
        if a.mode!="import" and all(x["passed"] for x in steps):
            graphical=a.render or a.mode=="capture"
            opts=(["--disable-render-loop","--resolution",a.resolution] if graphical else ["--headless"])
            if a.mode=="smoke":
                opts+=["--quit-after",str(a.frames)]
            if a.mode=="capture":
                opts+=["--fixed-fps","60"]
            if a.script:
                script=a.script.resolve()
                if project and script.is_relative_to(project):
                    script=location/script.relative_to(project)
                opts+=["--script",str(script)]
            marker="EF_CAPTURE_OK" if a.mode=="capture" else a.expect
            step=invoke(base+opts+(["--"]+flags if flags else []),work,env,out,a.mode,a.timeout,marker)
            if a.mode=="capture":
                picture=out/"frames"/"frame.png"
                if not picture.is_file() or picture.stat().st_size<64:
                    step["passed"]=False
                    step["errors"].append("No capture produced")
            steps.append(step)
        if (work/"build").is_dir():
            shutil.copytree(work/"build",out/"build",ignore=omit)
    report["passed"]=all(s["passed"] for s in steps)
    report["evidence"]={"import":"assets imported","smoke":"headless boot only","test":"project test marker",
                        "capture":"rendered frame","pack":"host editor read game pack, not target OS execution"}[a.mode]
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
    return 0 if report["passed"] else 1


if __name__=="__main__":
    try:
        sys.exit(main())
    except (ValueError,OSError,configparser.Error,subprocess.SubprocessError) as exc:
        print(str(exc),file=sys.stderr)
        sys.exit(2)
