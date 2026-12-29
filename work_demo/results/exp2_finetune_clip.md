# exp2_finetune_clip

> Same epochs, learning rate and trainable layers; only the batch composition differs.

## Fine-tuning clip (test split)

|                              |   R@1 |   R@5 |   MRR |   nDCG@5 |   look-alike R@1 |   look-alike MRR |   within-group R@1 |   queries |
|:-----------------------------|------:|------:|------:|---------:|-----------------:|-----------------:|-------------------:|----------:|
| Zero-shot                    | 0.533 | 0.900 | 0.695 |    0.737 |            0.458 |            0.640 |              0.708 |    30.000 |
| Random negatives             | 0.667 | 0.967 | 0.807 |    0.843 |            0.583 |            0.758 |              0.667 |    30.000 |
| Hard negatives (look-alikes) | 0.733 | 1.000 | 0.847 |    0.886 |            0.667 |            0.809 |              0.708 |    30.000 |
