#!/usr/bin/env python3
"""Compare two matched logs. Accept one JSON object per line or Godot SAMPLE records."""
import argparse
import json
import math
from pathlib import Path
from statistics import mean,median
import sys

FIELDS=("time","film","rooms","hits","damage","flasks","kills","hp","chain","flank","counters")
KEYS=("seed","tier","route","driver","kit","cadence","build_type","language")

def read_runs(file):
    rows={}
    for n,raw in enumerate(Path(file).read_text(encoding="utf-8-sig").splitlines(),1):
        line=raw.strip()
        if line.startswith("SAMPLE "):
            line=line[len("SAMPLE "):]
        elif not line.startswith("{"):
            continue
        obj=json.loads(line)
        if not all(k in obj for k in ["seed","tier","end","time"]):
            raise ValueError(f"{file} line {n} missing seed/tier/end/time")
        if obj["end"] not in ("win","loss"):
            raise ValueError(f"{file} line {n} is an incomplete run")
        if any(isinstance(obj[k],bool) or not isinstance(obj[k],(int,float)) or not math.isfinite(obj[k]) or obj[k]<0
               for k in FIELDS if k in obj):
            raise ValueError(f"{file} line {n} has an invalid measurement")
        if any(not isinstance(obj[k],(str,int)) or isinstance(obj[k],bool) for k in ("seed","tier")):
            raise ValueError("Invalid seed or tier")
        key=json.dumps({k:obj[k] for k in KEYS if k in obj},sort_keys=True,ensure_ascii=False)
        if key in rows:
            raise ValueError("Duplicate run identity "+key)
        rows[key]=obj
    if not rows:
        raise ValueError("No runs found in "+str(file))
    return rows

def summarize(before,after):
    if before.keys()!=after.keys():
        delta=sorted(set(before)^set(after))
        raise ValueError(f"Unmatched runs ({len(delta)}): {delta[:3]}")
    pairs=[(before[k],after[k]) for k in before]
    won=[pair for pair in pairs if pair[0]["end"]==pair[1]["end"]=="win"]
    keys=sorted(set(tuple(sorted((k,json.dumps(row[k],sort_keys=True)) for k in KEYS[1:] if k in row)) for row in before.values()))
    if len(keys)>1:
        raise ValueError("Mixed strata. Split files by tier, driver, route, cadence, kit, language and build type first.")
    def overview(group):
        def rnd(x):return round(x,3)
        stats={}
        for k in FIELDS:
            if group and all(k in l and k in r for l,r in group):
                delta=[r[k]-l[k] for l,r in group]
                stats[k]={"before":rnd(mean(l[k] for l,r in group)),
                          "after":rnd(mean(r[k] for l,r in group)),
                          "mean_delta":rnd(mean(delta)), "median_delta":rnd(median(delta))}
        return {"pairs":len(group),"metrics":stats}
    return {"matched":len(pairs),"before_wins":sum(l["end"]=="win" for l,r in pairs),
            "after_wins":sum(r["end"]=="win" for l,r in pairs),
            "changed_outcomes":[{"seed":l["seed"],"before":l["end"],"after":r["end"]} for l,r in pairs if l["end"]!=r["end"]],
            "all_runs":overview(pairs),"both_won":overview(won),
            "recorded_keys":list(json.loads(next(iter(before))).keys()),
            "unverified_keys":[k for k in KEYS if k not in json.loads(next(iter(before)))]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("before",type=Path)
    p.add_argument("after",type=Path)
    a=p.parse_args()
    try:
        print(json.dumps(summarize(read_runs(a.before),read_runs(a.after)),ensure_ascii=False,indent=2))
    except (ValueError,OSError) as exc:
        print(str(exc),file=sys.stderr)
        return 2
    return 0

if __name__=="__main__":sys.exit(main())
