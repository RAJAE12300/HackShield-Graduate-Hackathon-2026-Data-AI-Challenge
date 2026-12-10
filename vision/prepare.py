"""Convert VIA polygon annotations into YOLO segmentation labels.
Discover class attributes explicitly; reject unsupported/ambiguous records.
No images or labels are uploaded. Run from repository root.
"""
import argparse
import collections
import json
import math
import shutil
from pathlib import Path
from PIL import Image

def records(path):
    raw=json.loads(path.read_text(encoding="utf-8-sig"))
    raw=raw.get("_via_img_metadata",raw) if isinstance(raw,dict) else raw
    if isinstance(raw,dict): raw=list(raw.values())
    if not isinstance(raw,list): raise ValueError("Unsupported VIA format")
    return [{**r, "filename":r.get("filename",r.get("name"))} for r in raw if isinstance(r,dict) and (r.get("filename") or r.get("name"))]

def regions(record):
    value=record.get("regions",[])
    return list(value.values()) if isinstance(value,dict) else value

def label(region,key):
    attrs=region.get("region_attributes",{})
    v=attrs.get(key,region.get(key))
    if isinstance(v,dict):
        selected=[str(k) for k,x in v.items() if x is True or x==1 or x=="1"]
        if len(selected)==1: return selected[0]
    if isinstance(v,str) and v.strip(): return v.strip()
    return None

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,default=Path("data/vehide"))
    p.add_argument("--output",type=Path,default=Path("data/yolo"))
    p.add_argument("--class-key")
    p.add_argument("--train-limit",type=int,default=1500)
    p.add_argument("--val-limit",type=int,default=300)
    p.add_argument("--inspect",action="store_true")
    a=p.parse_args()
    splits={s:records(a.source/f"0{n}_via_annos.json") for s,n in [("train","Train"),("val","Val")]}
    keys=collections.Counter()
    examples={}
    for rows in splits.values():
        for row in rows:
            for region in regions(row):
                for k,v in ({**region.get("region_attributes",{}), **({"class":region["class"]} if "class" in region else {})}).items():
                    keys[k]+=1
                    if k not in examples: examples[k]=v
    print(json.dumps({"records":{s:len(v) for s,v in splits.items()},"region_keys":dict(keys),"examples":examples},indent=2))
    if a.inspect:return
    key=a.class_key
    if not key:
        candidates=[k for k in keys if k.lower() in {"damage","damage_type","damage type","class","label","category","damage_category","type"}]
        if len(candidates)!=1:
            raise SystemExit("Ambiguous class attribute; rerun with --class-key using the printed region_keys.")
        key=candidates[0]
    names=sorted({v for row in splits["train"] for reg in regions(row) if (v:=label(reg,key)) is not None})
    if not names: raise SystemExit("No class labels found. Check --class-key.")
    classes={n:i for i,n in enumerate(names)}
    index=collections.defaultdict(list)
    for f in a.source.rglob("*"):
        if f.is_file() and f.suffix.lower() in {".jpg",".jpeg",".png",".webp"}:
            index[f.name].append(f)
    if a.output.exists() and any(a.output.iterdir()):
        raise SystemExit("Output directory is not empty. Choose a new --output or move the old generated data.")
    report={"classes":classes,"class_key":key,"splits":{}}
    import random
    train_hashes=set()
    import hashlib
    for split,rows in splits.items():
        rng=random.Random(42)
        rows=list(rows)
        rng.shuffle(rows)
        limit=a.train_limit if split=="train" else a.val_limit
        stats=collections.Counter()
        for folder in ("images","labels"): (a.output/folder/split).mkdir(parents=True,exist_ok=True)
        for row in rows:
            if limit>0 and stats["written"]>=limit:break
            candidates=index.get(Path(row["filename"]).name,[])
            preferred=[f for f in candidates if ("validation" in {p.lower() for p in f.parts})==(split=="val")]
            candidates=preferred or candidates
            if len(candidates)!=1:
                stats["missing_or_ambiguous"]+=1;continue
            f=candidates[0]
            try:
                digest=hashlib.sha256(f.read_bytes()).hexdigest()
                if digest in train_hashes:
                    stats["duplicate_or_leakage"]+=1;continue
                with Image.open(f) as im:w,h=im.size
                lines=[]
                regs=regions(row)
                invalid=False
                for reg in regs:
                    sh=reg.get("shape_attributes",{})
                    xs,ys=sh.get("all_points_x",reg.get("all_x",[])),sh.get("all_points_y",reg.get("all_y",[]))
                    c=label(reg,key)
                    if c not in classes or len(xs)!=len(ys) or len(xs)<3:
                        invalid=True;break
                    coords=[(float(x)/w,float(y)/h) for x,y in zip(xs,ys)]
                    if any(not math.isfinite(x) or not math.isfinite(y) or not -2/w<=x<=1+2/w or not -2/h<=y<=1+2/h for x,y in coords):
                        invalid=True;break
                    if any(not (0<=x<=1 and 0<=y<=1) for x,y in coords):
                        stats["clipped_polygons"]+=1
                    coords=[(max(0,min(1,x)),max(0,min(1,y))) for x,y in coords]
                    if len(set(coords))<3:
                        invalid=True;break
                    lines.append(str(classes[c])+" "+" ".join(f"{n:.6f}" for xy in coords for n in xy))
                if invalid:
                    stats["unsupported_or_invalid_annotation"]+=1;continue
                if not lines:
                    stats["no_polygons"]+=1;continue
                stem=f"{stats['written']:06d}"
                shutil.copy2(f,a.output/"images"/split/(stem+f.suffix.lower()))
                (a.output/"labels"/split/(stem+".txt")).write_text("\n".join(lines)+"\n")
                if split=="train":train_hashes.add(digest)
                stats["written"]+=1
                stats["instances"]+=len(lines)
            except (OSError,ValueError,TypeError):
                stats["unreadable"]+=1
        report["splits"][split]=dict(stats)
        if not stats["written"]:raise SystemExit(f"No usable {split} images: {dict(stats)}")
    # JSON strings/lists are valid YAML scalars and flow sequences.
    (a.output/"dataset.yaml").write_text("path: "+json.dumps(str(a.output.resolve().as_posix()))+"\ntrain: images/train\nval: images/val\nnames: "+json.dumps(names)+"\n")
    (a.output/"conversion_report.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__=="__main__":main()
