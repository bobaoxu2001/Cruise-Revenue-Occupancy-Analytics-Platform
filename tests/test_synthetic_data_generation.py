from scripts import generate_synthetic_cruise_data as generator
from scripts import validate_generated_data as validator


def test_synthetic_generation_and_validation(tmp_path, monkeypatch):
    # Never rewrite a developer's data or dbt seeds when running pytest.
    for name in ("RAW_DIR", "SEED_DIR", "SAMPLE_DIR"):
        monkeypatch.setattr(generator, name, tmp_path / name)
    monkeypatch.setattr(validator, "RAW", generator.RAW_DIR)
    generator.main()
    validator.main()
    assert (generator.RAW_DIR / "reservations.csv").exists()
    assert (generator.SEED_DIR / "reservations.csv").exists()
