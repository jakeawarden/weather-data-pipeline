import pytest
import requests
import extract

from unittest.mock import Mock, patch


def test_extract_success():
    # Arrange
    fake_data = {
        "latitude": 44.9778,
        "longitude": -93.2650,
        "current": {
            "temperature_2m": -5.2
        }
    }

    fake_response = Mock()
    fake_response.status_code = 200
    fake_response.json.return_value = fake_data

    # Act
    with patch("extract.requests.get") as mock_get:
        mock_get.return_value = fake_response

        result = extract.extract_weather(
            44.9778, -93.2650
        )

        # Assert
        assert result == fake_data
        assert mock_get.call_count == 1



def test_extract_bad_response():
    # Arrange
    fake_data = {
        "latitude": 44.9778,
        "longitude": -93.2650,
        "current": {
            "temperature_2m": -5.2
        }
    }

    fake_response = Mock()
    fake_response.status_code = 400
    fake_response.json.return_value = fake_data

    # Act
    with patch("extract.requests.get") as mock_get:
        mock_get.return_value = fake_response

        result = extract.extract_weather(
            44.9778, -93.2650
        )

        # Assert
        assert result == None
        assert mock_get.call_count == 1


def test_extract_server_error():
    # Arrange
    fake_response = Mock()
    fake_response.status_code = 503

    # Act
    with patch("extract.requests.get") as mock_get:
        with patch("extract.time.sleep") as mock_sleep:

            mock_get.return_value = fake_response

            result = extract.extract_weather(
                44.9778, -93.2650
            )

            # Assert
            assert result is None
            assert mock_get.call_count == 3
            assert mock_sleep.call_count == 2
            assert mock_sleep.call_args_list[0].args == (1,)
            assert mock_sleep.call_args_list[1].args == (2,)



def test_extract_retry_success():
    fake_response = Mock()
    fake_response.status_code = 503

    successful_response = Mock()
    successful_response.status_code = 200

    fake_data = {
        "current": {
            "temperature_2m": -5.2
        }
    }

    successful_response.json.return_value = fake_data

    with patch("extract.requests.get") as mock_get:
        with patch("extract.time.sleep") as mock_sleep:

            mock_get.side_effect = [
                fake_response,
                successful_response
            ]

            result = extract.extract_weather(44.9778, -93.2650)

            assert result == fake_data
            assert mock_get.call_count == 2
            assert mock_sleep.call_count == 1
            assert mock_sleep.call_args_list[0].args == (1,)