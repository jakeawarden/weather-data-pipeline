from unittest.mock import Mock

from load import (
    get_or_create_city,
    insert_weather_observation
)

from datetime import datetime, timezone


def test_create_new_city():
    # Arrange
    cursor = Mock()
    cursor.fetchone.return_value = (7,)

    # Act
    result = get_or_create_city(
        cursor,
        "Chicago",
        41.8781,
        -87.6298
    )

    # Assert
    assert result == 7
    assert cursor.execute.call_count == 1


def test_get_existing_city():
    # Arrange
    cursor = Mock()

    cursor.fetchone.side_effect = [
        None,
        (7,)
    ]

    # Act
    result = get_or_create_city(
        cursor,
        "Chicago",
        41.8781,
        -87.6298
    )

    # Assert
    assert result == 7
    assert cursor.execute.call_count == 2


def test_insert_observation():
    # Arrange
    cursor = Mock()
    cursor.fetchone.return_value = (12,)

    record = {
        "observed_at": datetime(
            2026, 12, 24, 15, 0,
            tzinfo=timezone.utc
        ),
        "temperature_c": -5.2,
        "humidity_pct": 65,
        "wind_speed_kph": 12.4
    }

    # Act
    result = insert_weather_observation(
        cursor, 7, record
    )

    # Assert
    assert result == 12
    assert cursor.execute.call_count == 1


def test_duplicate_observation():
    # Arrange
    cursor = Mock()
    cursor.fetchone.return_value = None

    record = {
        "observed_at": datetime(
            2026, 12, 24, 15, 0,
            tzinfo=timezone.utc
        ),
        "temperature_c": -5.2,
        "humidity_pct": 65,
        "wind_speed_kph": 12.4
    }

    # Act
    result = insert_weather_observation(
        cursor, 7, record
    )

    # Assert
    assert result is None
    assert cursor.execute.call_count == 1