import pytest
import main

from unittest.mock import patch
from botocore.exceptions import ClientError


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
    successful_upload_response = {
        "ResponseMetadata": {
            "HTTPStatusCode": 200
        }
    }

    with (
        patch("main.extract_weather") as mock_extract,
        patch("main.save_raw_data") as mock_raw,
        patch("main.save_processed_data") as mock_processed,
        patch("main.load_weather_data") as mock_load,
        patch("main.upload_raw_data") as mock_upload_raw,
        patch("main.upload_processed_data") as mock_upload_processed
    ):

        mock_extract.return_value = fake_weather
        mock_upload_raw.return_value = successful_upload_response
        mock_upload_processed.return_value = successful_upload_response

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
        assert result["raw cloud upload"] == "SUCCESS"
        assert result["processed cloud upload"] == "SUCCESS"

        mock_upload_raw.assert_called_once()
        mock_upload_processed.assert_called_once()

        assert mock_extract.call_count == 6
        assert mock_raw.call_count == 1
        assert mock_processed.call_count == 1
        assert mock_load.call_count == 1

        raw_data, raw_filename = mock_upload_raw.call_args.args
        processed_data, processed_filename = mock_upload_processed.call_args.args

        assert isinstance(raw_data, dict)
        assert len(raw_data) == 6
        assert raw_filename.endswith(".json")

        assert isinstance(processed_data, list)
        assert len(processed_data) == 6
        assert processed_filename.endswith(".jsonl")

        assert raw_data == mock_raw.call_args.args[0]
        assert processed_data == mock_processed.call_args.args[0]


def test_pipeline_partial_success(fake_weather):

    # Arrange
    successful_upload_response = {
        "ResponseMetadata": {
            "HTTPStatusCode": 200
        }
    }

    with (
        patch("main.extract_weather") as mock_extract,
        patch("main.save_raw_data") as mock_raw,
        patch("main.save_processed_data") as mock_processed,
        patch("main.load_weather_data") as mock_load,
        patch("main.upload_raw_data") as mock_upload_raw,
        patch("main.upload_processed_data") as mock_upload_processed
    ):
        mock_extract.side_effect = [
            None,
            fake_weather,
            fake_weather,
            fake_weather,
            fake_weather,
            fake_weather
        ]

        mock_upload_raw.return_value = successful_upload_response
        mock_upload_processed.return_value = successful_upload_response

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
        assert result["raw cloud upload"] == "SUCCESS"
        assert result["processed cloud upload"] == "SUCCESS"

        mock_upload_raw.assert_called_once()
        mock_upload_processed.assert_called_once()

        assert mock_extract.call_count == 6
        assert mock_raw.call_count == 1
        assert mock_processed.call_count == 1
        assert mock_load.call_count == 1



def test_pipeline_no_data(fake_weather):

    # Arrange
    successful_upload_response = {
        "ResponseMetadata": {
            "HTTPStatusCode": 200
        }
    }

    with (
        patch("main.extract_weather") as mock_extract,
        patch("main.save_raw_data") as mock_raw,
        patch("main.save_processed_data") as mock_processed,
        patch("main.load_weather_data") as mock_load,
        patch("main.upload_raw_data") as mock_upload_raw,
        patch("main.upload_processed_data") as mock_upload_processed
    ):

        mock_extract.return_value = None
        mock_upload_raw.return_value = successful_upload_response
        mock_upload_processed.return_value = successful_upload_response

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
        assert result["raw cloud upload"] == "SKIPPED"
        assert result["processed cloud upload"] == "SKIPPED"

        mock_upload_raw.assert_not_called()
        mock_upload_processed.assert_not_called()

        assert mock_extract.call_count == 6
        assert mock_raw.call_count == 1
        assert mock_processed.call_count == 1
        assert mock_load.call_count == 0


def test_pipeline_raw_upload_failure(fake_weather):

    # Arrange
    successful_upload_response = {
        "ResponseMetadata": {
            "HTTPStatusCode": 200
        }
    }

    with (
        patch("main.extract_weather") as mock_extract,
        patch("main.save_raw_data") as mock_raw,
        patch("main.save_processed_data") as mock_processed,
        patch("main.load_weather_data") as mock_load,
        patch("main.upload_raw_data") as mock_upload_raw,
        patch("main.upload_processed_data") as mock_upload_processed
    ):

        mock_extract.return_value = fake_weather

        mock_upload_raw.side_effect = ClientError(
            {
                "Error": {
                    "Code": "AccessDenied",
                    "Message": "Access denied"
                }
            },
            "PutObject"
        )

        mock_upload_processed.return_value = successful_upload_response

        mock_load.return_value = {
            "inserted": 6,
            "skipped": 0
        }

        # Act
        result = main.run_pipeline()

        # Assert
        assert result["pipeline status"] == "PARTIAL_SUCCESS"
        assert result["cities requested"] == 6
        assert result["extraction successes"] == 6
        assert result["extraction failures"] == 0
        assert result["valid observations"] == 6
        assert result["rejected observations"] == 0
        assert result["inserted observations"] == 6
        assert result["skipped duplicates"] == 0
        assert result["raw cloud upload"] == "FAILED"
        assert result["processed cloud upload"] == "SUCCESS"

        mock_upload_raw.assert_called_once()
        mock_upload_processed.assert_called_once()

        assert mock_extract.call_count == 6
        assert mock_raw.call_count == 1
        assert mock_processed.call_count == 1
        assert mock_load.call_count == 1


def test_pipeline_processed_upload_failure(fake_weather):

    # Arrange
    successful_upload_response = {
        "ResponseMetadata": {
            "HTTPStatusCode": 200
        }
    }

    with (
        patch("main.extract_weather") as mock_extract,
        patch("main.save_raw_data") as mock_raw,
        patch("main.save_processed_data") as mock_processed,
        patch("main.load_weather_data") as mock_load,
        patch("main.upload_raw_data") as mock_upload_raw,
        patch("main.upload_processed_data") as mock_upload_processed
    ):

        mock_extract.return_value = fake_weather

        mock_upload_raw.return_value = successful_upload_response

        mock_upload_processed.side_effect = ClientError(
            {
                "Error": {
                    "Code": "AccessDenied",
                    "Message": "Access denied"
                }
            },
            "PutObject"
        )

        mock_load.return_value = {
            "inserted": 6,
            "skipped": 0
        }

        # Act
        result = main.run_pipeline()

        # Assert
        assert result["pipeline status"] == "PARTIAL_SUCCESS"
        assert result["cities requested"] == 6
        assert result["extraction successes"] == 6
        assert result["extraction failures"] == 0
        assert result["valid observations"] == 6
        assert result["rejected observations"] == 0
        assert result["inserted observations"] == 6
        assert result["skipped duplicates"] == 0
        assert result["raw cloud upload"] == "SUCCESS"
        assert result["processed cloud upload"] == "FAILED"

        mock_upload_raw.assert_called_once()
        mock_upload_processed.assert_called_once()

        assert mock_extract.call_count == 6
        assert mock_raw.call_count == 1
        assert mock_processed.call_count == 1
        assert mock_load.call_count == 1


def test_observations_rejected(fake_weather):

    # Arrange
    successful_upload_response = {
        "ResponseMetadata": {
            "HTTPStatusCode": 200
        }
    }

    fake_weather["current"]["relative_humidity_2m"] = 150

    with (
        patch("main.extract_weather") as mock_extract,
        patch("main.save_raw_data") as mock_raw,
        patch("main.save_processed_data") as mock_processed,
        patch("main.load_weather_data") as mock_load,
        patch("main.upload_raw_data") as mock_upload_raw,
        patch("main.upload_processed_data") as mock_upload_processed
    ):

        mock_extract.return_value = fake_weather
        mock_upload_raw.return_value = successful_upload_response
        mock_upload_processed.return_value = successful_upload_response

        # Act
        result = main.run_pipeline()

        # Assert
        assert result["pipeline status"] == "NO_DATA"
        assert result["cities requested"] == 6
        assert result["extraction successes"] == 6
        assert result["extraction failures"] == 0
        assert result["valid observations"] == 0
        assert result["rejected observations"] == 6
        assert result["inserted observations"] == 0
        assert result["skipped duplicates"] == 0
        assert result["raw cloud upload"] == "SUCCESS"
        assert result["processed cloud upload"] == "SKIPPED"

        mock_upload_raw.assert_called_once()
        mock_upload_processed.assert_not_called()

        assert mock_extract.call_count == 6
        assert mock_raw.call_count == 1
        assert mock_processed.call_count == 1
        assert mock_load.call_count == 0

        assert mock_processed.call_args.args[0] == []


def test_pipeline_unexpected_http_response(fake_weather):

    # Arrange
    successful_upload_response = {
        "ResponseMetadata": {
            "HTTPStatusCode": 200
        }
    }

    failed_upload_response = {
        "ResponseMetadata": {
            "HTTPStatusCode": 500
        }
    }

    with (
        patch("main.extract_weather") as mock_extract,
        patch("main.save_raw_data") as mock_raw,
        patch("main.save_processed_data") as mock_processed,
        patch("main.load_weather_data") as mock_load,
        patch("main.upload_raw_data") as mock_upload_raw,
        patch("main.upload_processed_data") as mock_upload_processed
    ):

        mock_extract.return_value = fake_weather

        mock_upload_raw.return_value = successful_upload_response
        mock_upload_processed.return_value = failed_upload_response

        mock_load.return_value = {
            "inserted": 6,
            "skipped": 0
        }

        # Act
        result = main.run_pipeline()

        # Assert
        assert result["pipeline status"] == "PARTIAL_SUCCESS"
        assert result["cities requested"] == 6
        assert result["extraction successes"] == 6
        assert result["extraction failures"] == 0
        assert result["valid observations"] == 6
        assert result["rejected observations"] == 0
        assert result["inserted observations"] == 6
        assert result["skipped duplicates"] == 0
        assert result["raw cloud upload"] == "SUCCESS"
        assert result["processed cloud upload"] == "FAILED"

        mock_upload_raw.assert_called_once()
        mock_upload_processed.assert_called_once()

        assert mock_extract.call_count == 6
        assert mock_raw.call_count == 1
        assert mock_processed.call_count == 1
        assert mock_load.call_count == 1