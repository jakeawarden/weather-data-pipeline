# Weather Data Engineering Pipeline

An automated end-to-end ETL pipeline that collects, validates, stores, and analyzes weather observations from six U.S. cities using Python, PostgreSQL, and Amazon Web Services (AWS).

The pipeline retrieves weather data from the Open-Meteo API every 15 minutes, transforms and validates incoming observations, and stores data in both a local relational database and Amazon S3. Analytical SQL queries and reusable views enable historical weather analysis through PostgreSQL and Amazon Athena.

This project demonstrates practical data engineering concepts, including ETL development, relational database design, cloud storage, automated scheduling, data quality validation, fault tolerance, automated testing, and cloud security.

## Pipeline Architecture

```mermaid
flowchart TD
    A[Cron Scheduler - Every 15 Minutes] --> B[Python Pipeline]
    API[Open-Meteo API] --> C[Extract Weather Data]
    B --> C

    C --> D[Local Raw JSON]
    C --> E[Transform and Validate]
    E --> F[Local Processed JSON]
    E --> G[PostgreSQL]
    G --> H[PostgreSQL Analytics and Views]

    C --> I[Amazon S3 - Raw JSON]
    E --> J[Amazon S3 - Processed JSONL]
    J --> K[Amazon Athena]
    K --> L[Cloud Analytics and Views]
```


## Data Source

Weather observations are collected from the [Open-Meteo Forecast API](https://open-meteo.com/).

### Monitored Cities

| City | State |
|---|---|
| Minneapolis | Minnesota |
| Chicago | Illinois |
| Dallas | Texas |
| Winona | Minnesota |
| Houston | Texas |
| Kansas City | Missouri |

### Collected Weather Attributes

- City name
- Latitude and longitude
- Observation timestamp (standardized to UTC)
- Temperature (°C)
- Relative humidity (%)
- Wind speed (km/h)

The pipeline is scheduled to execute every 15 minutes, collecting up to 576 city-level observations per day before duplicate filtering, assuming uninterrupted operation and successful API responses.

## Key Features

### Data Extraction and Transformation
- Collects weather observations from the Open-Meteo API for six U.S. cities.
- Standardizes observation timestamps to UTC.
- Validates incoming data and rejects invalid or incomplete observations.
- Preserves original API responses in raw JSON files.

### Database and Cloud Storage
- Stores validated observations in a normalized PostgreSQL database.
- Prevents duplicate database observations using composite unique constraints.
- Uploads raw JSON and processed JSONL data to Amazon S3.
- Supports serverless SQL analytics through Amazon Athena.

### Reliability and Automation
- Executes automatically every 15 minutes using cron.
- Prevents overlapping scheduled executions through file locking.
- Implements API request timeouts, exception handling, and exponential backoff.
- Handles partial extraction and cloud upload failures.
- Provides timestamped logging and execution summaries.

### Analytics
- Uses SQL joins, aggregations, common table expressions, and window functions.
- Provides reusable views for daily weather summaries and latest observations.
- Identifies duplicate observations, missing observation intervals, and temperature trends.
- Deduplicates cloud observations through Athena SQL views.

### Security and Testing
- Implements least-privilege AWS IAM permissions.
- Stores credentials outside the source code.
- Protects S3 data using encryption at rest and Block Public Access.
- Includes automated pytest tests with mocked API, database, and AWS interactions.


## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development and pipeline orchestration |
| PostgreSQL | Relational database storage |
| SQL | Data analysis, aggregation, and deduplication |
| Amazon S3 | Cloud object storage |
| Amazon Athena | Serverless cloud data analytics |
| AWS IAM | Identity and access management |
| AWS Glue Data Catalog | Cloud table metadata management |
| Boto3 | Python integration with AWS services |
| Requests | HTTP requests and API integration |
| Psycopg | Python integration with PostgreSQL |
| Pytest | Automated testing and mocking |
| Cron | Automated pipeline scheduling |
| Bash | Pipeline execution and scheduling support |
| Git and GitHub | Version control and source code management |
| JSON and JSONL | Raw and processed data serialization |
| Python-dotenv | Environment-based configuration |


## Repository Structure

```text
weather_data_pipeline/
├── main.py                 # Pipeline orchestration
├── extract.py              # API extraction and retry logic
├── transform.py            # Data transformation and validation
├── storage.py              # Local JSON storage
├── load.py                 # PostgreSQL integration
├── cloud_storage.py        # Amazon S3 integration
├── requirements.txt        # Python dependencies
├── .env.example            # Example environment configuration
├── .gitignore              # Git exclusion rules
├── README.md               # Project documentation
│
├── sql/
│   ├── schema.sql          # PostgreSQL database schema
│   ├── views.sql           # PostgreSQL analytical views
│   ├── analytics.sql       # PostgreSQL analytical queries
│   ├── athena_schema.sql   # Athena external table definition
│   ├── athena_views.sql    # Athena analytical views
│
├── scripts/
│   └── run_pipeline.sh     # Scheduled execution and locking
│
└── tests/
    ├── test_extract.py
    ├── test_transform.py
    ├── test_storage.py
    ├── test_load.py
    ├── test_cloud_storage.py
    └── test_pipeline.py
```

Local data files, execution logs, virtual environments, and
environment configuration files are excluded from version control.

## Installation and Setup

### Prerequisites

Before running the pipeline, ensure the following are available:

- Python 3.12
- PostgreSQL 17
- Git
- AWS account
- AWS CLI
- Internet connection
- macOS or Linux for automated scheduling with cron

The project was developed and tested on macOS. Manual execution may also work on Windows with appropriate environment configuration, but the scheduling script is designed for Unix-based systems.

### 1. Clone the Repository

```bash
git clone https://github.com/jakeawarden/weather_data_pipeline.git
cd weather_data_pipeline
```

### 2. Create a Virtual Environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

Verify that all dependencies are installed correctly:

```bash
python -m pip check
```

### 4. Configure PostgreSQL

Ensure PostgreSQL is installed and running.

Create the project database:

```bash
createdb weather_pipeline
```

Initialize the database schema:

```bash
psql -d weather_pipeline -v ON_ERROR_STOP=1 -f sql/schema.sql
```

Create the analytical views:

```bash
psql -d weather_pipeline -v ON_ERROR_STOP=1 -f sql/views.sql
```

The database contains two primary tables:

- `cities`: Stores unique city names and geographic coordinates.
- `weather_observations`: Stores timestamped weather observations associated with each city through a foreign key.

A composite unique constraint on `city_id` and `observed_at` prevents duplicate weather observations.

These initialization commands are intended for a new database.

### 5. Configure Environment Variables

Create a local environment configuration file using the provided template:

```bash
cp .env.example .env
```

Update `.env` with the appropriate PostgreSQL and AWS configuration:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=weather_pipeline
DB_USER=your_database_user
DB_PASSWORD=

AWS_PROFILE=weather-pipeline
AWS_REGION=us-east-2
S3_BUCKET_NAME=your_bucket_name
```

The database password may be left empty if the local PostgreSQL authentication configuration permits passwordless connections.

The `.env` file is excluded from version control. AWS access keys and secret access keys should never be stored in source code or committed to GitHub.

### 6. Configure AWS Resources

#### Amazon S3

Create a general-purpose S3 bucket with the following configuration:

- Block all public access.
- Enable SSE-S3 encryption.
- Configure a 90-day lifecycle expiration rule for stored objects.
- Use the same AWS region for S3 and Athena.

The pipeline uses the following S3 prefixes:

```text
your-bucket/
├── raw/
├── processed/
└── athena-results/
```

#### AWS IAM

Configure a dedicated IAM identity for pipeline execution.

The pipeline requires only `s3:PutObject` permissions for the raw and processed data prefixes.

Example least-privilege IAM policy:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "AllowWeatherDataUploads",
            "Effect": "Allow",
            "Action": "s3:PutObject",
            "Resource": [
                "arn:aws:s3:::your-bucket-name/raw/*",
                "arn:aws:s3:::your-bucket-name/processed/*"
            ]
        }
    ]
}
```

Replace `your-bucket-name` with the actual S3 bucket name.

#### AWS Credentials

Configure a named AWS CLI profile using authorized credentials:

```bash
aws configure --profile weather-pipeline
```

Verify authentication:

```bash
aws sts get-caller-identity --profile weather-pipeline
```

Boto3 retrieves credentials through the configured AWS profile. Credentials are stored outside the project repository.

The pipeline identity is intended for uploads only. A separate authorized identity is required for infrastructure configuration, object inspection, and Athena queries.

#### Amazon Athena

1. Open Athena in the same AWS region as the S3 bucket.
2. Configure the query result location as `s3://your-bucket-name/athena-results/`.
3. Update the S3 location in `sql/athena_schema.sql` to reference your bucket.
4. Execute the statements in `sql/athena_schema.sql` individually.
5. Execute the statements in `sql/athena_views.sql` individually.

The Athena external table reads processed JSONL files directly from Amazon S3.

Configure AWS billing alerts and monitor resource usage. AWS services may incur charges.

## Running the Pipeline

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Ensure PostgreSQL is running, then execute:

```bash
python main.py
```

Each execution performs the following operations:

1. Extracts weather observations from the Open-Meteo API.
2. Saves raw API responses locally.
3. Transforms and validates incoming observations.
4. Saves processed observations locally.
5. Loads validated observations into PostgreSQL.
6. Uploads raw JSON data to Amazon S3.
7. Uploads processed JSONL data to Amazon S3.
8. Reports execution statistics and pipeline status.

### Example Execution Summary

```text
pipeline status             SUCCESS
cities requested            6
extraction successes        6
extraction failures         0
valid observations          6
rejected observations       0
inserted observations       6
skipped duplicates          0
raw cloud upload            SUCCESS
processed cloud upload      SUCCESS
execution time (seconds)    2.15
```

Execution time and observation counts may vary depending on API availability, network conditions, and previously stored observations.

### Pipeline Statuses

| Status | Description |
|---|---|
| SUCCESS | All observations were successfully processed and required uploads succeeded. |
| PARTIAL_SUCCESS | Some extractions, validations, or cloud uploads failed. |
| NO_DATA | No valid observations were available for database insertion. |
| FAILED | A fatal exception prevented normal pipeline completion. |

Duplicate observations are skipped by PostgreSQL and do not constitute a pipeline failure.

## Automated Scheduling

The pipeline supports automated execution every 15 minutes using cron.

### Prepare the Execution Script

From the project directory:

```bash
mkdir -p logs
chmod +x scripts/run_pipeline.sh
```

Test the execution script manually:

```bash
./scripts/run_pipeline.sh
```

### Configure Cron

Open the crontab editor:

```bash
crontab -e
```

Add the following scheduled task, replacing `/absolute/path/to/` with the actual project location:

```bash
*/15 * * * * /bin/bash "/absolute/path/to/weather_data_pipeline/scripts/run_pipeline.sh" >> "/absolute/path/to/weather_data_pipeline/logs/pipeline.log" 2>&1
```

Verify the scheduled task:

```bash
crontab -l
```

Monitor pipeline execution:

```bash
tail -f logs/pipeline.log
```

### Overlap Protection

The execution script uses Python's `fcntl` file locking mechanism to prevent multiple scheduled pipeline instances from running simultaneously.

If a scheduled execution is already running, subsequent scheduled executions are skipped until the lock is released.

### Scheduling Requirements

- The host computer must remain awake.
- PostgreSQL must be running.
- An internet connection must be available.
- The configured AWS credentials must remain valid.

The pipeline executes locally rather than on an AWS compute service. Missed executions are not automatically recovered.

To disable automated execution, comment out or remove the scheduled command using `crontab -e`.

## SQL Analytics

The project includes analytical SQL queries for both PostgreSQL and Amazon Athena.

### PostgreSQL Analytics

Execute the analytical query collection:

```bash
psql -d weather_pipeline -f sql/analytics.sql
```

Available analytical views:

| View | Purpose |
|---|---|
| weather_details | Combines city information with weather observations. |
| daily_weather_summary | Aggregates daily weather statistics by city. |
| latest_weather_observations | Returns the most recent observation for each city. |

Example query:

```sql
SELECT *
FROM latest_weather_observations
ORDER BY city_name;
```

### Amazon Athena Analytics

Athena enables SQL analysis of processed weather observations stored in Amazon S3 without requiring a dedicated database server.

Available analytical views:

| View | Purpose |
|---|---|
| deduplicated_weather | Removes duplicate observations from query results. |
| daily_weather_summary | Aggregates daily weather statistics by city. |
| latest_weather_observations | Returns the latest observation for each city. |

Example query:

```sql
SELECT *
FROM weather_pipeline.latest_weather_observations
ORDER BY city_name;
```

Additional analytical queries are available in `sql/athena_analytics.sql`.

### Analytical Capabilities

- Daily and hourly weather aggregations
- Minimum, maximum, and average temperatures
- Temperature and humidity trends
- City-level weather comparisons
- Rolling averages
- Observation gap detection
- Duplicate observation detection
- Window functions and common table expressions

PostgreSQL prevents duplicate observations during insertion, while Athena removes duplicates logically through SQL views without modifying the original S3 objects.


## Automated Testing

The project uses pytest to verify individual components and overall pipeline behavior. Mocking isolates external dependencies, allowing automated tests to execute without making live API requests, connecting to PostgreSQL, or uploading data to AWS.

### Test Coverage

| Component | Tested Functionality |
|---|---|
| Extraction | Successful API responses, request failures, timeouts, and retries |
| Transformation | Data validation, UTC conversion, missing fields, and invalid observations |
| Local Storage | JSON serialization, file creation, and timestamp preservation |
| Database Loading | City insertion, observation insertion, and duplicate handling |
| Cloud Storage | S3 uploads, JSONL serialization, configuration errors, and AWS exceptions |
| Pipeline Orchestration | Successful execution, partial failures, rejected observations, and cloud upload failures |

### Running Tests

```bash
python -m pytest tests/ -v
```

### Integration Testing

Manual end-to-end integration testing was performed to verify:

- Live Open-Meteo API connectivity.
- PostgreSQL data persistence and duplicate prevention.
- Successful raw and processed data uploads to Amazon S3.
- Athena external table queries and analytical views.
- Automated execution through cron.
- Prevention of overlapping scheduled executions.

## Security

Security controls were incorporated throughout the development of the pipeline to protect credentials, restrict cloud permissions, and maintain data integrity.

### Identity and Access Management

- Dedicated AWS IAM user for pipeline execution.
- Least-privilege IAM policy restricted to uploading objects within designated S3 prefixes.
- No administrative, object retrieval, or object deletion permissions granted to the pipeline identity.
- Multi-factor authentication enabled for AWS account access.

### Credential Management

- AWS credentials stored outside the project using a named AWS CLI profile.
- Restricted local credentials file permissions.
- Environment-based configuration using python-dotenv.
- Sensitive configuration files excluded from version control.
- No hardcoded AWS access keys or secret access keys.

### Cloud Storage Security

- S3 Block Public Access enabled.
- Server-side encryption using SSE-S3.
- Automated 90-day object expiration through S3 lifecycle rules.
- Separate prefixes for raw data, processed data, and Athena query results.

### Database Security and Integrity

- Parameterized SQL queries to reduce SQL injection risk.
- Primary keys, foreign keys, unique constraints, and check constraints.
- Transaction-based database loading.
- Application-level validation before database insertion.

### Cost Management

- AWS monthly budget configured with spending alerts.
- Lifecycle expiration to limit accumulated cloud storage.
- Athena queries restricted to the relevant processed data location.

AWS budget alerts provide spending notifications but do not automatically prevent additional charges.

## Known Limitations

This project was developed as a personal learning and portfolio project rather than a production-scale data platform.

- **Local execution:** The pipeline requires an available host computer, a running PostgreSQL instance, and an internet connection.
- **Scheduling:** Cron does not automatically recover executions missed while the host computer is unavailable.
- **Credential management:** The pipeline uses long-lived IAM access keys rather than temporary role-based credentials.
- **Cloud deduplication:** Duplicate observations may exist in S3 and are filtered logically through Athena views.
- **Failure recovery:** Failed cloud uploads are logged but are not automatically recovered through a persistent retry queue.
- **Storage efficiency:** JSON and JSONL were selected for simplicity rather than optimized analytical performance.
- **Scalability:** The pipeline is designed for a small collection of monitored cities.
- **Local storage retention:** Generated local files and logs require periodic maintenance.

## Future Improvements

Potential extensions to the project include:

- Deploying the pipeline to AWS for independent cloud-based execution.
- Replacing long-lived IAM credentials with temporary role-based credentials.
- Provisioning cloud infrastructure using Terraform.
- Converting processed data to Apache Parquet for more efficient analytical queries.
- Implementing date-based S3 partitioning.
- Adding automated CI/CD workflows using GitHub Actions.
- Implementing persistent retry queues and automated failure notifications.
- Introducing a visualization dashboard for historical weather analysis.
- Implementing automated local file retention and log rotation.

