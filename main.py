from extract import extract_weather
from storage import save_raw_data, save_processed_data
from datetime import datetime
from transform import transform_weather
from load import load_weather_data
from cloud_storage import upload_raw_data, upload_processed_data
from botocore.exceptions import ClientError, BotoCoreError
import time
import logging
import sys


logger = logging.getLogger(__name__)

# cities we want data from
city_data = [
    {
        'city_name': 'Minneapolis',
        'latitude': 44.9778,
        'longitude': -93.2650,
    },
    {
        'city_name': 'Chicago',
        'latitude': 41.8781,
        'longitude': -87.6298,
    },
    {
        'city_name': 'Dallas',
        'latitude': 32.7767,
        'longitude': -96.7970,
    },
    {
        'city_name': 'Winona',
        'latitude': 44.0499,
        'longitude': -91.6393,
    },
    {
        'city_name': 'Houston',
        'latitude': 29.7604,
        'longitude': -95.3698,
    },
    {
        'city_name': 'Kansas City',
        'latitude': 39.0997,
        'longitude': -94.5786,
    },
]


def run_pipeline():
    logger.info("Pipeline started")
    starting_time = time.perf_counter()

    weather_data = {}

    for city in city_data:
        new = extract_weather(city['latitude'], city['longitude'])
        if new is not None:
            weather_data[city['city_name']] = new
        else:
            logger.warning('Data extraction failed for %s', city['city_name'])

    current_time = datetime.now()
    formatted_time = current_time.strftime("%Y-%m-%d_%H-%M-%S")

    raw_filename = f"weather_{formatted_time}.json"
    processed_filename = f"processed_{formatted_time}.json"

    save_raw_data(weather_data, raw_filename)

    transformed_data = transform_weather(weather_data)

    save_processed_data(transformed_data, processed_filename)

    if not transformed_data:
        logger.warning("No valid weather observation to load")
        loaded_weather_results = {
            "inserted": 0,
            "skipped": 0
        }
    else:
        loaded_weather_results = load_weather_data(transformed_data, city_data)

    raw_upload_status = 'SKIPPED'
    processed_upload_status = 'SKIPPED'

    if weather_data:
        try:
            response = upload_raw_data(weather_data, raw_filename)
            response_code = response["ResponseMetadata"]["HTTPStatusCode"]
            if response_code == 200:
                raw_upload_status = "SUCCESS"
            else:
                raw_upload_status = "FAILED"
                logger.error("Unexpected S3 response: %s", response_code)
        except (ClientError, BotoCoreError, ValueError) as error:
            logger.exception(f"Error occured during raw upload: {error}")
            raw_upload_status = "FAILED"

    cloud_processed_filename = f"processed_{formatted_time}.jsonl"
    if transformed_data:
        try:
            processed_response = upload_processed_data(transformed_data, cloud_processed_filename)
            processed_response_code = processed_response["ResponseMetadata"]["HTTPStatusCode"]
            if processed_response_code == 200:
                processed_upload_status = "SUCCESS"
            else:
                processed_upload_status = "FAILED"
                logger.error("Unexpected S3 response: %s", processed_response_code)
        except (ClientError, BotoCoreError, ValueError) as error:
            logger.exception(f"Error occured during processed upload: {error}")
            processed_upload_status = "FAILED"

    ending_time = time.perf_counter()
    elapsed_time = ending_time - starting_time

    cities_requested = len(city_data)
    extraction_successes = len(weather_data)
    extraction_failures = cities_requested - extraction_successes

    valid_observations = len(transformed_data)
    rejected_observations = extraction_successes - valid_observations

    inserted_observations = loaded_weather_results['inserted']
    skipped_duplicates = loaded_weather_results['skipped']

    if valid_observations == 0:
        pipeline_status = "NO_DATA"
    elif (
            extraction_failures > 0
            or rejected_observations > 0
            or raw_upload_status == "FAILED"
            or processed_upload_status == "FAILED"
    ):
        pipeline_status = "PARTIAL_SUCCESS"
    else:
        pipeline_status = "SUCCESS"

    pipeline_summary = {
        "pipeline status": pipeline_status,
        "cities requested": cities_requested,
        "extraction successes": extraction_successes,
        "extraction failures": extraction_failures,
        "valid observations": valid_observations,
        "rejected observations": rejected_observations,
        "inserted observations": inserted_observations,
        "skipped duplicates": skipped_duplicates,
        "raw cloud upload": raw_upload_status,
        "processed cloud upload": processed_upload_status,
        "execution time (seconds)": elapsed_time,
    }



    for key, value in pipeline_summary.items():
        if isinstance(value, float):
            print(f"{key:<27}: {value:.2f}")
        else:
            print(f"{key:<27}: {value}")

    logger.info("Pipeline Finished")
    return pipeline_summary


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    try:
        run_pipeline()

    except Exception:
        logger.exception("Pipeline status: FAILED")
        sys.exit(1)
