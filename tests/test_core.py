"""Fast unit tests (no model downloads):  python -m pytest tests -q"""
import numpy as np

from PIL import Image

from smartfind.config import load_config
from smartfind.cutout import GREY, apply_mask
from smartfind.dedup import pairwise_prf
from smartfind.features import colours_in
from smartfind.metrics import hierarchical_prf, ranks_of_truth, retrieval_report
from smartfind.ranker import QuerySet, ranks_from_scores
from smartfind.taxonomy import load_trees
from smartfind.verify import answer_score

cfg = load_config()
cat, loc = load_trees(cfg.taxonomy_dir)


def test_tree_distance():
    a, b = cat.resolve("Chargers & cables"), cat.resolve("Power banks")
    assert cat.distance(a, a) == 0
    assert cat.distance(a, b) == 2                                  # siblings
    assert cat.distance(a, cat.resolve("Jackets & hoodies")) == 4   # different top level
    r = loc.resolve("Library > Ground floor")
    assert loc.distance(r, loc.resolve("Library > Fourth floor")) == 2         # same building
    assert loc.distance(r, loc.resolve("CSE Dept > Ground floor")) == 4        # different building
    assert len(loc.children["Library"]) == 5                                   # ground + 4 floors


def test_retrieval_metrics():
    scores = np.array([[0.9, 0.1, 0.2], [0.3, 0.2, 0.8]])
    ranks = ranks_of_truth(scores, np.array([0, 0]))
    assert list(ranks) == [1, 2]
    rep = retrieval_report(ranks)
    assert rep["R@1"] == 0.5 and abs(rep["MRR"] - 0.75) < 1e-9


def test_ties_count_against_the_true_item():
    # A model that gives every item the same score must not get credit for rank 1.
    assert ranks_of_truth(np.array([[0.5, 0.5, 0.5]]), np.array([1]))[0] == 3
    assert ranks_of_truth(np.array([[0.9, 0.5, 0.1]]), np.array([0]))[0] == 1
    qs = QuerySet(np.zeros((3, 1)), np.array([0.0, 1.0, 0.0]), [3], ["q"], [["a", "b", "c"]])
    assert ranks_from_scores(qs, np.array([0.1, 0.1, 0.1]))[0] == 3


def test_hierarchical_f1_rewards_near_miss():
    t = [cat.resolve("Chargers & cables")]
    near = hierarchical_prf(t, [cat.resolve("Power banks")], cat)["hF1"]
    far = hierarchical_prf(t, [cat.resolve("Jackets & hoodies")], cat)["hF1"]
    assert near > far


def test_colours_and_verification():
    assert colours_in("Dark blue bag with grey strap") == ["navy", "grey"]
    assert answer_score("nasa", "NASA") > 0.9
    assert answer_score("a sticker", "NASA") < 0.5


def test_answer_stuffing_is_penalised():
    from smartfind.encoders import get_text
    te = get_text(cfg["models"]["text_baseline"])
    assert answer_score("it is blue", "blue", te) > 0.75                       # honest, with filler
    assert answer_score("the sticker says NOVA", "NOVA", te) > 0.75
    assert answer_score("red blue green black", "blue", te) < 0.5            # listing every colour
    assert answer_score("left or right side", "left side", te) < 0.75
    assert answer_score("CEDAR MAPLE OPAL", "CEDAR", te) < 0.75               # unrelated guesses
    assert answer_score("NOVA in red letters", "NOVA", te) > 0.75


def test_half_answer_fails():
    assert answer_score("red", "white and red") < 0.75
    assert answer_score("red and white", "white and red") > 0.75
    assert answer_score("whte and red", "white and red") > 0.75


def test_meaning_accepts_other_words_and_rejects_other_details():
    from smartfind.encoders import get_text
    from smartfind.verify import get_entailment
    te, nli = get_text(cfg["models"]["text_baseline"]), get_entailment(cfg["models"]["nli"])
    q, s = "What sticker is on the cap?", "a sticker of a cat on the cap"
    assert answer_score("kitten sticker on top", s, te, nli, q) > 0.75
    assert answer_score("dog sticker on the cap", s, te, nli, q) < 0.75
    assert answer_score("no", "no logo", te, nli, "Is there any logo on it?") > 0.75
    assert answer_score("there is a logo", "no logo", te, nli, "Is there any logo on it?") < 0.75
    assert answer_score("CEDAR MAPLE OPAL", "CEDAR", te, nli, "What brand is it?") < 0.75
    q = "What colour are the tags hanging from the top?"
    assert answer_score("the tags are white and red", "white and red", te, nli, q) > 0.75   # words from the question
    assert answer_score("red", "white and red", te, nli, q) < 0.75


def test_merge_text_lines_into_block():
    from smartfind.privacy import _merge_lines
    lines = [(150, 110, 250, 22), (150, 155, 200, 22), (150, 200, 230, 22)]
    assert _merge_lines(lines) == [(150, 110, 250, 112)]
    assert len(_merge_lines([(10, 10, 100, 20), (400, 300, 100, 20)])) == 2   # far apart: separate


def test_dedup_prf():
    r = pairwise_prf(["a", "a", "b", "b"], np.array([0, 0, 1, 1]))
    assert r["pair_F1"] == 1.0


def test_cut_out_crops_to_the_object_and_greys_the_rest():
    img = Image.new("RGB", (100, 100), (255, 0, 0))
    mask = np.zeros((100, 100), bool)
    mask[40:60, 40:50] = True
    a = np.asarray(apply_mask(img, mask))
    assert a.shape[0] < 100 and a.shape[1] < 100
    assert tuple(a[0, 0]) == (GREY, GREY, GREY)
    assert tuple(a[a.shape[0] // 2, a.shape[1] // 2]) == (255, 0, 0)


def test_unusable_mask_keeps_the_whole_photo():
    img = Image.new("RGB", (100, 100), (255, 0, 0))
    assert apply_mask(img, np.zeros((100, 100), bool)) is img
    assert apply_mask(img, np.ones((100, 100), bool)) is img
