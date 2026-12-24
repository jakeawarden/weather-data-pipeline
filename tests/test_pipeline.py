import pytest
import main

from unittest.mock import patch


@pytest.fixture
def fake_weather():
    return {
        "latitude": 44.9778,
        "longitude": -93.2650,
        "timezone": "America/Chicago",
        "current": {
            "time": "2026-12-24T09:00",
            "temperature_2m": -5.2,
            "relative_humidity_2m": 65,
            "wind_speed_10m": 12.4
        }
    }


def test_pipeline_success(fake_weather):

    # Arrange
    with (
        patch("main.extract_weather") as mock_extract,
        patch("main.save_raw_data") as mock_raw,
        patch("main.save_processed_data") as mock_processed,
        patch("main.load_weather_data") as mock_load
    ):

        mock_extract.return_value = fake_weather

        mock_load.return_value = {
            "inserted": 6,
            "skipped": 0
        }

        # Act
        result = main.run_pipeline()

        # Assert
        assert result["pipeline status"] == "SUCCESS"
        assert result["cities requested"] == 6
        assert result["extraction successes"] == 6
        assert result["extraction failures"] == 0
        assert result["valid observations"] == 6
        assert result["inserted observations"] == 6
        assert result["skipped duplicates"] == 0

        assert mock_extract.call_count == 6
        assert mock_raw.call_count == 1
        assert mock_processed.call_count == 1
        assert mock_load.call_count == 1


def test_pipeline_partial_success(fake_weather):

    # Arrange
    with (
        patch("main.extract_weather") as mock_extract,
        patch("main.save_raw_data") as mock_raw,
        patch("main.save_processed_data") as mock_processed,
        patch("main.load_weather_data") as mock_load
    ):
        mock_extract.side_effect = [
            None,
            fake_weather,
            fake_weather,
            fake_weather,
            fake_weather,
            fake_weather
        ]

        mock_load.return_value = {
            "inserted": 5,
            "skipped": 0
        }

        # Act
        result = main.run_pipeline()

        # Assert
        assert result["pipeline status"] == "PARTIAL_SUCCESS"
        assert result["cities requested"] == 6
        assert result["extraction successes"] == 5
        assert result["extraction failures"] == 1
        assert result["valid observations"] == 5
        assert result["inserted observations"] == 5
        assert result["skipped duplicates"] == 0

        assert mock_extract.call_count == 6
        assert mock_raw.call_count == 1
        assert mock_processed.call_count == 1
        assert mock_load.call_count == 1



def test_pipeline_no_data(fake_weather):

    # Arrange
    with (
        patch("main.extract_weather") as mock_extract,
        patch("main.save_raw_data") as mock_raw,
        patch("main.save_processed_data") as mock_processed,
        patch("main.load_weather_data") as mock_load
    ):

        mock_extract.return_value = None

        # Act
        result = main.run_pipeline()

        # Assert
        assert result["pipeline status"] == "NO_DATA"
        assert result["cities requested"] == 6
        assert result["extraction successes"] == 0
        assert result["extraction failures"] == 6
        assert result["valid observations"] == 0
        assert result["inserted observations"] == 0
        assert result["skipped duplicates"] == 0

        assert mock_extract.call_count == 6
        assert mock_raw.call_count == 1
        assert mock_processed.call_count == 1
        assert mock_load.call_count == 0