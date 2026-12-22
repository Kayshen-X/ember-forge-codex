#!/usr/bin/env python3
"""Read through ZIP and tar archives, reject risky packaging mistakes, compute SHA256."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import zipfile

MAX_BYTES=6*1024**3
CHUNK=1024*1024

def sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as fp:
        for data in iter(lambda:fp.read(CHUNK),b""):
            h.update(data)
    return h.hexdigest()

def audit(path,required=(),exclude=(),max_bytes=MAX_BYTES):
    files=set()
    folded=set()
    total=0
    problems=[]
    executable=[]
    def check(name):
        parts=PurePosixPath(name.replace("\\","/"))
        norm=parts.as_posix()
        if parts.is_absolute() or ".." in parts.parts or ":" in norm or "\\" in name or not parts.name:
            problems.append("unsafe path "+name)
        if norm.casefold() in folded:
            problems.append("colliding path "+name)
        folded.add(norm.casefold())
        if any(p in (".godot",".git","__pycache__",".DS_Store",".ssh",".env","export_credentials.cfg") or
               p.startswith(".env.") or p.lower().endswith((".p12",".pfx",".key",".pem")) for p in parts.parts):
            problems.append("private material or build cache "+name)
        return norm
    def member(name,size,mode,fp):
        nonlocal total
        files.add(name)
        total+=size
        if total>max_bytes:
            raise ValueError("Expanded data exceeds configured maximum")
        consumed=0
        head=b''
        while True:
            data=fp.read(CHUNK)
            if not data:break
            if not consumed:head=data[:4]
            consumed+=len(data)
        if consumed!=size:problems.append("incomplete member "+name)
        if name.endswith(".x86_64"):
            if not (mode & 0o111): problems.append("Linux execute bit absent "+name)
            if head!=b"\x7fELF": problems.append("ELF signature missing "+name)
            executable.append(name)
        elif name.lower().endswith(".exe"):
            if head[:2]!=b"MZ":problems.append("Windows signature missing "+name)
            executable.append(name)
        elif ".app/Contents/MacOS/" in name:
            if not (mode & 0o111): problems.append("macOS execute bit absent "+name)
            executable.append(name)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            for item in z.infolist():
                n=check(item.filename)
                mode=item.external_attr>>16
                if stat.S_ISLNK(mode):problems.append("review symlink "+n)
                elif not item.is_dir():
                    with z.open(item) as fp:member(n,item.file_size,mode,fp)
    else:
        with tarfile.open(path,"r:*") as tar:
            for item in tar:
                n=check(item.name)
                if item.isdir():continue
                if not item.isfile():
                    problems.append("review non-regular member "+n)
                    continue
                with tar.extractfile(item) as fp:member(n,item.size,item.mode,fp)
    if not files:problems.append("empty archive")
    for suffix in required:
        if not any(n==suffix or n.endswith("/"+suffix) for n in files):
            problems.append("missing "+suffix)
    for piece in exclude:
        if any(piece in n for n in files):problems.append("unexpected "+piece)
    return {"path":str(path),"sha256":sha(path),"files":len(files),"bytes":total,
            "executables":executable,"problems":problems,"passed":not problems}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archives",type=Path,nargs="+")
    p.add_argument("--require",action="append",default=[],help="required filename or trailing path")
    p.add_argument("--exclude",action="append",default=[],help="disallowed substring in member paths")
    p.add_argument("--max-mib",type=int,default=6144)
    args=p.parse_args()
    results=[]
    for archive in args.archives:
        try:
            results.append(audit(archive,args.require,args.exclude,args.max_mib*1024**2))
        except (OSError,EOFError,ValueError,tarfile.TarError,zipfile.BadZipFile,RuntimeError) as err:
            results.append({"path":str(archive),"passed":False,"problems":[str(err)]})
    print(json.dumps(results,ensure_ascii=False,indent=2))
    return int(not all(x["passed"] for x in results))

if __name__=="__main__":sys.exit(main())
