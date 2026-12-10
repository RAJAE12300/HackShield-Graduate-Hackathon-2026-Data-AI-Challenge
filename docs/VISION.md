# Vehicle damage intelligence — reproduction guide

VeriClaim Sentinel uses YOLO11n-seg to identify seven damage categories and produce pixel-level segmentation overlays.

## Recorded environment

WSL Ubuntu 24.04; Python 3.9.25; PyTorch 2.5.1+cu121; Ultralytics 8.4.233; NVIDIA RTX 4050 Laptop GPU (6 GB). The core application also ran on Windows with Python 3.11. Use a compatible CUDA-enabled PyTorch installation.

## Dataset preparation

Download VehiDE using the organizer's [dataset instructions](../data/vehide/README.md). Extract the archive to `data/vehide/archive` with `0Train_via_annos.json`, `0Val_via_annos.json`, `image/image/` and `validation/validation/`.

From the repository root in WSL:

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-vision.txt
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
python -m vision.prepare --source data/vehide/archive --inspect
python -m vision.prepare --source data/vehide/archive --output ~/vericlaim-yolo --class-key class --train-limit 1500 --val-limit 300
```

Use a fresh output directory. The inspected archive contained 11,621 training records, 2,324 validation records and 36,081 annotated regions. The converter supports the verified flat VIA polygon structure, validates coordinates, checks duplicate image hashes across training and validation, and records rejected annotations. The selected subset contained 1,500 training images and 300 validation images; the trainer excluded two corrupt training images.

## Training and validation

```bash
python -m vision.train --data ~/vericlaim-yolo/dataset.yaml --epochs 5 --batch 4 --imgsz 640
python -m vision.train --data ~/vericlaim-yolo/dataset.yaml --weights models/damage.pt --epochs 20 --batch 8 --imgsz 640
```

The training script exports its best checkpoint to `models/damage.pt` and records validation metrics. Seed: 42. On GPU memory errors reduce batch size. The training commands above reproduce the measured configuration; exact numerical results can vary.

| Metric | Initial 5 epochs | Final 5 + 20 epochs |
|---|---:|---:|
| Box precision | 31.43% | 38.23% |
| Box recall | 20.25% | 29.50% |
| Box mAP50 | 19.22% | 28.63% |
| Box mAP50–95 | 9.26% | 16.27% |
| Mask precision | 28.27% | 34.39% |
| Mask recall | 16.28% | 27.30% |
| Mask mAP50 | 14.91% | 25.07% |
| Mask mAP50–95 | 6.99% | 12.76% |

Final GPU inference benchmark: 8.1 ms/image, excluding other processing. Validation: 300 images, 779 instances; used for model selection, not independent testing. The live vision laboratory has been demonstrated locally with actual predictions.

[Final metrics](../results/vision_improved_2026-12-10.json) · [Initial metrics](../results/vision_pilot_2026-12-10.json)

## Launch the vision laboratory

With the checkpoint at `models/damage.pt`, start the application using the [Quickstart](QUICKSTART.md). Upload a JPG or PNG to see predictions, segmentation overlays, and fingerprints. Without the checkpoint, the claim engine continues to operate; the vision laboratory reports model availability.

Dataset images, converted labels, and model checkpoints are intentionally excluded from Git. Check dataset and Ultralytics licensing before redistribution or enterprise deployment. Further improvement priorities are independent evaluation, broader training coverage and recall calibration.
