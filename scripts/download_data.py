"""
Download the full train split (1.200.000 reviews) and build the DuckDB database.

Output (data/, never uploaded to GitHub):
    data/reviews.parquet     the dataset with a numeric row_id
    data/analysis.duckdb     database with the table `reviews`

Usage:
    uv run scripts/download_data.py
"""

import sys
import time
from pathlib import Path

import duckdb
from huggingface_hub import hf_hub_download

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (
    DATABASE_PATH,
    DATASET,
    DATASET_FILE,
    DATASET_REVISION,
    DOWNLOAD_DIR,
    EXPECTED_ROWS,
    REVIEWS_PARQUET,
    format_int,
)


def main():
    start = time.time()
    print(f"Descargando {DATASET} ({DATASET_FILE}, unos 205 MB, solo la primera vez)...")
    source = Path(
        hf_hub_download(DATASET, DATASET_FILE, repo_type="dataset", revision=DATASET_REVISION, local_dir=DOWNLOAD_DIR)
    )

    # row_id follows the order of the original file, so it is the same on every machine.
    duckdb.sql(f"""
        COPY (
            SELECT row_number() OVER () AS row_id, *
            FROM read_parquet('{source.as_posix()}')
        ) TO '{REVIEWS_PARQUET.as_posix()}' (FORMAT parquet, COMPRESSION zstd)
    """)

    if DATABASE_PATH.exists():
        DATABASE_PATH.unlink()
    with duckdb.connect(str(DATABASE_PATH)) as connection:
        connection.sql(f"CREATE TABLE reviews AS SELECT * FROM read_parquet('{REVIEWS_PARQUET.as_posix()}')")
        rows = connection.sql("SELECT count(*) FROM reviews").fetchall()[0][0]
        columns = len(connection.sql("DESCRIBE reviews").fetchall())

    print(f"Tabla `reviews`: {format_int(rows)} filas, {columns} columnas ({time.time() - start:.0f} s)")
    if rows != EXPECTED_ROWS:
        sys.exit(f"[FALLO] Se esperaban {format_int(EXPECTED_ROWS)} filas. Revisa la descarga.")
    print("Siguiente paso: uv run scripts/classify_reviews.py")


if __name__ == "__main__":
    main()
