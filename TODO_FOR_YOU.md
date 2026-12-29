# What is left for you to do

The code for every objective, experiment, the API and the UI is written and has been run end to end
on a synthetic demo dataset. What follows needs a person, a camera, the college library or a decision.

## Must do (the project has no results without these)

1. **Collect the dataset** (week 1). Follow [DATASET.md](DATASET.md): 100–200 items, 3–5 photos each,
   look-alike groups (6 black bottles, 5 white chargers, ...), 2–3 descriptions per item by *different*
   classmates, one hidden detail per item. Delete the `EXAMPLE01` rows in `data/raw/*.csv` first.
2. ~~Replace the campus tree~~ done: `data/taxonomy/locations.yaml` is the RVCE map (each building ground +
   4 floors). Check the building names and which places are single-storey or outdoor.
3. **Ask description writers for `owner_location` and `lost_at`** so location/time features are real,
   not simulated.
4. **Run the experiments on the real data** in the README's week order, then
   `python -m smartfind summary`. Put the tables from `work/results/SUMMARY.md` into the report.
5. **Verification test with real people** (`data/raw/impostor_answers.csv`): 5–10 classmates answer the
   hidden question after seeing only the public photo (impostors), plus real owners. Without this file
   experiment 6 uses simulated answers and says so.
6. **Blur test set** (`data/raw/privacy_boxes.csv`): ~30 photos with faces, ID cards, phone screens,
   with boxes drawn. Without it the blur experiment is skipped.

## Should do

7. **Fine-tune SigLIP and run experiment 2.** Both fit on this laptop (measured: SigLIP ~16 min and
   5.2 GB RAM, exp2 ~7 min). Close browser tabs first. Colab (`notebooks/colab_finetune.ipynb`) is
   optional, just faster.
8. **Optional: phone/laptop screen blurring**: `.venv\Scripts\pip install ultralytics` (downloads YOLOv8n).
   Without it, faces and printed text are still blurred.
9. **PostgreSQL + pgvector**: not installed on this laptop. Install it (or use Docker
   `pgvector/pgvector:pg17`), load `D:\DBMS\SmartFind_DBMS_Schema.sql`, set `database.url` in
   `config.yaml`, and test once. The pgvector store code exists but **has never been run**. The app
   works without it (local file store).
10. **Fix slide 7 of the literature review deck** with the LostNet Table 3 numbers (handover §1). I
    did not edit the decks.
11. **Library tasks from the handover**: get paper 8 (Liu 2009, full text) and check paper 9's variant
    list; confirm volume/issue for papers 2, 4, 5 and pages for paper 9 against the PDFs.

## Good to know

* First model download on this network needed `HF_HUB_DISABLE_XET=1` (set automatically by the code).
* Feasibility on this laptop is measured in the README ("Will it run on this laptop?"): the whole
  plan of work on 150 items takes about 1 hour of compute and at most 5.2 GB RAM, CPU only. Iris Xe
  graphics can't be used by PyTorch and isn't needed. Use `--no-captions` / `SMARTFIND_CAPTIONS=0`
  for quick runs.
* `data/demo/impostor_answers.csv` and `data/demo/privacy_boxes.csv` show the format of the two
  optional files (made-up test rows).
* The demo dataset (`data/demo`, `work_demo`) is synthetic drawings: never report its numbers.
* Fill in `retrieval.same_object_inliers` in `config.yaml` from the exp3 inlier table on real photos, and
  `verification.accept_threshold` from the exp6 threshold sweep.
