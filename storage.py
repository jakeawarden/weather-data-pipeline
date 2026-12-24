import json
from pathlib import Path
import logging


logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

def save_raw_data(data, filename):
    try:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        file_path = RAW_DIR / filename

        # saves the file given and puts the data into it
        with open(file_path, "w") as file:
            json.dump(data, file, indent=4)

        logger.info("Raw JSON file successfully saved.")

    except (OSError, TypeError) as error:
        logger.error('Failed to store raw data: %s', error)
        raise



def save_processed_data(data, filename):
    try:
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        # Create an empty list for serializable records
        records = []
        # Iterate through the transformed records
        for x in data:
            data_copy = x.copy()
            data_copy['observed_at'] = x['observed_at'].isoformat()
            records.append(data_copy)

        # Construct the file path inside data/processed/
        file_path = PROCESSED_DIR / filename
        # Open the file and save the new list using json.dump()
        with open(file_path, "w") as file:
            json.dump(records, file, indent=4)

        logger.info("Processed JSON file successfully saved.")

    except (OSError, TypeError) as error:
        logger.error('Failed to save processed data: %s', error)
        raise
