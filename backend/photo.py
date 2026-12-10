"""Standalone advisory photo examination using the same trained model as claims."""
from io import BytesIO
from PIL import Image,ImageOps
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
from time import perf_counter
from threading import Lock
from vision.inference import predict_damage
lock=Lock()
LABELS={"be_den":"Broken light","mat_bo_phan":"Missing part","mop_lom":"Dent","rach":"Tear","thung":"Puncture","tray_son":"Paint scratch","vo_kinh":"Broken glass"}

def analyze_photo(raw):
    start=perf_counter()
    if not raw or len(raw)>5_000_000:raise ValueError("size")
    with Image.open(BytesIO(raw)) as im:
        if im.format not in {"JPEG","PNG"} or im.width*im.height>25_000_000:raise ValueError("format or dimensions")
        im=ImageOps.exif_transpose(im).convert("RGB")
        w,h=im.size
        gray=im.convert("L").resize((9,8))
        px=list(gray.getdata())
        dh=sum(int(px[y*9+x]>px[y*9+x+1])<<(y*8+x) for y in range(8) for x in range(8))
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"photo.png"
            im.save(p)
            with lock:out=predict_damage(p)
    for d in out["detections"]:
        d["display_label"]=LABELS.get(d["label"],d["label"])
    return {**out,"width":w,"height":h,"sha256":hashlib.sha256(raw).hexdigest(),"dhash":format(dh,"016x"),
            "latency_ms":round((perf_counter()-start)*1000,1),"warning":"Advisory predictions only. No detection does not establish absence of damage."}
