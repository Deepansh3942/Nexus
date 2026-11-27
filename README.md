# NEXUS – Data Engineering & Analytics Platform

NEXUS is an end-to-end data engineering project designed to simulate a real-world business data pipeline. It focuses on extracting, cleaning, transforming, validating, and loading structured business data into a PostgreSQL database to establish a reliable foundation for business analytics.

The project follows a modular ETL (Extract, Transform, Load) architecture using Python, Pandas, and PostgreSQL.

## Project Objectives

- Build a reproducible end-to-end ETL pipeline.
- Generate realistic business datasets for customers, products, regions, sales representatives, and transactions.
- Implement data cleaning and transformation processes.
- Validate data quality and business calculation accuracy at multiple stages.
- Load processed datasets into a relational PostgreSQL database.
- Establish a foundation for SQL-based business analytics and reporting.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | ETL pipeline development |
| Pandas | Data manipulation and transformation |
| NumPy | Dataset generation and numerical operations |
| PostgreSQL | Relational database |
| SQL | Database operations and validation |
| SQLAlchemy / Database Driver | Database connectivity |
| Git & GitHub | Version control |

## ETL Architecture

NEXUS follows a sequential ETL workflow consisting of data generation, cleaning, transformation, validation, and database loading.

```text
                 NEXUS ETL PIPELINE
                         |
                         v
               1. DATA GENERATION
                  generate_data.py
                         |
                         v
                 Raw CSV Datasets
                         |
                         v
                  2. DATA CLEANING
                   clean_data.py
                         |
                         v
                Cleaned CSV Datasets
                         |
                         v
                3. DATA VALIDATION
                  validate_data.py
                         |
                         v
               4. DATA TRANSFORMATION
                 transform_data.py
                         |
                         v
              Transformed Sales Dataset
                         |
                         v
             5. TRANSFORMED VALIDATION
             validate_transformed_data.py
                         |
                         v
                6. DATABASE LOADING
                   load_data.py
                         |
                         v
                    PostgreSQL
                    sales_analytics
                         |
                         v
               7. DATABASE VALIDATION
               validate_database.py
                         |
                         v
                  ETL COMPLETE
```

The complete workflow is orchestrated through `run_pipeline.py`, which executes the individual stages in sequence and provides a centralized execution entry point.

## Project Structure

```text
NEXUS/
│
├── data/
│   ├── raw/                  # Generated raw datasets
│   └── processed/            # Cleaned and transformed datasets
│
├── etl/
│   ├── generate_data.py      # Generates synthetic business data
│   ├── clean_data.py         # Cleans raw datasets
│   ├── validate_data.py      # Validates cleaned datasets
│   ├── validate_cleaned_data.py
│   ├── transform_data.py     # Applies business transformations
│   ├── validate_transformed_data.py
│   ├── load_data.py          # Loads processed data into PostgreSQL
│   └── validate_database.py  # Validates database contents
│
├── sql/                      # SQL scripts
│
├── run_pipeline.py           # Main ETL orchestrator
├── requirements.txt          # Python dependencies
├── .gitignore
└── README.md
```

## Phase 1 – ETL Implementation

### 1. Data Generation

Synthetic business datasets are generated using Python, Pandas, and NumPy.

The datasets represent different business entities, including:

- Customers
- Products
- Regions
- Sales Representatives
- Sales Transactions

The generated datasets simulate a relational business environment with interconnected identifiers.

### 2. Data Cleaning

The cleaning stage processes raw datasets to improve data quality and consistency.

Typical operations include:

- Handling missing values.
- Removing duplicate records.
- Standardizing data formats.
- Ensuring consistent column structures.
- Validating identifiers and relationships.

### 3. Data Validation

Dedicated validation scripts verify the integrity of the cleaned datasets.

Validation includes:

- Required column checks.
- Duplicate record detection.
- Missing value detection.
- Record count verification.
- Referential integrity checks.

### 4. Data Transformation

The transformation stage applies business logic to prepare the data for analytical use.

The transformed sales dataset includes derived business attributes and calculated metrics, including revenue.

Business calculations are validated independently to ensure consistency and accuracy.

### 5. Database Loading

The processed datasets are loaded into PostgreSQL.

The database provides a structured relational environment for storing business entities and analytical sales records.

The `sales_analytics` table serves as the primary foundation for the upcoming analytical SQL implementation.

### 6. Database Validation

After loading, database validation verifies:

- Successful table creation and data loading.
- Expected record counts.
- Required columns and schema.
- Missing values.
- Duplicate transaction identifiers.
- Database-level data integrity.

## PostgreSQL Setup

### Prerequisites

Install the following:

- Python 3
- PostgreSQL
- Git

### 1. Create the Database

Open PostgreSQL and execute:

```sql
CREATE DATABASE nexus;
```

### 2. Connect to the Database

```bash
psql -d nexus
```

Alternatively, use DBeaver to connect to the local PostgreSQL instance.

### 3. Configure Database Connection

Configure the database connection parameters used by the ETL loading script.

Example configuration:

```text
Host: localhost
Port: 5432
Database: nexus
Username: your_postgres_username
Password: your_postgres_password
```

Use environment variables or a local configuration file for credentials. Never commit database passwords or secrets to GitHub.

## Installation and Execution

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Nexus
```

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

### 3. Activate the Environment

macOS / Linux:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Execute the Complete Pipeline

```bash
python run_pipeline.py
```

The orchestrator executes the ETL stages sequentially and reports the execution status of each stage.

If a stage fails, the pipeline should stop rather than continue with potentially invalid data.

## Data Quality and Validation

Data quality is treated as an integral part of the ETL process.

NEXUS implements validation at multiple stages rather than relying solely on successful script execution.

| Validation Stage | Purpose |
|---|---|
| Cleaned Data Validation | Checks cleaned dataset integrity |
| Transformed Data Validation | Verifies transformed structure and business calculations |
| Database Validation | Verifies PostgreSQL loading and stored records |

The transformed dataset has been validated against the following checks:

- 5,000 sales records.
- 20 columns.
- Zero duplicate sale IDs.
- Zero missing values.
- Record count matches the raw sales dataset.
- Zero incorrect revenue calculations.

These results represent the validation run completed during Phase 1.

## Development Roadmap

### Phase 1 – ETL Pipeline

**Core implementation completed; final GitHub review and commit pending.**

- Synthetic data generation.
- Data cleaning.
- Data transformation.
- Data quality validation.
- PostgreSQL integration.
- Automated pipeline orchestration.

### Phase 2 – Analytics and SQL

Upcoming implementation:

- Business KPI calculations.
- Revenue and sales aggregations.
- Customer and product analysis.
- Regional performance analysis.
- SQL joins and subqueries.
- Common Table Expressions (CTEs).
- Window functions.
- Analytical SQL views.

### Phase 3 – Advanced Analytics

Planned enhancements:

- Advanced business reporting.
- Analytical dashboards.
- Trend analysis.
- Performance optimization.
- Expanded data engineering capabilities.

## Project Vision

NEXUS aims to evolve into a practical data engineering and analytics platform that demonstrates the complete journey from raw business data to structured, validated, and actionable business insights.

The long-term objective is to combine reliable ETL engineering, relational database design, and analytical SQL into a single end-to-end project.