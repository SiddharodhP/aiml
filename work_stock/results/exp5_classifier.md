# exp5_classifier

> Features: frozen CLIP image embedding + DINOv2 descriptor. 'mean_tree_dist' = average edges between predicted and true category (lower = near-miss errors).
> The hierarchy-aware model is saved and used by the app to label finder photos.

## Category classifier (test photos)

|                             |   accuracy |   top_level_acc |    hP |    hR |   hF1 |   mean_tree_dist |      n |
|:----------------------------|-----------:|----------------:|------:|------:|------:|-----------------:|-------:|
| Zero-shot CLIP (leaf names) |      0.872 |           0.907 | 0.890 | 0.890 | 0.890 |            0.442 | 86.000 |
| Naive Bayes                 |      0.651 |           0.767 | 0.709 | 0.709 | 0.709 |            1.163 | 86.000 |
| Decision tree               |      0.337 |           0.547 | 0.442 | 0.442 | 0.442 |            2.233 | 86.000 |
| Flat MLP (cross-entropy)    |      0.930 |           0.930 | 0.930 | 0.930 | 0.930 |            0.279 | 86.000 |
| Hierarchy-aware MLP         |      0.907 |           0.919 | 0.913 | 0.913 | 0.913 |            0.349 | 86.000 |
