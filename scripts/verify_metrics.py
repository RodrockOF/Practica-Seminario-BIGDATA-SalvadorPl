"""
Independent check of the headline metrics, WITHOUT SQL.

Reads the two Parquet files with pyarrow (only the small numeric columns, never the text),
recomputes accuracy, ±1 and MAE per language with numpy, and compares them with
results/11_acierto_por_idioma.csv. If any figure differs by more than 0,01 points, it fails.

Usage:
    uv run scripts/verify_metrics.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import PREDICTIONS_PARQUET, REVIEWS_PARQUET, ROOT


def main():
    reviews = pq.read_table(REVIEWS_PARQUET, columns=["row_id", "language", "stars"]).to_pandas()
    predictions = pq.read_table(PREDICTIONS_PARQUET, columns=["row_id", "pred_stars"]).to_pandas()
    merged = reviews.merge(predictions, on="row_id", how="inner", validate="one_to_one")
    if len(merged) != len(reviews):
        sys.exit(f"[FALLO] {len(reviews)} reseñas pero {len(merged)} con predicción")

    error = merged["pred_stars"].astype(int) - merged["stars"].astype(int)
    merged["exacto"] = error == 0
    merged["a_1"] = error.abs() <= 1
    merged["abs_error"] = error.abs()
    mine = merged.groupby("language").agg(resenas=("row_id", "size"), exacto=("exacto", "mean"),
                                          a_1=("a_1", "mean"), mae=("abs_error", "mean"))
    mine.loc["TOTAL"] = [len(merged), merged["exacto"].mean(), merged["a_1"].mean(), merged["abs_error"].mean()]

    sql = pd.read_csv(ROOT / "results" / "11_acierto_por_idioma.csv").set_index("idioma")
    failures = 0
    print("idioma  n        exacto(py) exacto(sql)  ±1(py)  ±1(sql)  mae(py) mae(sql)")
    for language, row in mine.iterrows():
        ref = sql.loc[language]
        values = [(100 * row.exacto, ref.pct_exacto), (100 * row.a_1, ref.pct_a_1_estrella), (row.mae, ref.mae)]
        ok = all(abs(round(a, 3 if i == 2 else 2) - b) < 0.011 for i, (a, b) in enumerate(values))
        ok = ok and int(row.resenas) == int(ref.resenas)
        failures += not ok
        print(f"{language:6}  {int(row.resenas):7}  {values[0][0]:9.2f}  {values[0][1]:9.2f}  "
              f"{values[1][0]:6.2f}  {values[1][1]:6.2f}  {values[2][0]:7.3f}  {values[2][1]:7.3f}  "
              f"{'OK' if ok else 'NO CUADRA'}")
    print("\nCOINCIDE CON EL SQL" if failures == 0 else f"\n{failures} idioma(s) no cuadran")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
