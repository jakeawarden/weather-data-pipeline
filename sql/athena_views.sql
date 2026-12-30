------------Deduplicated weather table view--------------
CREATE OR REPLACE VIEW weather_pipeline.deduplicated_weather AS
WITH ranked_observations AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY city_name, observed_at
            ORDER BY "$path" DESC
        ) AS row_num
    FROM weather_pipeline.weather_observations
)
SELECT
    city_name,
    latitude,
    longitude,
    CAST(
        from_iso8601_timestamp(observed_at) AT TIME ZONE 'UTC'
        AS TIMESTAMP
    ) AS observed_at,
    temperature_c,
    humidity_pct,
    wind_speed_kph
FROM ranked_observations
WHERE row_num = 1;


------------Latest observations view----------------
CREATE OR REPLACE VIEW
weather_pipeline.latest_weather_observations AS

WITH ranked_observations AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY city_name
            ORDER BY observed_at DESC
        ) AS row_num
    FROM weather_pipeline.deduplicated_weather
)
SELECT
    city_name,
    observed_at,
    temperature_c,
    humidity_pct,
    wind_speed_kph
FROM ranked_observations
WHERE row_num = 1
-----------Daily Summary View-----------
CREATE OR REPLACE VIEW weather_pipeline.daily_weather_summary AS
SELECT
    city_name,
    DATE(observed_at) AS observation_day,
    COUNT(*) AS number_of_observations,
    min(temperature_c) as minimum_temperature,
    max(temperature_c) as maximumn_temperature,
    avg(temperature_c) as average_temperature,
    avg(humidity_pct) as average_humidity,
    avg(wind_speed_kph) as average_wind_speed_kph
FROM weather_pipeline.deduplicated_weather
GROUP BY city_name, DATE(observed_at);