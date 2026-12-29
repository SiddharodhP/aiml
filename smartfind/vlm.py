"""Small vision-language model for (a) a short caption of each finder photo and (b) writing the
owner-check question about a detail visible only in the private photo (objective 6).

Default model: SmolVLM-256M-Instruct (runs on CPU). Swap for Qwen2-VL-2B / LLaVA in config.yaml
if you have a GPU; the prompts below stay the same."""
from __future__ import annotations

import re
from functools import lru_cache

import torch

from .encoders import DEVICE, load_image

CAPTION_PROMPT = ("Describe this lost-and-found item in one short sentence: what it is, its colour, "
                  "brand and any stickers, text or marks.")
# Small VLMs answer short direct questions far more reliably than they follow output templates
# (SmolVLM-256M copied the example answer). So: 1) read visible text with a direct question;
# 2) only if there is none, ask for a free-form question about another detail.
TEXT_PROMPT = "What word is written on this?"
QUESTION_PROMPT = ("Write one short question about a small detail of this item that only its owner "
                   "would know, then the answer. Use the format Q: ... A: ...")
_NO_TEXT = {"none", "no", "no text", "nothing", "n/a", "there is no text", "no writing"}


class VLM:
    def __init__(self, name: str):
        from transformers import AutoModelForImageTextToText, AutoProcessor
        self.processor = AutoProcessor.from_pretrained(name)
        ip = getattr(self.processor, "image_processor", None)
        if DEVICE == "cpu" and ip is not None and hasattr(ip, "do_image_splitting"):
            ip.do_image_splitting = False   # SmolVLM tiles images into ~13 crops by default: far too slow on CPU
        dtype = torch.bfloat16 if DEVICE == "cuda" else torch.float32
        self.model = AutoModelForImageTextToText.from_pretrained(name, dtype=dtype).to(DEVICE).eval()

    @torch.no_grad()
    def ask(self, image, prompt: str, max_new_tokens: int = 60) -> str:
        img = load_image(image)
        img.thumbnail((512, 512))
        messages = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": prompt}]}]
        text = self.processor.apply_chat_template(messages, add_generation_prompt=True)
        inputs = self.processor(text=text, images=[img], return_tensors="pt").to(DEVICE)
        out = self.model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
        ans = self.processor.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
        return ans.strip()

    def caption(self, image) -> str:
        return self.ask(image, CAPTION_PROMPT, 50)

    def owner_question(self, private_image) -> tuple[str, str] | None:
        """Returns (question, answer) or None if the model's reply could not be used
        (the finder should then type the question and answer themselves)."""
        text = self.ask(private_image, TEXT_PROMPT, 20).strip(" .\"'")
        if text and text.lower() not in _NO_TEXT and len(text) <= 60:
            return "What is written on the item (sticker, label or engraving)?", text
        reply = self.ask(private_image, QUESTION_PROMPT, 60)
        m = re.search(r"Q:\s*(.+?)\s*A:\s*(.+)", reply, re.S | re.I)
        if m:
            q, a = m.group(1).strip(), m.group(2).strip().splitlines()[0].strip()
            if len(a) > 1 and "<" not in q + a and q.endswith("?"):
                return q, a
        return None


@lru_cache(maxsize=1)
def get_vlm(name: str) -> VLM:
    return VLM(name)
