# exp5_classifier

> Features: frozen CLIP image embedding + DINOv2 descriptor. 'mean_tree_dist' = average edges between predicted and true category (lower = near-miss errors).
> The hierarchy-aware model is saved and used by the app to label finder photos.

## Category classifier (test photos)

|                             |   accuracy |   top_level_acc |    hP |    hR |   hF1 |   mean_tree_dist |      n |
|:----------------------------|-----------:|----------------:|------:|------:|------:|-----------------:|-------:|
| Zero-shot CLIP (leaf names) |      0.605 |           0.802 | 0.703 | 0.703 | 0.703 |            1.186 | 86.000 |
| Naive Bayes                 |      0.709 |           0.826 | 0.767 | 0.767 | 0.767 |            0.930 | 86.000 |
| Decision tree               |      0.465 |           0.535 | 0.500 | 0.500 | 0.500 |            2.000 | 86.000 |
| Flat MLP (cross-entropy)    |      0.872 |           0.907 | 0.890 | 0.890 | 0.890 |            0.442 | 86.000 |
| Hierarchy-aware MLP         |      0.849 |           0.907 | 0.878 | 0.878 | 0.878 |            0.488 | 86.000 |
