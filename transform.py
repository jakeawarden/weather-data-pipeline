from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import math
import logging


logger = logging.getLogger(__name__)

# formats the data from the weather json


def transform_weather(weather_dictionary):
    logger.debug("Data transformation beginning.")
    transformed_data = []

    # gives the given weather dictionary consistent labels and data types
    for key, value in weather_dictionary.items():
        try:
            # catch humidity type errors
            humidity = float(value["current"]["relative_humidity_2m"])
            if not humidity.is_integer():
                raise ValueError("Humidity must be an integer.")

            temp_dictionary = {
                "city_name": str(key),
                "latitude": float(value["latitude"]),
                "longitude": float(value["longitude"]),
                "observed_at": convert_to_utc(value["current"]["time"], value['timezone']),
                "temperature_c": float(value["current"]["temperature_2m"]),
                "humidity_pct": int(humidity),
                "wind_speed_kph": float(value["current"]["wind_speed_10m"]),
            }
        # Catches errors and raises a message
        except (KeyError, ValueError, TypeError, OverflowError, ZoneInfoNotFoundError) as error:
            logger.warning("Data cleaning failed for %s: %s", key, error)
            continue

        # checks if the inputted dictionary is valid
        if validate_weather(temp_dictionary):
            transformed_data.append(temp_dictionary)
        else:
            logger.warning("Imported data not valid for %s", key)
            continue
    logger.info("Data transformation of %s records complete", len(transformed_data))
    return transformed_data


# converts the timestamp to utc
def convert_to_utc(timestamp, timezone_name):

    parsed_time = datetime.fromisoformat(timestamp)

    local_time = parsed_time.replace(tzinfo=ZoneInfo(timezone_name))
    utc_time = local_time.astimezone(timezone.utc)

    return utc_time

# Ensures data consistency and correctness
def validate_weather(record):

    # list of all fields that are numeric
    numeric_fields = [
        "latitude",
        "longitude",
        "temperature_c",
        "humidity_pct",
        "wind_speed_kph"
    ]

    # checks if the field is numeric
    for x in numeric_fields:
        value = record[x]
        if not math.isfinite(value):
            return False

    if not record['city_name'].strip():
        return False
    if record['latitude'] < -90 or record['latitude'] > 90:
        return False
    if record['longitude'] < -180 or record['longitude'] > 180:
        return False
    if record['temperature_c'] < -100 or record['temperature_c'] > 70:
        return False
    if record['humidity_pct'] < 0 or record['humidity_pct'] > 100:
        return False
    if record['wind_speed_kph'] < 0:
        return False
    #verify observed_at is of datetime class
    if not isinstance(record['observed_at'], datetime):
        return False

    if record['observed_at'].utcoffset() != timedelta(0):
        return False

    return True

