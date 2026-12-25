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
