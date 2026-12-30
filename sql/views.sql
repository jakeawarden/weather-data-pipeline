CREATE OR REPLACE VIEW weather_details AS
SELECT
    w.observation_id,
    c.city_name,
    w.observed_at,
    w.temperature_c,
    w.humidity_pct,
    w.wind_speed_kph,
    c.latitude,
    c.longitude
FROM weather_observations AS w
JOIN cities AS c ON c.city_id = w.city_id;

------------
CREATE OR REPLACE VIEW daily_weather_summary AS
SELECT
    city_name,
    DATE_TRUNC('day', observed_at, 'UTC') AS observation_day,
    COUNT(*) AS observation_count,
    MIN(temperature_c) AS minimum_temp,
    MAX(temperature_c) AS maximum_temp,
    AVG(temperature_c) AS average_temp,
    AVG(humidity_pct) AS average_humidity
FROM weather_details
GROUP BY city_name, observation_day;
------------------
CREATE OR REPLACE VIEW latest_weather_observations AS
with ranked_observations as (
    select
        city_name,
        observed_at,
        temperature_c,
        humidity_pct,
        wind_speed_kph,
        ROW_NUMBER() OVER (
            PARTITION BY city_name
            ORDER BY observed_at DESC
        ) AS row_num
    from weather_details
)
SELECT
    city_name,
    observed_at,
    temperature_c,
    humidity_pct,
    wind_speed_kph
FROM ranked_observations
WHERE row_num = 1;
-------------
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
------------------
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
WHERE row_num = 1;
-----------------
SElECT city_name, observed_at, temperature_c, humidity_pct
FROM latest_weather_observations
ORDER BY temperature_c desc;
--------------------
SElECT city_name, observation_day, min(temperature_c), max(temperature_c),
    maximum_temp - minimum_temp AS temperature_range
FROM daily_weather_summary
ORDER BY temperature_range desc;
-----------------
select
    city_name,
    date(observed_at),
    temperature_c,
    temperature_c - LAG(temperature_c) OVER (
    PARTITION BY city_name
    ORDER BY observed_at
) AS temperature_change
from deduplicated_weather;