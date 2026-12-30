
import json
import time
import os
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
from dotenv import load_dotenv
import pandas as pd
from sqlalchemy import text

from backend.core.database import engine


# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

BASE_DIR = Path(os.getenv("PROJECT_DIR")) # type: ignore
INPUT_FILE = BASE_DIR / "evaluation" / "results_questions.json"
OUTPUT_CSV = BASE_DIR / "evaluation" / "azure_execution_results.csv"

RESULTS_DIR = Path("evaluation/azure_results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# QUERY EXECUTION
# ============================================================


def execute_query(engine, query_id, sql):

    start_time = time.perf_counter()
    try:
        with engine.connect() as connection:
            result = connection.execute(text(sql))
            if result.returns_rows:
                # Recuperar todos los registros
                rows = result.fetchall()
                columns = list(result.keys())
                df = pd.DataFrame(rows,columns=columns)
                # Guardar resultados completos
                output_file = ( RESULTS_DIR / f"{query_id}.csv")
                df.to_csv(output_file, index=False, encoding="utf-8-sig")
                returned_rows = len(df)

            else:
                returned_rows = 0
                output_file = None

        execution_time = (time.perf_counter() - start_time)

        return {
            "execution_status": "success",
            "execution_time_seconds": round(execution_time, 4),
            "returned_rows": returned_rows,
            "result_file": (str(output_file) if output_file else None),
            "error": None
        }

    except Exception as e:

        execution_time = (time.perf_counter() - start_time)

        return {
            "execution_status": "failed",
            "execution_time_seconds": round( execution_time, 4),
            "returned_rows": 0,
            "result_file": None,
            "error": str(e)
        }


# ============================================================
# MAIN EVALUATION
# ============================================================

def main():

    print("=" * 60)
    print("DATAMIND - AZURE SQL EXECUTION EVALUATION")
    print("=" * 60)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        evaluation_data = json.load(file)

    queries = evaluation_data["results"]

    # Test connection
    with engine.connect() as connection:
        database = connection.exec_driver_sql("SELECT DB_NAME()").scalar()
        print(f"Connected to database: {database}")

    results = []
    total = len(queries)

    for index, query_data in enumerate(queries, start=1):

        query_id = query_data.get("id")
        sql = query_data.get("sql")
        generation_status = query_data.get("status")
        print(f"\n[{index}/{total}] {query_id}")

        # Only execute queries that passed generation
        # and validation in the previous evaluation.
        if generation_status != "success" or not sql:
            results.append({
                "id": query_id,
                "question": query_data.get("question"),
                "generation_status": generation_status,
                "execution_status": "not_executed",
                "execution_time_seconds": None,
                "returned_rows_sample": 0,
                "error": "No valid SQL generated."
            })
            print("Skipped: no valid SQL.")
            continue

        execution = execute_query(engine, query_id, sql)

        record = {
            "id": query_id,
            "category": query_data.get("category"),
            "question": query_data.get("question"),
            "generation_status": generation_status,
            "execution_status": execution["execution_status"],
            "execution_time_seconds": execution["execution_time_seconds"],
            "returned_rows": execution["returned_rows"],
            "error": execution["error"]
        }

        results.append(record)

        print(
            f"Status: {execution['execution_status']} | "
            f"Time: {execution['execution_time_seconds']}s | "
            f"Rows sampled: {execution['returned_rows']}"
        )

        if execution["error"]:
            print(f"Error: {execution['error']}")

    engine.dispose()

    # ========================================================
    # SAVE RESULTS
    # ========================================================

    df = pd.DataFrame(results)

    df.to_csv(OUTPUT_CSV,index=False,encoding="utf-8-sig")
    successful = int((df["execution_status"] == "success").sum())
    failed = int( (df["execution_status"] == "failed").sum())
    skipped = int( (df["execution_status"] == "not_executed").sum())

    summary = {
        "run_at_utc": datetime.now( timezone.utc).isoformat(),
        "total_cases": total,
        "successful": successful,
        "failed": failed,
        "not_executed": skipped,
        "execution_success_rate": round( successful / total, 4) if total else 0,
        "average_execution_time_seconds": round(df["execution_time_seconds"].mean(), 4) if successful else None,
        "results": results
    }

    # ========================================================
    # SUMMARY
    # ========================================================

    print("\n" + "=" * 60)
    print("EXECUTION SUMMARY")
    print("=" * 60)

    print(f"Total queries: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Not executed: {skipped}")
    print(f"Execution success rate: {summary['execution_success_rate']:.2%}")
    print(f"Average execution time: {summary['average_execution_time_seconds']}s")


if __name__ == "__main__":
    main()
