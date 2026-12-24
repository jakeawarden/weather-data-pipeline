import pytest
from datetime import datetime, timezone
from transform import (
    convert_to_utc,
    validate_weather,
    transform_weather
)


@pytest.fixture
def valid_record():
    return {
        "city_name": "Minneapolis",
        "latitude": 44.9778,
        "longitude": -93.2650,
        "observed_at": datetime(
            2026, 12, 24, 15, 0,
            tzinfo=timezone.utc
        ),
        "temperature_c": -5.2,
        "humidity_pct": 65,
        "wind_speed_kph": 12.4
    }


@pytest.fixture
def raw_weather():
    return {
        "Minneapolis": {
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
    }

def test_convert_to_utc():
    # Arrange
    timestamp = "2026-12-03T14:45"
    timezone_name = "America/Chicago"

    # Act
    result = convert_to_utc(timestamp, timezone_name)

    # Assert
    expected = datetime(
        2026, 12, 3, 20, 45,
        tzinfo=timezone.utc
    )

    assert result == expected
    assert result.utcoffset().total_seconds() == 0


def test_summer_conversion():
    # Arrange
    timestamp = "2026-07-01T12:00"
    timezone_name = "America/Chicago"

    # Act
    result = convert_to_utc(timestamp, timezone_name)

    # Assert
    expected = datetime(
        2026, 7, 1, 17, 0,
        tzinfo=timezone.utc
    )

    assert result == expected
    assert result.utcoffset().total_seconds() == 0
    

def test_invalid_humidity(valid_record):
    valid_record['humidity_pct'] = 150

    assert validate_weather(valid_record) is False


@pytest.mark.parametrize("field, value", [
    ("humidity_pct", 150),
    ("humidity_pct", -5),
    ("latitude", 95),
    ("longitude", -190),
    ("temperature_c", -110),
    ("temperature_c", 80),
    ("wind_speed_kph", -10),
    ("city_name", ""),
    ("temperature_c", float("nan")),
    ("wind_speed_kph", float("inf"))
])
def test_invalid_weather(valid_record, field, value):
    valid_record[field] = value

    assert validate_weather(valid_record) is False


def test_transform_valid_weather(raw_weather):
    result = transform_weather(raw_weather)

    assert len(result) == 1

    record = result[0]

    assert record["city_name"] == "Minneapolis"
    assert record["temperature_c"] == -5.2
    assert record["humidity_pct"] == 65
    assert record["wind_speed_kph"] == 12.4
    assert record["latitude"] == 44.9778
    assert record["longitude"] == -93.2650

    assert record["observed_at"] == datetime(
        2026, 12, 24, 15, 0,
        tzinfo=timezone.utc
    )


def test_transform_missing_temperature(raw_weather):
    # Arrange
    del raw_weather["Minneapolis"]["current"]["temperature_2m"]

    # Act
    result = transform_weather(raw_weather)

    # Assert
    assert result == []


def test_transform_fractional_humidity(raw_weather):
    raw_weather['Minneapolis']['current']['relative_humidity_2m'] = 65.5

    result = transform_weather(raw_weather)

    assert result == []

def test_transform_empty_data():
    empty_dictionary = {}

    result = transform_weather(empty_dictionary)

    assert result == []