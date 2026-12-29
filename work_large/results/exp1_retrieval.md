# exp1_retrieval

> Fine-tuned CLIP: not trained yet (run `python -m smartfind finetune --backbone clip`), skipped.
> Fine-tuned SigLIP: not trained yet (run `python -m smartfind finetune --backbone siglip`), skipped.
> Gallery = 50 test items (finder photo = first photo); queries = their owner descriptions.

## Text -> photo retrieval (test split)

|                          |   R@1 |   R@5 |   MRR |   nDCG@5 |   look-alike R@1 |   look-alike MRR |   within-group R@1 |   queries |
|:-------------------------|------:|------:|------:|---------:|-----------------:|-----------------:|-------------------:|----------:|
| Text-only (DBMS, MiniLM) | 0.507 | 0.747 | 0.623 |    0.628 |            0.458 |            0.572 |              0.675 |   150.000 |
| Zero-shot CLIP           | 0.360 | 0.627 | 0.495 |    0.501 |            0.275 |            0.414 |              0.675 |   150.000 |
| Zero-shot SigLIP         | 0.687 | 0.840 | 0.761 |    0.769 |            0.642 |            0.719 |              0.825 |   150.000 |
