"""Train a lightweight segmentation model, then evaluate validation data."""
import argparse
import json
from pathlib import Path
import shutil

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--data",default="data/yolo/dataset.yaml")
    p.add_argument("--epochs",type=int,default=5)
    p.add_argument("--batch",type=int,default=4)
    p.add_argument("--imgsz",type=int,default=640)
    p.add_argument("--device",default="0")
    p.add_argument("--weights",default="yolo11n-seg.pt")
    a=p.parse_args()
    import torch
    from ultralytics import YOLO
    if a.device!="cpu" and not torch.cuda.is_available():
        raise SystemExit("CUDA unavailable. Install a CUDA-enabled PyTorch wheel before training.")
    model=YOLO(a.weights)
    model.train(data=str(Path(a.data).resolve()),epochs=a.epochs,batch=a.batch,imgsz=a.imgsz,
                device=a.device,workers=0,seed=42,project="runs/sentinel",name="damage",amp=a.device!="cpu")
    best=Path(model.trainer.best)
    if not best.is_file():raise SystemExit("Training did not produce best weights")
    Path("models").mkdir(exist_ok=True)
    shutil.copy2(best,"models/damage.pt")
    metrics=YOLO("models/damage.pt").val(data=str(Path(a.data).resolve()),device=a.device,imgsz=a.imgsz,batch=a.batch,workers=0)
    report={"evaluation_split":"official validation subset used for model selection; not independent test",
            "epochs_requested":a.epochs,"image_size":a.imgsz,"batch":a.batch,"weights":a.weights,
            "device":torch.cuda.get_device_name(0) if a.device!="cpu" else "cpu",
            "metrics":{k:float(v) for k,v in metrics.results_dict.items()}}
    Path("results").mkdir(exist_ok=True)
    Path("results/vision_validation.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__=="__main__":main()
