import psycopg
import os
from dotenv import load_dotenv



# function to connect with postgre database
def get_connection():
    # load variables from .env file
    load_dotenv()

    # assign those .env variables to python variables
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    # make a connection using those variables
    db_connection = psycopg.connect(
        host=host,
        port=port,
        dbname=db_name,
        user=db_user,
        password=db_password
    )

    return db_connection


def get_or_create_city(cursor, city_name, latitude, longitude):
    cursor.execute(
        """
        INSERT INTO cities (city_name, latitude, longitude)
        VALUES (%s, %s, %s)
        ON CONFLICT (city_name) DO NOTHING
        RETURNING city_id;
        """,
        (city_name, latitude, longitude)
    )
    results = cursor.fetchone()

    if results is not None:
        return results[0]
    else:
        cursor.execute(
            """
            SELECT city_id 
            FROM cities 
            WHERE city_name = %s
            """,
            (city_name,)
        )
        results = cursor.fetchone()

        if results is not None:
            return results[0]

        raise RuntimeError(f"Could not retrieve cityID for {city_name}")



def insert_weather_observation(cursor, city_id, record):
    cursor.execute(
        """
        INSERT INTO weather_observations (city_id, observed_at, temperature_c, 
         humidity_pct, wind_speed_kph)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (city_id, observed_at) DO NOTHING
        RETURNING observation_id
        """,
        (city_id, record['observed_at'], record['temperature_c'], record['humidity_pct'],
         record['wind_speed_kph'])
    )


    results = cursor.fetchone()
    if results is not None:
        return results[0]

    return None


def load_weather_data(records, city_data):

    city_lookup = {city['city_name']: city for city in city_data}

    inserted = 0
    skipped = 0

    with get_connection() as connection:
        with connection.cursor() as cursor:
            for record in records:
                city = city_lookup[record['city_name']]
                city_id = get_or_create_city(
                    cursor,
                    city['city_name'],
                    city['latitude'],
                    city['longitude']
                )
                observation_id = insert_weather_observation(
                    cursor,
                    city_id,
                    record
                )

                if observation_id is None:
                    skipped += 1
                else:
                    inserted += 1

    values = {'inserted': inserted, 'skipped': skipped}
    return values
