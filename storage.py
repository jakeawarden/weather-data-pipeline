import json

def save_raw_data(data, filename):
    file_path = f"data/raw/{filename}"

    # saves the file given and puts the data into it
    with open(file_path, "w") as file:
        json.dump(data, file, indent=4)

def save_processed_data(data, filename):
    # Create an empty list for serializable records
    records = []
    # Iterate through the transformed records
    for x in data:
        data_copy = x.copy()
        data_copy['observed_at'] = x['observed_at'].isoformat()
        records.append(data_copy)

    # Construct the file path inside data/processed/
    file_path = f"data/processed/{filename}"
    # Open the file and save the new list using json.dump()
    with open(file_path, "w") as file:
        json.dump(records, file, indent=4)