"""
Predict 1-5 stars from the review text with a Hugging Face model, for EVERY review.

The model never sees the real stars: it reads only `review_body`. The prediction is saved
next to the real label so the queries in queries/ can measure the error.

Output:
    data/predictions.parquet   row_id, pred_stars, confidence, expected_stars, n_tokens, truncated
    table `predictions` in data/analysis.duckdb

Usage:
    uv run scripts/classify_reviews.py                 # all 1.200.000 reviews (GPU: ~15-30 min)
    uv run scripts/classify_reviews.py --limit 2000    # quick test on a seeded random sample
    uv run scripts/classify_reviews.py --check-precision 20000
        # classify a seeded random sample in fp16 and in fp32 and report how many predictions differ

Interrupted? Run it again: finished chunks in data/predictions_parts/ are reused.
"""

import argparse
import shutil
import sys
import time
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import torch
from tqdm import tqdm
from transformers import AutoModelForSequenceClassification, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (
    DATA_DIR,
    DATABASE_PATH,
    MODEL,
    MODEL_REVISION,
    PREDICTIONS_PARQUET,
    REVIEWS_PARQUET,
    format_int,
)

PARTS_DIR = DATA_DIR / "predictions_parts"
MAX_TOKENS = 512          # model limit; longer texts are truncated (flag `truncated`)
CHUNK = 50_000            # rows per checkpoint file


def load_texts(sample=None, seed=42):
    """Only the columns the model needs (stars only to score test runs), in row_id order.

    With `sample`, a seeded random sample: the file is SORTED by language and stars, so the first
    N rows are all German 1-star reviews and would give a misleading accuracy.
    """
    source = f"read_parquet('{REVIEWS_PARQUET.as_posix()}')"
    if sample:
        source = f"(SELECT * FROM {source} USING SAMPLE reservoir({int(sample)} ROWS) REPEATABLE ({seed}))"
    return duckdb.sql(f"SELECT row_id, review_body, stars FROM {source} ORDER BY row_id").df()


def predict(frame, tokenizer, model, device, fp16, batch_size):
    """Return a DataFrame with one prediction per row of `frame` (same order)."""
    texts = frame["review_body"].fillna("").tolist()
    encoded = tokenizer(texts, truncation=False, add_special_tokens=True)["input_ids"]
    lengths = np.array([len(ids) for ids in encoded])
    # Sorting by length keeps padding (wasted work) to a minimum; results are put back in order.
    order = np.argsort(lengths, kind="stable")
    probs = np.zeros((len(texts), 5), dtype=np.float32)

    with torch.inference_mode():
        for start in range(0, len(order), batch_size):
            idx = order[start:start + batch_size]
            batch = [encoded[i][:MAX_TOKENS - 1] + [tokenizer.sep_token_id] if lengths[i] > MAX_TOKENS
                     else encoded[i] for i in idx]
            padded = tokenizer.pad({"input_ids": batch}, return_tensors="pt").to(device)
            with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=fp16):
                logits = model(**padded).logits
            probs[idx] = torch.softmax(logits.float(), dim=-1).cpu().numpy()

    stars = np.arange(1, 6)
    return pd.DataFrame({
        "row_id": frame["row_id"].to_numpy(),
        "pred_stars": (probs.argmax(axis=1) + 1).astype("int8"),
        "confidence": probs.max(axis=1).round(4),
        "expected_stars": (probs @ stars).round(3),
        "n_tokens": lengths.astype("int32"),
        "truncated": lengths > MAX_TOKENS,
    })


def load_model(device):
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=MODEL_REVISION)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL, revision=MODEL_REVISION).to(device).eval()
    return tokenizer, model


def check_precision(n, device, batch_size):
    """How many predictions change between fp16 (fast) and fp32 (exact)?"""
    frame = load_texts(n)
    tokenizer, model = load_model(device)
    half = predict(frame, tokenizer, model, device, True, batch_size)
    full = predict(frame, tokenizer, model, device, False, batch_size)
    differ = int((half["pred_stars"] != full["pred_stars"]).sum())
    print(f"fp16 vs fp32 sobre {format_int(len(frame))} reseñas al azar (semilla 42): "
          f"{format_int(differ)} predicciones distintas ({100 * differ / len(frame):.3f} %)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--limit", type=int, help="classify only N random reviews, seed 42 (test run)")
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--fp32", action="store_true", help="full precision (slower; default is fp16 on GPU)")
    parser.add_argument("--check-precision", type=int, metavar="N")
    args = parser.parse_args()

    if not REVIEWS_PARQUET.exists():
        sys.exit("Faltan los datos. Ejecuta antes: uv run scripts/download_data.py")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    fp16 = device.type == "cuda" and not args.fp32
    print(f"Dispositivo: {torch.cuda.get_device_name(0) if device.type == 'cuda' else 'CPU (lento: horas)'}"
          f" | precisión: {'fp16' if fp16 else 'fp32'} | modelo: {MODEL}@{MODEL_REVISION[:7]}")

    if args.check_precision:
        check_precision(args.check_precision, device, args.batch_size)
        return

    frame = load_texts(args.limit)
    tokenizer, model = load_model(device)
    start = time.time()

    if args.limit:
        result = predict(frame, tokenizer, model, device, fp16, args.batch_size)
        out = DATA_DIR / "predictions_test.parquet"
        result.to_parquet(out, index=False)
        accuracy = (result["pred_stars"].to_numpy() == frame["stars"].to_numpy()).mean()
        print(f"Prueba: {format_int(len(result))} reseñas al azar en {time.time() - start:.0f} s "
              f"({len(result) / (time.time() - start):.0f}/s). Aciertos exactos: {accuracy:.1%}. "
              f"Guardado en {out.name} (no se carga en la base).")
        return

    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    chunks = range(0, len(frame), CHUNK)
    for number, offset in enumerate(tqdm(chunks, desc="Bloques de 50.000", unit="bloque")):
        part = PARTS_DIR / f"part_{number:03d}.parquet"
        if part.exists():
            continue
        predict(frame.iloc[offset:offset + CHUNK], tokenizer, model, device, fp16, args.batch_size).to_parquet(
            part, index=False)

    with duckdb.connect(str(DATABASE_PATH)) as connection:
        connection.sql(f"""
            COPY (SELECT * FROM read_parquet('{PARTS_DIR.as_posix()}/part_*.parquet') ORDER BY row_id)
            TO '{PREDICTIONS_PARQUET.as_posix()}' (FORMAT parquet, COMPRESSION zstd)
        """)
        connection.sql("DROP TABLE IF EXISTS predictions")
        connection.sql(f"CREATE TABLE predictions AS SELECT * FROM read_parquet('{PREDICTIONS_PARQUET.as_posix()}')")
        rows = connection.sql("SELECT count(*) FROM predictions").fetchall()[0][0]
    shutil.rmtree(PARTS_DIR)

    print(f"Tabla `predictions`: {format_int(rows)} filas en {(time.time() - start) / 60:.1f} min")
    if rows != len(frame):
        sys.exit(f"[FALLO] Hay {format_int(len(frame))} reseñas y {format_int(rows)} predicciones.")
    print("Siguiente paso: uv run scripts/reproduce.py")


if __name__ == "__main__":
    main()
