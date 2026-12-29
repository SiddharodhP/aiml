# exp5_classifier

> Features: frozen CLIP image embedding + DINOv2 descriptor. 'mean_tree_dist' = average edges between predicted and true category (lower = near-miss errors).
> The hierarchy-aware model is saved and used by the app to label finder photos.

## Category classifier (test photos)

|                             |   accuracy |   top_level_acc |    hP |    hR |   hF1 |   mean_tree_dist |      n |
|:----------------------------|-----------:|----------------:|------:|------:|------:|-----------------:|-------:|
| Zero-shot CLIP (leaf names) |      0.300 |           0.650 | 0.475 | 0.475 | 0.475 |            2.100 | 40.000 |
| Naive Bayes                 |      0.875 |           0.975 | 0.925 | 0.925 | 0.925 |            0.300 | 40.000 |
| Decision tree               |      0.700 |           0.800 | 0.750 | 0.750 | 0.750 |            1.000 | 40.000 |
| Flat MLP (cross-entropy)    |      0.900 |           1.000 | 0.950 | 0.950 | 0.950 |            0.200 | 40.000 |
| Hierarchy-aware MLP         |      0.900 |           1.000 | 0.950 | 0.950 | 0.950 |            0.200 | 40.000 |
