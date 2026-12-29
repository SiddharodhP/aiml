# exp3_instance

> Queries = the owner's other photos of each test item (150); gallery = finder photos.
> LightGlue re-ranks the top 10 by DINOv2; 6.44 s per query on this machine.
> Use the inlier table to set retrieval.same_object_inliers in config.yaml.

## Photo query -> finder photo (test split)

|                                   |   R@1 |   R@5 |   MRR |   nDCG@5 |   look-alike R@1 |   look-alike MRR |   within-group R@1 |   queries |
|:----------------------------------|------:|------:|------:|---------:|-----------------:|-----------------:|-------------------:|----------:|
| CLIP image-image (retrieval only) | 0.387 | 0.820 | 0.558 |    0.611 |            0.317 |            0.503 |              0.725 |   150.000 |
| + DINOv2                          | 0.327 | 0.713 | 0.504 |    0.528 |            0.225 |            0.415 |              0.558 |   150.000 |
| + DINOv2 + LightGlue re-rank      | 0.847 | 0.973 | 0.902 |    0.918 |            0.808 |            0.877 |              0.917 |   150.000 |

## LightGlue inlier counts (top candidates)

|       |   same object |   different object |
|:------|--------------:|-------------------:|
| count |       147.000 |           1353.000 |
| mean  |       127.170 |             48.749 |
| std   |        64.889 |             25.772 |
| min   |        36.000 |              1.000 |
| 25%   |        79.000 |             31.000 |
| 50%   |       106.000 |             44.000 |
| 75%   |       168.000 |             62.000 |
| max   |       379.000 |            180.000 |
