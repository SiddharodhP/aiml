# exp1_retrieval

> Fine-tuned CLIP: not trained yet (run `python -m smartfind finetune --backbone clip`), skipped.
> Fine-tuned SigLIP: not trained yet (run `python -m smartfind finetune --backbone siglip`), skipped.
> Gallery = 10 test items (finder photo = first photo); queries = their owner descriptions.

## Text -> photo retrieval (test split)

|                          |   R@1 |   R@5 |   MRR |   nDCG@5 |   look-alike R@1 |   look-alike MRR |   within-group R@1 |   queries |
|:-------------------------|------:|------:|------:|---------:|-----------------:|-----------------:|-------------------:|----------:|
| Text-only (DBMS, MiniLM) | 0.800 | 1.000 | 0.900 |    0.926 |            0.750 |            0.875 |              0.750 |    30.000 |
| Zero-shot CLIP           | 0.533 | 0.900 | 0.695 |    0.737 |            0.458 |            0.640 |              0.708 |    30.000 |
| Zero-shot SigLIP         | 0.833 | 0.967 | 0.896 |    0.911 |            0.792 |            0.870 |              0.833 |    30.000 |
