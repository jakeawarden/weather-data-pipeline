from extract import extract_weather
from storage import save_raw_data, save_processed_data
from datetime import datetime
from transform import transform_weather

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

# where we will store the wanted extracted data
weather_data = {}

for city in city_data:

    new = extract_weather(city['latitude'], city['longitude'])
    if new is not None:
        weather_data[city['city_name']] = new
    else:
        print(f'data extraction failed for {city['city_name']}')

# below commented lines are for testing if weather data gets populated
# print(weather_data)
# print(len(weather_data))

# formatting for the end of the filename
current_time = datetime.now()
formatted_time = current_time.strftime("%Y-%m-%d_%H-%M-%S")


# puts the weather data dictionary into a real .json file
save_raw_data(weather_data, f"weather_{formatted_time}.json")

# standardizes the data by formatting and ensuring correct data type
transformed_data = transform_weather(weather_data)

for record in transformed_data:
    print(record)

save_processed_data(transformed_data, f"processed_{formatted_time}.json")

