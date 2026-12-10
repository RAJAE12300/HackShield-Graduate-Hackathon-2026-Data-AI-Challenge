from io import BytesIO
from PIL import Image
from backend import photo

def test_photo_adapter(monkeypatch):
    monkeypatch.setattr(photo,"predict_damage",lambda path:{"status":"predicted","detections":[{"label":"mop_lom","confidence":.6,"bbox_xyxy":[1,1,9,9],"polygon_xy":None}]})
    buf=BytesIO()
    Image.new("RGB",(20,20)).save(buf,format="PNG")
    out=photo.analyze_photo(buf.getvalue())
    assert out["detections"][0]["display_label"]=="Dent"
    assert len(out["sha256"])==64
    assert out["width"]==20
