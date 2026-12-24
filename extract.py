import requests
import logging
import time


logger = logging.getLogger(__name__)

# extracts the wanted weather metrics from given city (lat, long)
def extract_weather(latitude, longitude):
    url = 'https://api.open-meteo.com/v1/forecast'

    # parameters for http request
    http_parameters = {
        'latitude': latitude,
        'longitude': longitude,
        'current': 'temperature_2m,relative_humidity_2m,wind_speed_10m',
        'timezone': 'America/Chicago'
    }

    max_attempts = 3
    base_delay = 1
    retryable_status_codes = {500, 502, 503, 504}

    for attempt in range(1, max_attempts + 1):

        try:
            # records the response from the API
            logger.debug("API Request is being sent.")
            response = requests.get(url, params=http_parameters, timeout=10)

            # puts the json weather response into the data_dictionary if the HTTP status is 200
            if response.status_code == 200:
                logger.debug("HTTP request succeeded.")
                return response.json()

            elif response.status_code in retryable_status_codes:
                logger.warning("Retryable HTTP failure: %s", response.status_code)

            else:
                logger.warning("HTTP request unsuccessful: %s", response.status_code)
                return None

        except requests.exceptions.Timeout:
            logger.warning("HTTP request timed out.")

        except requests.exceptions.ConnectionError:
            logger.warning("Network connection could not be established")

        except requests.exceptions.JSONDecodeError:
            logger.warning("Response could not be decoded as a JSON")
            return None

        except requests.exceptions.RequestException:
            logger.warning("Could not complete HTTP request")
            return None

        if attempt < max_attempts:
            delay = base_delay * (2 ** (attempt - 1))
            logger.info("Retrying HTTP request in %s second(s)", delay)
            time.sleep(delay)

    logger.warning("All %s HTTP request attempts failed.", max_attempts)
    return None
