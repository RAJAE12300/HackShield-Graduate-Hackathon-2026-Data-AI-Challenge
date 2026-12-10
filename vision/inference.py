"""Optional local damage model. Never interpret missing detections as no damage."""
from functools import lru_cache
from pathlib import Path

@lru_cache(maxsize=1)
def model_for(weights):
    from ultralytics import YOLO
    return YOLO(weights)

def predict_damage(path,weights=None):
    weights=Path(weights or Path(__file__).resolve().parents[1]/"models/damage.pt")
    if not weights.is_file():
        return {"status":"model_unavailable","detections":[]}
    try:
        from PIL import Image
        with Image.open(path) as im:
            if im.width*im.height>25_000_000:raise ValueError("image too large")
            im=im.convert("RGB")
            result=model_for(str(weights.resolve())).predict(im,imgsz=640,conf=.25,verbose=False)[0]
        detections=[]
        for i,box in enumerate(result.boxes):
            cls=int(box.cls.item())
            detections.append({"label":str(result.names[cls]),"confidence":float(box.conf.item()),
                               "bbox_xyxy":[float(v) for v in box.xyxy[0].tolist()],
                               "polygon_xy":[[float(x),float(y)] for x,y in result.masks.xy[i]] if result.masks is not None else None})
        return {"status":"predicted" if detections else "no_detection_uncertain","detections":detections}
    except Exception as exc:
        return {"status":"inference_failed","detections":[],"error":type(exc).__name__}
