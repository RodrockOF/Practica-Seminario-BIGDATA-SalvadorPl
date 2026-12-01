"""Shared paths and settings for every script of the project."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DOWNLOAD_DIR = DATA_DIR / "download"
REVIEWS_PARQUET = DATA_DIR / "reviews.parquet"
PREDICTIONS_PARQUET = DATA_DIR / "predictions.parquet"
DATABASE_PATH = DATA_DIR / "analysis.duckdb"

DATASET = "srvmishra832/multilingual-amazon-reviews-6-languages"
# Pinned commit of the dataset: everybody analyses exactly the same files.
DATASET_REVISION = "190acc6408a383fcaed0578c105d688b720cd4f2"
DATASET_FILE = "data/train-00000-of-00001.parquet"
EXPECTED_ROWS = 1_200_000

# 1-5 star sentiment model trained on product reviews in en, nl, de, fr, it, es.
# Pinned commit, so predictions do not change if the author updates the model.
MODEL = "nlptown/bert-base-multilingual-uncased-sentiment"
MODEL_REVISION = "8f6f4e3a8f70be4b65d3a4a8762b6d781cda240d"

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")

# Legacy Windows consoles break on accented text.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def format_int(number):
    """Spanish thousands separator, e.g. 1.200.000."""
    return f"{number:,}".replace(",", ".")
