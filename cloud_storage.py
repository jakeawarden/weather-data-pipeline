import boto3
import os
import logging
import json
from dotenv import load_dotenv
from botocore.exceptions import ClientError, BotoCoreError
logger = logging.getLogger(__name__)

def get_s3_client():
    load_dotenv()

    profile = os.getenv("AWS_PROFILE")
    region = os.getenv("AWS_REGION")

    logger.info("Creating s3 session")
    s3_session = boto3.Session(profile_name=profile)

    client = s3_session.client("s3", region_name=region)

    return client


def upload_to_s3(data, object_key):
    load_dotenv()

    bucket_name = os.getenv("S3_BUCKET_NAME")

    if not bucket_name:
        logger.error("Bucket name could not be found")
        raise ValueError("S3_BUCKET_NAME is not configured")
    else:
        try:
            client = get_s3_client()
            logger.info("Upload in process")
            response = client.put_object(Bucket=bucket_name, Key=object_key, Body=data.encode("utf-8"))
            logger.info("Upload was a success")
            return response

        except (ClientError, BotoCoreError):
            logger.exception("AWS error encountered.")
            raise


def upload_raw_data(weather_data, filename):
    serialized_data = json.dumps(weather_data, indent=4)

    object_key = f"raw/{filename}"

    response = upload_to_s3(serialized_data, object_key)

    return response


def upload_processed_data(records, filename):
    serialized_records = []

    for record in records:
        record_copy = record.copy()
        record_copy["observed_at"] = record_copy["observed_at"].isoformat()
        json_record = json.dumps(record_copy)

        serialized_records.append(json_record)

    line_strings = "\n".join(serialized_records) + "\n"

    object_key = f"processed/{filename}"
    response = upload_to_s3(line_strings, object_key)

    return response




if __name__ == "__main__":
    from datetime import datetime, timezone

    logging.basicConfig(level=logging.INFO)

    test_records = [
        {
            "city_name": "Minneapolis",
            "latitude": 44.9778,
            "longitude": -93.2650,
            "observed_at": datetime(2026, 12, 27, 18, 0,
                                    tzinfo=timezone.utc),
            "temperature_c": -5.2,
            "humidity_pct": 65,
            "wind_speed_kph": 12.4
        },
        {
            "city_name": "Chicago",
            "latitude": 41.8781,
            "longitude": -87.6298,
            "observed_at": datetime(2026, 12, 27, 18, 0,
                                    tzinfo=timezone.utc),
            "temperature_c": -2.8,
            "humidity_pct": 72,
            "wind_speed_kph": 15.3
        }
    ]

    response = upload_processed_data(
        test_records, "processed_test.jsonl"
    )

    print(response["ResponseMetadata"]["HTTPStatusCode"])
    print(type(test_records[0]["observed_at"]))