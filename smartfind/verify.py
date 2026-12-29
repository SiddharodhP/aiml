"""Owner check: compare the claimant's answer with the stored hidden-detail answer.

Two ways to match, and the better one counts:
* Spelling: words of the answer match words of the stored answer, allowing small slips
  ("whte and red"). Every key word of the stored answer must be there: "red" alone does not
  pass for "white and red".
* Meaning (when a key word was said differently, or nothing extra was added): a small entailment (NLI) model checks that the answer, read with the question, says
  what the stored answer says. This accepts other words for the same thing ("kitten sticker on
  top" for "a sticker of a cat on the cap") and rejects a different detail ("dog sticker").

Defences against guessing:
* Competing guesses: an answer that lists several alternatives ("red blue green black" for a
  colour question) is penalised. Each extra word close in meaning to a key word of the stored
  answer halves the score, except one per key word the answer left out (that word is a
  replacement: "kitten" for "cat"). Ordinary filler ("the sticker says") is not penalised.
* Long answers are rejected outright (MAX_WORDS) and an item locks after MAX_FAILED wrong claims
  (enforced in pipeline.SmartFind.claim).
"""
from __future__ import annotations

import re
from functools import lru_cache

import numpy as np
from rapidfuzz import fuzz

MAX_WORDS = 12
MAX_FAILED = 3
COMPETING_SIM = 0.4   # MiniLM cosine: other colours ~0.7, numbers ~0.68, left/right 0.41; "sticker" vs "nova" 0.18
SPELLING_MATCH = 80   # rapidfuzz ratio for "same word, small slip" (ceder/cedar 80, nikson/niksun 83)

_STOP = {"a", "an", "the", "it", "is", "of", "on", "with", "and", "my", "its", "there", "was", "has", "in",
         "i", "think", "maybe", "or", "that", "this", "at", "to", "be", "are", "were", "have", "had", "they",
         "them", "their", "these", "those", "some", "so", "very", "just"}
# Words that describe the kind of answer rather than being an alternative answer.
_GENERIC = {"colour", "color", "coloured", "colored", "sticker", "label", "written", "says", "say", "word", "words",
            "text", "logo", "name", "side", "front", "back", "top", "bottom", "inside", "outside", "lid", "cap",
            "small", "big", "little", "number", "letters", "mark", "near", "corner", "one"}


def _tokens(s: str) -> list[str]:
    s = re.sub(r"[^a-z0-9 ]", " ", s.lower())
    return [w for w in s.split() if w not in _STOP]


def _key_words(st: list[str]) -> list[str]:
    """Words of the stored answer that carry the detail; generic words only if nothing else is left."""
    keys = [w for w in dict.fromkeys(st) if w not in _GENERIC]
    return keys or list(dict.fromkeys(st))


def _spelled(w: str, words: list[str]) -> bool:
    return max(fuzz.ratio(w, x) for x in words) >= SPELLING_MATCH


class EntailmentChecker:
    """Cross-encoder NLI model: P(answer entails stored answer), both read as answers to the question."""

    def __init__(self, name: str):
        from sentence_transformers import CrossEncoder
        self.model = CrossEncoder(name, device="cpu")
        labels = {v.lower(): int(k) for k, v in self.model.config.id2label.items()}
        self.entail = labels["entailment"]

    def __call__(self, question: str, given: str, stored: str) -> float:
        q = question.strip()
        p = self.model.predict([(f"{q} {given.strip()}.", f"{q} {stored.strip()}.")], apply_softmax=True)
        return float(p[0][self.entail])


@lru_cache(maxsize=2)
def get_entailment(name: str) -> EntailmentChecker | None:
    try:
        return EntailmentChecker(name)
    except Exception as e:  # noqa: BLE001  (no model: fall back to spelling + similarity only)
        print("entailment model unavailable, owner check uses spelling only:", e)
        return None


def answer_score(given: str, stored: str, text_encoder=None, entailment=None, question: str = "") -> float:
    """0..1: the better of the spelling match and the meaning match, times guessing penalties."""
    gt, st = _tokens(given), _tokens(stored)
    if not gt or not st:
        return 0.0
    g, s = " ".join(gt), " ".join(st)
    keys = _key_words(st)
    missing = [w for w in keys if not _spelled(w, gt)]
    coverage = 1 - len(missing) / len(keys)
    fz = fuzz.token_set_ratio(g, s) / 100.0
    # Words repeated from the question ("the TAGS are white and red") are not extra guesses.
    asked = set(_tokens(question))
    extras = [w for w in dict.fromkeys(gt) if w not in _GENERIC and w not in asked and not _spelled(w, st)]
    if text_encoder is None:
        spell = fz * coverage
        return spell * min(1.0, 4 / len(extras)) if len(extras) > 4 else spell
    E = text_encoder.encode_texts([g, s] + extras + keys)
    sem = float(np.clip(E[0] @ E[1], 0, 1))
    spell = (0.6 * fz + 0.4 * sem) * coverage
    n_close = 0
    if extras:
        ex, kv = E[2:2 + len(extras)], E[2 + len(extras):]
        n_close = int(((ex @ kv.T).max(axis=1) >= COMPETING_SIM).sum())
    n_comp = max(0, n_close - len(missing))       # one replacement allowed per key word left out
    # Unrelated extra words are allowed once ("NOVA in red"), then cost 20% each ("CEDAR MAPLE OPAL").
    n_unrelated = len(extras) - n_close
    # Meaning counts when a key word was said differently, or when nothing extra was added ("no" for
    # "no logo"). It cannot rescue extra guesses around a correct word ("CEDAR MAPLE OPAL").
    meaning = 0.0
    if entailment is not None and (missing or n_unrelated == 0):
        meaning = entailment(question, given, stored)
    return max(spell, meaning) * (0.5 ** n_comp) * (0.8 ** max(0, n_unrelated - 1))


def check_owner(given: str, stored: str, threshold: float, text_encoder=None, entailment=None,
                question: str = "") -> tuple[bool, float]:
    if len(given.split()) > MAX_WORDS:
        return False, 0.0
    sc = answer_score(given, stored, text_encoder, entailment, question)
    return sc >= threshold, sc
