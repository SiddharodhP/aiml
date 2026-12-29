# Feasibility benchmark

Machine: 10 cores / 12 threads, 15.5 GB RAM, CPU only.
Dataset: 150 items, 600 photos, 450 descriptions; split {'train': 75, 'val': 25, 'test': 50}.

| stage | minutes | peak RAM (GB) |
|---|---:|---:|
| exp1 retrieval (MiniLM, CLIP, SigLIP: embeds all test photos) | 0.59 | 1.19 |
| exp3 DINOv2 + LightGlue | 16.13 | 2.39 |
| dedup (K-means) | 0.48 | 2.4 |
| exp5 classifier (embeds all photos) | 1.38 | 2.85 |
| exp4 ranking (no captions) | 0.2 | 2.85 |
| exp6 verification | 0.12 | 2.85 |
| fine-tune CLIP, 10 epochs, hard negatives | 3.36 | 3.69 |
| fine-tune SigLIP, 1 epoch (x10 for a full run) | 1.65 | 5.23 |
| VLM caption x5 (per finder photo, cached once) | 0.28 | 4.03 |