from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "dbt_cruise_analytics" / "cruise_analytics.duckdb"
PROCESSED = ROOT / "data" / "processed"
TABLEAU = ROOT / "dashboards" / "tableau" / "exported_extracts"
POWERBI = ROOT / "dashboards" / "powerbi" / "exported_extracts"

MARTS = [
    "mart_executive_scorecard",
    "mart_revenue_management",
    "mart_finance_revenue",
    "mart_finance_revenue_waterfall_monthly",
    "mart_marketing_performance",
    "fct_occupancy_daily",
    "fct_revenue_recognition",
    "fct_booking_daily",
    "fct_campaign_performance",
]


def export_table(con: duckdb.DuckDBPyConnection, table: str, target_dir: Path) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{table}.csv"
    with TemporaryDirectory(dir=target_dir) as stage:
        pending = Path(stage) / target.name
        filename = pending.as_posix().replace("'", "''")
        identifier = table.replace('"', '""')
        con.execute(f"""COPY (SELECT * FROM "{identifier}") TO '{filename}' (HEADER, DELIMITER ',')""")
        pending.replace(target)


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Missing {DB_PATH}. Run dbt build first.")
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        available = {row[0] for row in con.execute("show tables").fetchall()}
        missing = [table for table in MARTS if table not in available]
        if missing:
            raise RuntimeError(f"Missing dbt mart tables: {missing}")
        for table in MARTS:
            for directory in (PROCESSED, TABLEAU, POWERBI):
                export_table(con, table, directory)
    print(f"Exported {len(MARTS)} governed BI extracts to data/processed, Tableau, and Power BI folders.")


if __name__ == "__main__":
    main()
