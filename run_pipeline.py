import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
ETL_DIR = BASE_DIR / "etl"

PYTHON = sys.executable

PIPELINE_STAGES = [
    ("Generate Raw Data", "generate_data.py"),
    ("Validate Raw Data", "validate_data.py"),
    ("Transform Data", "transform_data.py"),
    ("Validate Transformed Data", "validate_transformed_data.py"),
    ("Clean Data", "clean_data.py"),
    ("Validate Cleaned Data", "validate_cleaned_data.py"),
    ("Load Data into PostgreSQL", "load_data.py"),
    ("Validate PostgreSQL Database", "validate_database.py")
]


# ==========================================
# 2. PIPELINE EXECUTION
# ==========================================

def run_pipeline():

    print("\n" + "=" * 55)
    print("             NEXUS ETL PIPELINE")
    print("=" * 55)

    start_time = time.time()
    pipeline_start = datetime.now()

    print("Started at:", pipeline_start.strftime("%Y-%m-%d %H:%M:%S"))

    results = []

    for index, (stage_name, script_name) in enumerate(PIPELINE_STAGES, start=1):

        script_path = ETL_DIR / script_name

        print("\n" + "-" * 55)
        print(f"STAGE {index}: {stage_name}")
        print("-" * 55)

        stage_start = time.time()

        try:

            subprocess.run(
                [PYTHON, str(script_path)],
                check=True,
                cwd=BASE_DIR
            )

            duration = time.time() - stage_start

            results.append((stage_name, "SUCCESS", duration))

            print(f"\n{stage_name} completed successfully.")
            print(f"Execution time: {duration:.2f} seconds")

        except subprocess.CalledProcessError as error:

            duration = time.time() - stage_start

            results.append((stage_name, "FAILED", duration))

            print(f"\nPIPELINE FAILED AT: {stage_name}")
            print("Exit code:", error.returncode)

            break

        except Exception as error:

            duration = time.time() - stage_start

            results.append((stage_name, "FAILED", duration))

            print(f"\nPIPELINE ERROR: {error}")

            break

    # ==========================================
    # 3. EXECUTION SUMMARY
    # ==========================================

    total_time = time.time() - start_time

    print("\n" + "=" * 55)
    print("             PIPELINE SUMMARY")
    print("=" * 55)

    for stage_name, status, duration in results:

        print(
            f"{stage_name:<35} | "
            f"{status:<8} | "
            f"{duration:.2f}s"
        )

    completed = sum(
        1 for _, status, _ in results
        if status == "SUCCESS"
    )

    print("\nStages completed:", completed, "/", len(PIPELINE_STAGES))
    print(f"Total execution time: {total_time:.2f} seconds")

    if completed == len(PIPELINE_STAGES):

        print("\nNEXUS ETL PIPELINE COMPLETED SUCCESSFULLY")

    else:

        print("\nNEXUS ETL PIPELINE FAILED")

        sys.exit(1)


# ==========================================
# 4. ENTRY POINT
# ==========================================

if __name__ == "__main__":
    run_pipeline()
