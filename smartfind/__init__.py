"""SmartFind: hierarchy-aware multimodal retrieval for campus lost-and-found (AIML version)."""
import os

# The hf_xet download backend stalls on some networks (it did on the dev laptop); plain HTTPS works.
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

__version__ = "0.1.0"
