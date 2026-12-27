import duckdb
import pytest

from scripts import export_bi_extracts as exporter
from scripts import local_duckdb_smoke_build as smoke


def test_failed_check_keeps_previous_database(tmp_path, monkeypatch):
    db = tmp_path / "previous.duckdb"
    db.write_bytes(b"previous")
    monkeypatch.setattr(smoke, "DB_PATH", db)
    monkeypatch.setattr(smoke, "SEED_DIR", tmp_path / "team's seeds")
    smoke.SEED_DIR.mkdir()
    (smoke.SEED_DIR / "sample.csv").write_text("id\n1\n")
    monkeypatch.setattr(smoke, "SEEDS", ["sample"])
    monkeypatch.setattr(smoke, "MODEL_ORDER", [])
    monkeypatch.setattr(smoke, "TEST_DIR", tmp_path)
    (tmp_path / "gate.sql").write_text("SELECT * FROM sample")
    with pytest.raises(AssertionError, match="gate.sql=1"):
        smoke.main()
    assert db.read_bytes() == b"previous"


def test_export_handles_apostrophe_and_failed_refresh(tmp_path):
    directory = tmp_path / "team's exports"
    with duckdb.connect() as con:
        con.execute("CREATE TABLE sample AS SELECT 1 AS id")
        exporter.export_table(con, "sample", directory)
        con.execute("DROP TABLE sample")
        with pytest.raises(duckdb.Error):
            exporter.export_table(con, "sample", directory)
    assert (directory / "sample.csv").read_text().splitlines() == ["id", "1"]
