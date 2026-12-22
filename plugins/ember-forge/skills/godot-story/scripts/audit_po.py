#!/usr/bin/env python3
"""Compare gettext catalogs and Godot format fields. No external packages."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

TOKEN=re.compile(r'^((?:msg(?:ctxt|id_plural|id|str)(?:\[\d+\])?))\s+(".*")$')
FORMAT=re.compile(r"%(?:%|[-+0#]*\d*(?:\.\d+)?[diuoxXfeEgGcs])")
BRACE=re.compile(r"(?<!\{)\{([A-Za-z_]\w*|\d+)\}(?!\})")

def parse_po(path):
    """Read active entries, keeping context, plural indices, continuations and fuzzy flags."""
    rows={}
    flags=set()
    record={}
    active=None
    plural_count=None
    def flush(n):
        nonlocal active,plural_count
        if not record:
            return
        if 'msgid' not in record:
            raise ValueError(f'{path}:{n} entry without msgid')
        key=(record.get("msgctxt",""),record['msgid'])
        if not key[1]:
            m=re.search(r'nplurals\s*=\s*(\d+)',record.get('msgstr',''))
            if m:
                plural_count=int(m[1])
                if not 1<=plural_count<=16:
                    raise ValueError(f'{path}:{n} invalid nplurals')
        else:
            if key in rows:
                raise ValueError(f'{path}:{n} duplicate {key}')
            rows[key]=(dict(record),set(flags))
        record.clear()
        flags.clear()
        active=None
    lines=Path(path).read_text(encoding='utf-8-sig').splitlines()
    for n,raw in enumerate(lines+[""],1):
        line=raw.strip()
        if not line or line.startswith("#"):
            flush(n)
            if not line: flags.clear()
            elif line.startswith("#,"):flags.update(x.strip() for x in line[2:].split(","))
            continue
        m=TOKEN.fullmatch(line)
        if m:
            k,value=m.groups()
            if (k=="msgctxt" and record) or (k=="msgid" and "msgid" in record):
                flush(n)
            if k in record:
                raise ValueError(f'{path}:{n} duplicate field {k}')
            record[k]=json.loads(value)
            active=k
        elif active and line.startswith('"'):
            record[active]+=json.loads(line)
        else:
            raise ValueError(f'{path}:{n} unsupported PO syntax')
    if not rows:
        raise ValueError(f'{path} has no active entries')
    return rows,plural_count

def signature(s):
    return FORMAT.findall(s),Counter(BRACE.findall(s))

def audit(reference,path):
    entries,plural_count=parse_po(path)
    issues=[]
    for key in sorted(set(reference)|set(entries)):
        def issue(problem):
            issues.append({"context":key[0],"source":key[1],"error":problem})
        if key not in entries:
            issue('missing')
            continue
        if key not in reference:
            issue('extra')
            continue
        src=reference[key][0]
        row,flags=entries[key]
        if 'fuzzy' in flags:issue('fuzzy')
        if row.get('msgid_plural')!=src.get('msgid_plural'):issue('plural source mismatch')
        if "msgid_plural" in src:
            count=plural_count or 1
            if not plural_count:issue("missing nplurals metadata")
            want={f'msgstr[{i}]' for i in range(count)}
        else:
            want={'msgstr'}
        if {k for k in row if k.startswith('msgstr')}-want:issue('unexpected plural form')
        for field in sorted(want):
            target=row.get(field,'')
            original=src['msgid'] if field in ('msgstr','msgstr[0]') else src['msgid_plural']
            if not target.strip():
                issue('empty '+field)
            elif signature(original)!=signature(target):
                issue('placeholder mismatch '+field)
    return {"file":str(path),"count":len(entries),"problems":issues}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference",type=Path)
    p.add_argument("catalogs",type=Path,nargs="+")
    args=p.parse_args()
    try:
        src,_=parse_po(args.reference)
        files=[audit(src,f) for f in args.catalogs]
    except (ValueError,OSError) as e:
        print(str(e),file=sys.stderr)
        return 2
    result={"reference_keys":len(src),"catalogs":files,"problem_count":sum(len(x["problems"]) for x in files)}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(bool(result["problem_count"]))

if __name__=='__main__':sys.exit(main())
