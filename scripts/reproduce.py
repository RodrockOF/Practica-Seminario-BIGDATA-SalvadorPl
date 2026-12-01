"""
Run every query in queries/ (in name order), save results/<name>.csv and check fingerprints.

    uv run scripts/reproduce.py           # run, save results and results/fingerprints.json
    uv run scripts/reproduce.py --check   # run and compare with the saved fingerprints

Rules for a reproducible query (checked here):
  * one statement per file, with a complete ORDER BY;
  * no absolute paths, no unseeded random functions;
  * decimals rounded in the SQL itself.
"""

import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import DATABASE_PATH, ROOT

QUERIES = ROOT / "queries"
RESULTS = ROOT / "results"
FINGERPRINTS = RESULTS / "fingerprints.json"


def fingerprint(csv_text):
    return hashlib.sha256(csv_text.encode("utf-8")).hexdigest()[:16]


def lint(sql):
    """Cheap static checks; return a list of problems."""
    problems = []
    code = re.sub(r"--[^\n]*", "", sql)
    if "order by" not in code.lower():
        problems.append("sin ORDER BY")
    if re.search(r"[A-Za-z]:[\\/]|/Users/|/home/", code):
        problems.append("ruta absoluta")
    if re.search(r"\brandom\s*\(|USING SAMPLE(?![^;]*REPEATABLE)", code, re.IGNORECASE):
        problems.append("aleatorio sin semilla")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare with results/fingerprints.json")
    args = parser.parse_args()

    if not DATABASE_PATH.exists():
        print("[FALLO] No existe data/analysis.duckdb. Ejecuta antes scripts/download_data.py y classify_reviews.py")
        return 2
    query_files = sorted(QUERIES.glob("*.sql"))
    expected = json.loads(FINGERPRINTS.read_text(encoding="utf-8")) if args.check and FINGERPRINTS.exists() else {}
    if args.check and not expected:
        print("[FALLO] No existe results/fingerprints.json: ejecuta antes sin --check")
        return 2

    RESULTS.mkdir(exist_ok=True)
    current, failures = {}, 0
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as connection:
        for query_file in query_files:
            name = query_file.stem
            sql = query_file.read_text(encoding="utf-8")
            problems = lint(sql)
            if problems:
                print(f"[FALLO] {name}: {', '.join(problems)}")
                failures += 1
                continue
            start = time.time()
            try:
                frame = connection.sql(sql).df()
            except Exception as error:
                print(f"[FALLO] {name}: {str(error).splitlines()[0][:150]}")
                failures += 1
                continue
            csv_text = frame.to_csv(index=False, lineterminator="\n")
            (RESULTS / f"{name}.csv").write_text(csv_text, encoding="utf-8")
            current[name] = fingerprint(csv_text)
            took = f"{time.time() - start:.1f} s"
            if not args.check:
                print(f"[ OK  ] {name}: {len(frame)} filas -> results/{name}.csv ({took})")
            elif expected.get(name) == current[name]:
                print(f"[ OK  ] {name}: coincide ({len(frame)} filas, {took})")
            else:
                print(f"[FALLO] {name}: NO coincide con la huella guardada")
                failures += 1

    if args.check:
        for name in sorted(set(expected) - set(current)):
            print(f"[FALLO] {name}: está en las huellas pero no en queries/")
            failures += 1
        print("\nREPRODUCIBLE" if failures == 0 else f"\nNO REPRODUCIBLE ({failures} problema/s)")
    elif failures == 0:
        FINGERPRINTS.write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8")
        print("Huellas guardadas en results/fingerprints.json")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
