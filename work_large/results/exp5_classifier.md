# exp5_classifier

> Features: frozen CLIP image embedding + DINOv2 descriptor. 'mean_tree_dist' = average edges between predicted and true category (lower = near-miss errors).
> The hierarchy-aware model is saved and used by the app to label finder photos.

## Category classifier (test photos)

|                             |   accuracy |   top_level_acc |    hP |    hR |   hF1 |   mean_tree_dist |       n |
|:----------------------------|-----------:|----------------:|------:|------:|------:|-----------------:|--------:|
| Zero-shot CLIP (leaf names) |      0.285 |           0.600 | 0.443 | 0.443 | 0.443 |            2.230 | 200.000 |
| Naive Bayes                 |      0.995 |           0.995 | 0.995 | 0.995 | 0.995 |            0.020 | 200.000 |
| Decision tree               |      0.925 |           0.950 | 0.938 | 0.938 | 0.938 |            0.250 | 200.000 |
| Flat MLP (cross-entropy)    |      0.995 |           0.995 | 0.995 | 0.995 | 0.995 |            0.020 | 200.000 |
| Hierarchy-aware MLP         |      0.995 |           1.000 | 0.998 | 0.998 | 0.998 |            0.010 | 200.000 |
