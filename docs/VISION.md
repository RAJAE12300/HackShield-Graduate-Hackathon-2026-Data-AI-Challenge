# Local GPU vision pilot

Extract the archive directly into data/vehide (image/, validation/, 0Train_via_annos.json, 0Val_via_annos.json).
Activate the existing vericlaim environment. Install CUDA-enabled torch/torchvision using the official PyTorch selector; CUDA 12.8 wheels are a candidate for the observed RTX 4050 driver.
```powershell
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements-vision.txt
python -c "import torch; print(torch.cuda.is_available())"
python -m vision.prepare --inspect
python -m vision.prepare
python -m vision.train
```
If class-key inference is ambiguous, use the inspection output and pass --class-key explicitly. Actual annotation structure has not yet been verified on the downloaded archive. Converter supports VIA polygon records and skips unsupported or ambiguous annotations with counts; it does not silently fabricate classes. Default pilot uses up to 1500 training and 300 validation images, sampled deterministically. Validation is not an independent test. Use --train-limit 0 --val-limit 0 for all supported data in a fresh output directory. On CUDA OOM retry training with --batch 2 --imgsz 512. Do not upload source images, generated labels, or weights until licensing permits redistribution. Ultralytics licensing must be reviewed before production or redistribution; this is a local research prototype. No model performance has been measured yet.
