import json
import storage
from datetime import datetime, timezone


def test_save_raw_data(tmp_path, monkeypatch):
    # Arrange
    raw_dir = tmp_path / "raw"

    monkeypatch.setattr(storage, "RAW_DIR", raw_dir)

    data = {"Minneapolis": {"temperature": -5.2}}
    filename = "test_weather.json"

    # Act
    storage.save_raw_data(data, filename)

    # Assert
    file_path = raw_dir / filename

    assert file_path.exists()

    with open(file_path, "r") as file:
        saved_data = json.load(file)

    assert saved_data == data

def test_save_processed_data(tmp_path, monkeypatch):
    # Arrange
    records = [
        {
            "city_name": "Minneapolis",
            "observed_at": datetime(
                2026, 12, 24, 15, 0,
                tzinfo=timezone.utc
            ),
            "temperature_c": -5.2
        }
    ]

    processed_dir = tmp_path / "processed"

    monkeypatch.setattr(
        storage, "PROCESSED_DIR", processed_dir
    )

    filename = "test_processed.json"

    # Act
    storage.save_processed_data(records, filename)

    # Assert
    file_path = processed_dir / filename

    assert file_path.exists()

    with open(file_path, "r") as file:
        saved_data = json.load(file)

    assert len(saved_data) == 1
    assert saved_data[0]["city_name"] == "Minneapolis"
    assert saved_data[0]["temperature_c"] == -5.2
    assert saved_data[0]["observed_at"] == "2026-12-24T15:00:00+00:00"

    assert isinstance(records[0]["observed_at"], datetime)