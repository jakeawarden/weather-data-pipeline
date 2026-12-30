import pytest
import json
from datetime import datetime, timezone
from unittest.mock import patch
from botocore.exceptions import ClientError

from cloud_storage import (
    get_s3_client,
    upload_to_s3,
    upload_raw_data,
    upload_processed_data
)


def test_get_s3_client(monkeypatch):

    monkeypatch.setenv("AWS_PROFILE", "test-profile")
    monkeypatch.setenv("AWS_REGION", "us-east-2")

    with patch("cloud_storage.load_dotenv"):
        with patch("cloud_storage.boto3.Session") as mock_session:
            mock_session_instance = mock_session.return_value
            mock_client = mock_session_instance.client.return_value

            result = get_s3_client()

            mock_session.assert_called_once_with(profile_name="test-profile")

            mock_session_instance.client.assert_called_once_with(
                "s3",
                region_name="us-east-2"
            )

            assert result is mock_client


def test_upload_to_s3_success(monkeypatch):
    monkeypatch.setenv("S3_BUCKET_NAME", "test-bucket")

    data = '{"test": true}'
    object_key = "raw/test.json"

    mock_response = {
        "ResponseMetadata": {"HTTPStatusCode": 200}
    }

    with patch("cloud_storage.load_dotenv"):
        with patch("cloud_storage.get_s3_client") as mock_get_client:
            mock_client = mock_get_client.return_value

            mock_client.put_object.return_value = mock_response
            result = upload_to_s3(data, object_key)

            mock_get_client.assert_called_once()
            mock_client.put_object.assert_called_once_with(
                Bucket="test-bucket",
                Key=object_key,
                Body=data.encode("utf-8")
            )

            assert result == mock_response


def test_upload_to_s3_missing_bucket(monkeypatch):
    monkeypatch.delenv("S3_BUCKET_NAME", raising=False)

    with patch("cloud_storage.load_dotenv"):
        with patch("cloud_storage.get_s3_client") as mock_get_client:
            with pytest.raises(ValueError):
                upload_to_s3('{"test": true}', "raw/test.json")

            mock_get_client.assert_not_called()


def test_upload_to_s3_aws_error(monkeypatch):
    monkeypatch.setenv("S3_BUCKET_NAME", "test-bucket")

    error = ClientError(
        {
            "Error": {
                "Code": "AccessDenied",
                "Message": "Access Denied"
            }
        },
        "PutObject"
    )

    with patch("cloud_storage.load_dotenv"):
        with patch("cloud_storage.get_s3_client") as mock_get_client:
            mock_client = mock_get_client.return_value
            mock_client.put_object.side_effect = error
            with pytest.raises(ClientError) as exc_info:
                upload_to_s3('{"test": true}', "raw/test.json")

            assert exc_info.value.response["Error"]["Code"] == "AccessDenied"

            mock_client.put_object.assert_called_once()


def test_upload_raw_data_serialization():
    weather_data = {
        "Chicago": {
            "current": {
                "temperature_2m": -5.2
            }
        }
    }

    with patch("cloud_storage.upload_to_s3") as mock_upload:
        upload_raw_data(weather_data, "test.json")
        mock_upload.assert_called_once()
        args = mock_upload.call_args.args
        uploaded_data = args[0]
        decoded_data = json.loads(uploaded_data)
        assert isinstance(uploaded_data, str)
        assert decoded_data == weather_data


def test_upload_raw_data_object_key():
    weather_data = {"Chicago": {"temperature": -5.2}}
    filename = "weather_test.json"

    with patch("cloud_storage.upload_to_s3") as mock_upload:
        upload_raw_data(weather_data, filename)

        args = mock_upload.call_args.args
        object_key = args[1]

        assert object_key == "raw/weather_test.json"
        mock_upload.assert_called_once()


def test_upload_processed_data_json_lines():
    records = [
        {
            "city_name": "Chicago",
            "observed_at": datetime(
                2026, 12, 27, 18, 0,
                tzinfo=timezone.utc
            ),
            "temperature_c": -5.2
        },
        {
            "city_name": "Minneapolis",
            "observed_at": datetime(
                2026, 12, 27, 18, 0,
                tzinfo=timezone.utc
            ),
            "temperature_c": -8.4
        }
    ]

    with patch("cloud_storage.upload_to_s3") as mock_upload:
        upload_processed_data(records, "test.jsonl")
        args = mock_upload.call_args.args

        uploaded_data = args[0]
        object_key = args[1]

        lines = uploaded_data.splitlines()
        assert len(lines) == 2

        first_record = json.loads(lines[0])
        second_record = json.loads(lines[1])

        assert first_record["city_name"] == "Chicago"
        assert first_record["temperature_c"] == -5.2

        assert second_record["city_name"] == "Minneapolis"
        assert second_record["temperature_c"] == -8.4

        expected_timestamp = "2026-12-27T18:00:00+00:00"

        assert first_record["observed_at"] == expected_timestamp
        assert second_record["observed_at"] == expected_timestamp

        assert object_key == "processed/test.jsonl"

        mock_upload.assert_called_once()


def test_upload_processed_data_preserves_original():
    original_timestamp = datetime(
        2026, 12, 27, 18, 0,
        tzinfo=timezone.utc
    )

    records = [
        {
            "city_name": "Chicago",
            "observed_at": original_timestamp,
            "temperature_c": -5.2
        }
    ]

    with patch("cloud_storage.upload_to_s3") as mock_upload:
        upload_processed_data(records, "test_processed.jsonl")

        assert isinstance(records[0]["observed_at"], datetime)

        assert records[0]["observed_at"] == original_timestamp
