import json
from datetime import datetime
from pathlib import Path
from load import load_weather_data
from main import city_data
from datetime import timedelta

if __name__ == "__main__":

    file_path = Path("data/processed/processed_2026-12-22_14-26-22.json")

    with open(file_path, "r") as file:
        records = json.load(file)

        for item in records:
            timestamp = item['observed_at']
            converted = datetime.fromisoformat(timestamp)
            item['observed_at'] = converted
            print(type(records[0]["observed_at"]))



        for i in range(0,4):
            results = load_weather_data(records, city_data)
            print(f"{i}, {results}")
            assert results["inserted"] + results["skipped"] == len(records)
            print("All idempotency assertions passed.")


# from main import run_pipeline
#
# results = run_pipeline()
#
# assert isinstance(results, dict)
#
# assert results["cities requested"] == 6
#
# assert (results['cities requested'] == results['extraction successes']
#         + results['extraction failures'])
#
# assert (results['extraction successes'] == results['valid observations']
#         + results['rejected observations'])
#
# assert (results['valid observations'] == results['inserted observations']
#         + results['skipped duplicates'])
#
# assert results['execution time (seconds)'] > 0
#
# assert (results['pipeline status'] == 'NO_DATA' or
#         results['pipeline status'] == 'PARTIAL_SUCCESS' or
#         results['pipeline status'] == 'SUCCESS')
#
# print('all assertions passed.')

