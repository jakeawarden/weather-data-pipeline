import requests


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

    # records the response from the API
    response = requests.get(url, params=http_parameters)

    # puts the json weather response into the data_dictionary if the HTTP status is 200
    if response.status_code == 200:
        data_dictionary = response.json()
        return data_dictionary
    else:
        return None


# url = ('https://api.open-meteo.com/v1/forecast?')
#
# latitude = 44.9778
# longitude = -93.2650
#
# http_parameters = {
#     'latitude': latitude,
#     'longitude': longitude,
#     'current': 'temperature_2m,relative_humidity_2m,wind_speed_10m',
#     'timezone': 'America/Chicago'
# }
#
# response = requests.get(url, params=http_parameters)
#
# # checking if I got a successful response
# print(response)
#
#
# data_dictionary = response.json()
# print(data_dictionary)
#
# if response.status_code == 200:
#     print(f"latitude: {data_dictionary['latitude']}")
#     print(f"longitude: {data_dictionary['longitude']}")
#     print(f"temperature: {data_dictionary['current']['temperature_2m']}"
#         f" {data_dictionary['current_units']['temperature_2m']}")
#     print(f"humidity: {data_dictionary['current']['relative_humidity_2m']} "
#         f"{data_dictionary['current_units']['relative_humidity_2m']}")
#     print(f"wind speed: {data_dictionary['current']['wind_speed_10m']} "
#         f"{data_dictionary['current_units']['wind_speed_10m']}")
#     print(f"time: {data_dictionary['current']['time']}")
