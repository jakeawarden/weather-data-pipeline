-- Create the weather pipeline database
CREATE DATABASE IF NOT EXISTS weather_pipeline;

-- Create the external table for processed S3 weather observations
CREATE EXTERNAL TABLE IF NOT EXISTS weather_pipeline.weather_observations (
    city_name STRING,
    latitude DOUBLE,
    longitude DOUBLE,
    observed_at STRING,
    temperature_c DOUBLE,
    humidity_pct INT,
    wind_speed_kph DOUBLE
)
ROW FORMAT SERDE
    'org.apache.hive.hcatalog.data.JsonSerDe'
STORED AS TEXTFILE
LOCATION
    's3://weatherdata-pipeline-december26/processed/';