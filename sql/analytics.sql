-- Weather Data Pipeline
-- Analytical SQL Queries

-- Set the session timezone to UTC
SET TIME ZONE 'UTC';


-- ============================================================
-- BASIC WEATHER ANALYSIS
-- ============================================================

-- Identify the earliest and latest recorded weather observations
SELECT
    MIN(observed_at) AS earliest_observation,
    MAX(observed_at) AS latest_observation
FROM weather_observations;


-- Retrieve the 12 most recent weather observations across all cities
SELECT
    c.city_name,
    w.observed_at,
    w.temperature_c,
    w.humidity_pct,
    w.wind_speed_kph
FROM weather_observations w
JOIN cities c ON w.city_id = c.city_id
ORDER BY w.observed_at DESC
LIMIT 12;


-- Count the total number of weather observations for each city
select count(*) as total_weather_observations, c.city_name
From weather_observations as w
join cities as c on c.city_id = w.city_id
group by city_name;


-- Rank cities by their average recorded temperature
select c.city_name, avg(temperature_c)
from weather_observations as w
join cities as c on c.city_id = w.city_id
group by city_name
order by avg(temperature_c) desc;


-- Calculate minimum, maximum, and average temperatures for each city
select
    c.city_name,
    min(w.temperature_c) as minimum_temp,
    max(w.temperature_c) as maximum_temp,
    avg(w.temperature_c) as average_temp
from weather_observations as w
join cities as c on c.city_id = w.city_id
group by c.city_name;


-- ============================================================
-- TIME-BASED AGGREGATION
-- ============================================================

-- Calculate daily average temperatures for each city
select c.city_name, avg(w.temperature_c), DATE_TRUNC('day', w.observed_at) as observation_day
from weather_observations as w
join cities as c on c.city_id = w.city_id
group by c.city_name, DATE_TRUNC('day', observed_at)
order by avg(temperature_c) desc;


-- Calculate hourly average temperatures for each city
select c.city_name, avg(w.temperature_c), DATE_TRUNC('hour', w.observed_at) as observation_day
from weather_observations as w
join cities as c on c.city_id = w.city_id
group by c.city_name, DATE_TRUNC('hour', observed_at)
order by avg(temperature_c) desc;


-- Generate daily weather summaries with observation counts and weather statistics
select
    c.city_name,
    DATE_TRUNC('day', w.observed_at) as observation_day,
    count(*) as observation_count,
    min(w.temperature_c) as minimum_temp,
    max(w.temperature_c) as maximum_temp,
    avg(w.temperature_c) as average_temp,
    avg(w.humidity_pct) as average_humidity,
    max(w.wind_speed_kph) as maximum_wind_speed
from weather_observations as w
join cities as c on c.city_id = w.city_id
group by c.city_name, DATE_TRUNC('day', w.observed_at);


-- ============================================================
-- COMMON TABLE EXPRESSIONS (CTEs)
-- ============================================================

-- Identify cities with average temperatures above the overall observation average
WITH city_averages AS (
    SELECT
        c.city_name,
        AVG(w.temperature_c) AS avg_temperature_c
    FROM weather_observations AS w
    JOIN cities AS c ON c.city_id = w.city_id
    GROUP BY c.city_name
),
overall_average AS (
    SELECT
        AVG(temperature_c) AS overall_avg
    FROM weather_observations
)
SELECT
    city_name,
    avg_temperature_c,
    overall_avg
FROM city_averages
CROSS JOIN overall_average
WHERE avg_temperature_c > overall_avg
ORDER BY avg_temperature_c DESC;


-- Calculate and rank each city's temperature difference from the overall average
WITH city_averages AS (
    SELECT
        c.city_name,
        AVG(w.temperature_c) AS avg_temperature_c
    FROM weather_observations AS w
    JOIN cities AS c ON c.city_id = w.city_id
    GROUP BY c.city_name
),
overall_average AS (
    SELECT
        AVG(temperature_c) AS overall_avg
    FROM weather_observations
)
SELECT
    city_name,
    avg_temperature_c,
    overall_avg,
    (avg_temperature_c - overall_avg) AS temperature_difference
FROM city_averages
CROSS JOIN overall_average
ORDER BY temperature_difference DESC;


-- Identify daily temperature ranges greater than 5 degrees Celsius
with daily_temperatures as (
    select
        c.city_name,
        DATE_TRUNC('day', w.observed_at) as observation_day,
        min(w.temperature_c) as minimum_temp,
        max(w.temperature_c) as maximum_temp
    from weather_observations as w
    join cities as c on c.city_id = w.city_id
    group by city_name, observation_day
)
select
    city_name,
    observation_day,
    minimum_temp,
    maximum_temp,
    (maximum_temp - minimum_temp) as temperature_range
from daily_temperatures
WHERE (maximum_temp - minimum_temp) > 5
order by temperature_range desc;


-- ============================================================
-- WINDOW FUNCTIONS AND ROLLING AVERAGES
-- ============================================================

-- Display individual temperatures alongside the overall average temperature
SELECT
    observation_id,
    temperature_c,
    AVG(temperature_c) OVER () AS overall_avg
FROM weather_observations;


-- Calculate a three-observation rolling average temperature for each city
SELECT
    c.city_name,
    w.observed_at,
    w.temperature_c,
    AVG(w.temperature_c) OVER (
        PARTITION BY c.city_name
        ORDER BY w.observed_at
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS rolling_avg_temperature
FROM weather_observations AS w
JOIN cities AS c ON c.city_id = w.city_id
ORDER BY c.city_name, w.observed_at;


-- Display individual observations alongside city-level temperature and humidity averages
select
    c.city_name,
    w.observed_at,
    w.temperature_c,
    w.humidity_pct,
    avg(w.temperature_c) over (
        PARTITION BY c.city_name
    ) as city_avg_temperature,
    avg(w.humidity_pct) over (
        PARTITION BY c.city_name
    ) as city_avg_humidity
from weather_observations as w
join cities as c on c.city_id = w.city_id
order by c.city_name, w.observed_at;


-- Calculate a five-observation rolling average temperature for each city
SELECT
    c.city_name,
    w.observed_at,
    w.temperature_c,
    AVG(w.temperature_c) OVER (
        PARTITION BY c.city_name
        ORDER BY w.observed_at
        ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
    ) AS rolling_avg_temperature
FROM weather_observations AS w
JOIN cities AS c ON c.city_id = w.city_id
ORDER BY c.city_name, w.observed_at;


-- Identify observations with temperatures above their city's average
with temperature_analysis as (
    select
        c.city_name,
        w.observed_at,
        w.temperature_c,
        avg(w.temperature_c) OVER (
            PARTITION BY c.city_name
        ) as city_avg_temperature
    from weather_observations as w
    join cities as c on c.city_id = w.city_id
)
SELECT
    city_name,
    observed_at,
    temperature_c,
    city_avg_temperature,
    temperature_c - city_avg_temperature
        AS temperature_difference
FROM temperature_analysis
WHERE temperature_c > city_avg_temperature
order by temperature_difference desc;


-- ============================================================
-- OBSERVATION CHANGES USING LAG()
-- ============================================================

-- Retrieve the previous temperature observation for each city
SELECT
    c.city_name,
    w.observed_at,
    w.temperature_c,
    LAG(w.temperature_c) OVER (
        PARTITION BY c.city_name
        ORDER BY w.observed_at
    ) AS previous_temperature
FROM weather_observations AS w
JOIN cities AS c ON c.city_id = w.city_id
ORDER BY c.city_name, w.observed_at;


-- Calculate temperature changes between consecutive observations
WITH temperature_changes AS (
    SELECT
        c.city_name,
        w.observed_at,
        w.temperature_c,
        LAG(w.temperature_c) OVER (
            PARTITION BY c.city_name
            ORDER BY w.observed_at
        ) AS previous_temperature
    FROM weather_observations AS w
    JOIN cities AS c ON c.city_id = w.city_id
)
SELECT
    city_name,
    observed_at,
    temperature_c,
    previous_temperature,
    temperature_c - previous_temperature
        AS temperature_change
FROM temperature_changes
ORDER BY city_name, observed_at;


-- Calculate humidity changes between consecutive observations
WITH humidity_changes AS (
    SELECT
        c.city_name,
        w.observed_at,
        w.humidity_pct,
        LAG(w.humidity_pct) OVER (
            PARTITION BY c.city_name
            ORDER BY w.observed_at
        ) AS previous_humidity
    FROM weather_observations AS w
    JOIN cities AS c ON c.city_id = w.city_id
)
SELECT
    city_name,
    observed_at,
    humidity_pct,
    previous_humidity,
    humidity_pct - previous_humidity
        AS humidity_change
FROM humidity_changes
ORDER BY city_name, observed_at;


-- Identify temperature increases or decreases greater than 3 degrees Celsius
WITH temperature_changes AS (
    SELECT
        c.city_name,
        w.observed_at,
        w.temperature_c,
        LAG(w.temperature_c) OVER (
            PARTITION BY c.city_name
            ORDER BY w.observed_at
        ) AS previous_temperature
    FROM weather_observations AS w
    JOIN cities AS c ON c.city_id = w.city_id
)
SELECT
    city_name,
    observed_at,
    temperature_c,
    previous_temperature,
    temperature_c - previous_temperature
        AS temperature_change
FROM temperature_changes
WHERE ABS(temperature_c - previous_temperature) > 3
ORDER BY ABS(temperature_c - previous_temperature) DESC;


-- Calculate elapsed time between consecutive observations for each city
with observation_intervals as (
    select
        c.city_name,
        w.observed_at,
        LAG(w.observed_at) OVER (
            PARTITION BY c.city_name
            ORDER BY observed_at
        ) AS previous_observed_at
    from weather_observations as w
    join cities as c on c.city_id = w.city_id
)
select
    city_name,
    observed_at,
    previous_observed_at,
    observed_at - previous_observed_at AS elapsed_time
from observation_intervals
where previous_observed_at IS NOT NULL
order by city_name, observed_at;


-- ============================================================
-- DATA COMPLETENESS AND QUALITY CHECKS
-- ============================================================

-- Detect observation gaps and estimate missing 15-minute observations
WITH observation_intervals AS (
    SELECT
        c.city_name,
        w.observed_at,
        LAG(w.observed_at) OVER (
            PARTITION BY c.city_name
            ORDER BY w.observed_at
        ) AS previous_observed_at
    FROM weather_observations AS w
    JOIN cities AS c ON c.city_id = w.city_id
)
SELECT
    city_name,
    observed_at,
    previous_observed_at,
    observed_at - previous_observed_at AS elapsed_time,
    EXTRACT(EPOCH FROM (observed_at - previous_observed_at)) / 900 - 1 as missing_observations
FROM observation_intervals
WHERE observed_at - previous_observed_at
    > INTERVAL '15 minutes'
ORDER BY missing_observations DESC;


-- Ensure daily completeness calculations use UTC
SET TIME ZONE 'UTC';


-- Calculate daily observation completeness against 96 expected observations per city
SELECT
    c.city_name,
    DATE_TRUNC('day', w.observed_at) AS observation_day,
    COUNT(*) AS actual_observations,
    96 AS expected_observations,
    ROUND(COUNT(*) / 96.0 * 100, 2) AS completeness_pct
FROM weather_observations AS w
JOIN cities AS c ON c.city_id = w.city_id
GROUP BY c.city_name, observation_day
ORDER BY c.city_name, observation_day;


-- Detect duplicate observations based on city ID and observation timestamp
SELECT
    city_id,
    observed_at,
    COUNT(*) AS duplicate_count
FROM weather_observations
GROUP BY city_id, observed_at
HAVING COUNT(*) > 1;


-- ============================================================
-- MISCELLANEOUS QUERIES
-- ============================================================