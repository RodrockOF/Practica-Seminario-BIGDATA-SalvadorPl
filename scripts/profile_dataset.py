"""
Profile a table: rows, columns, types, % nulls, % empty strings, distinct values and an example.

Usage:
    uv run scripts/profile_dataset.py                       # table reviews
    uv run scripts/profile_dataset.py --table predictions
    uv run scripts/profile_dataset.py --md results/profile_reviews.md
"""

import argparse
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import DATABASE_PATH, format_int


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--table", default="reviews")
    parser.add_argument("--md", help="also save the profile as Markdown")
    args = parser.parse_args()

    if not DATABASE_PATH.exists():
        sys.exit("No existe data/analysis.duckdb. Ejecuta antes: uv run scripts/download_data.py")

    with duckdb.connect(str(DATABASE_PATH), read_only=True) as connection:
        table = args.table
        rows = connection.sql(f"SELECT count(*) FROM {table}").fetchall()[0][0]
        columns = connection.sql(f"DESCRIBE {table}").fetchall()
        lines = [f"# Perfil de `{table}`", "", f"- Filas: **{format_int(rows)}**", f"- Columnas: **{len(columns)}**", "",
                 "| Columna | Tipo | % nulos | % vacíos | Distintos | Ejemplo |", "|---|---|---|---|---|---|"]
        for name, column_type, *_ in columns:
            is_text = column_type == "VARCHAR"
            empty = f"count(*) FILTER (trim(\"{name}\") = '')" if is_text else "0"
            nulls, empties, distinct = connection.sql(
                f'SELECT count(*) - count("{name}"), {empty}, approx_count_distinct("{name}") FROM {table}'
            ).fetchall()[0]
            sample = connection.sql(
                f'SELECT "{name}" FROM {table} WHERE "{name}" IS NOT NULL ORDER BY row_id LIMIT 1').fetchall()
            example = str(sample[0][0])[:40].replace("|", "/").replace("\n", " ") if sample else ""
            lines.append(f"| {name} | {column_type} | {100 * nulls / rows:.3f} % | {100 * empties / rows:.3f} % "
                         f"| ~{format_int(distinct)} | `{example}` |")

    text = "\n".join(lines)
    print(text)
    if args.md:
        Path(args.md).write_text(text + "\n", encoding="utf-8")
        print(f"\nGuardado en {args.md}")


if __name__ == "__main__":
    main()
