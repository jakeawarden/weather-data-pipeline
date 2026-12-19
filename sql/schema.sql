-- Cities Information Table
CREATE TABLE cities (
    city_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    city_name TEXT NOT NULL UNIQUE
        CHECK(TRIM(city_name) <> ''),
    latitude DOUBLE PRECISION NOT NULL
        CHECK(latitude BETWEEN -90 AND 90),
    longitude DOUBLE PRECISION NOT NULL
        CHECK(longitude BETWEEN -180 AND 180)
);

-- Table for our weather_observations
CREATE TABLE weather_observations (
    observation_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    city_id INTEGER NOT NULL REFERENCES cities(city_id),
    observed_at TIMESTAMPTZ NOT NULL,
    temperature_c DOUBLE PRECISION NOT NULL
        CHECK(temperature_c BETWEEN -100 AND 70),
    humidity_pct SMALLINT NOT NULL
        CHECK(humidity_pct BETWEEN 0 AND 100),
    wind_speed_kph DOUBLE PRECISION NOT NULL
        CHECK(wind_speed_kph >= 0 AND
              wind_speed_kph < 'Infinity'::DOUBLE PRECISION),

    CONSTRAINT unique_weather_observation_id
        UNIQUE (city_id, observed_at)

);

