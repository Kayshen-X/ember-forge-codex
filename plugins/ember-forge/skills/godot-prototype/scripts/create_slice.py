#!/usr/bin/env python3
"""Create a new standalone Godot 4 project. Existing paths are never merged."""
import argparse
import json
from pathlib import Path
import sys

def create(dest,title):
    if not title.strip() or not title.isprintable() or len(title)>24:
        raise ValueError("Use a printable title of 1–24 characters")
    dest=Path(dest).expanduser().absolute()
    source=Path(__file__).resolve().parents[1]/"assets"/"lantern-pass"
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(f"Destination already exists: {dest}")
    if any((p/"project.godot").is_file() for p in dest.resolve().parents):
        raise ValueError("Create the demo beside the existing project, not inside res://")
    if not (source/"project.godot").is_file() or dest.resolve().is_relative_to(source):
        raise ValueError("Missing template or unsafe destination")
    # Copy a deliberately small allowlist. Do not ship Godot's import cache.
    names=("project.godot","watch.tscn","watch.gd","loop.gd","tests/play.gd","art/terrace.png","art/cast.png")
    data={k:(source/k).read_bytes() for k in names}
    data["project.godot"]=data["project.godot"].decode("utf-8").replace('config/name="Lantern Pass"','config/name='+json.dumps(title,ensure_ascii=False)).encode("utf-8")
    dest.mkdir(parents=True,exist_ok=False)
    for name,content in data.items():
        path=dest/name
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as f:f.write(content)
    return str(dest/"project.godot")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("destination")
    p.add_argument("--name",default="Lantern Pass")
    a=p.parse_args()
    try:print(create(a.destination,a.name))
    except (OSError,ValueError) as err:
        print(str(err),file=sys.stderr)
        sys.exit(2)
