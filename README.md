# global-temperature-etl-pipeline

An end-to-end **modern data engineering pipeline** that ingests raw temperature data, stores it in a cloud data lake, transforms it into analytics-ready tables, and exposes it for business intelligence.

This project demonstrates a full **ELT architecture** using Terraform, Prefect, Google Cloud Platform, dbt, and Looker Studio.

---

## 🧠 Project Overview

The pipeline processes historical daily temperature data for major cities worldwide:

- **Ingest** raw CSV data locally
- **Orchestrate** ETL workflows using Prefect
- **Store** data in Google Cloud Storage as Parquet
- **Load** data into BigQuery
- **Transform** data using dbt models and macros
- **Visualize** curated data in Looker Studio

The result is a scalable, cloud-native analytics pipeline following industry best practices.

---

## 🧰 Tools & Technologies Used

### Infrastructure & Cloud
- **Terraform**  
  Infrastructure-as-Code (IaC) used to provision and manage cloud resources.
  - Google Cloud Storage (data lake)
  - BigQuery datasets (data warehouse)

- **Google Cloud Platform (GCP)**
  - **Google Cloud Storage (GCS)** — raw and processed data lake (Parquet format)
  - **BigQuery** — analytics data warehouse
  - **Service Accounts & IAM** — secure authentication for Prefect and dbt

---

### Data Ingestion & Orchestration
- **Prefect**
  - Workflow orchestration and task management
  - Handles:
    - Local CSV ingestion
    - Pandas-based data cleaning
    - Conversion to Parquet
    - Upload to GCS
    - Load into BigQuery
  - Retry logic, logging, and observability via Prefect UI

- **Python**
  - Core ETL logic
  - Libraries used:
    - `pandas`
    - `pyarrow`
    - `prefect`
    - `google-cloud-storage`
    - `google-cloud-bigquery`

---

### Data Transformation
- **dbt (Data Build Tool)**
  - SQL-based transformations inside BigQuery
  - Features used:
    - Sources
    - Models (staging and marts)
    - Tests (`not_null`, `accepted_values`)
    - Jinja macros
    - Materialized tables
  - Produces analytics-ready datasets

---

### Data Visualization
- **Looker Studio**
  - Connects directly to BigQuery
  - Used to build dashboards and visual analytics
  - Final data delivery layer for business users

---

### Dataset Source
- **Kaggle**
  - Dataset: *Daily Temperature of Major Cities*
  - ~2.8 million rows of historical city-level temperature data
  - CSV → Parquet → BigQuery

---

### Development & Tooling
- **Git & GitHub** — version control and collaboration
- **Python virtual environments** — dependency isolation
- **pre-commit (recommended)** — linting and secret detection

---

## 📐 Architecture Overview
---
Local CSV
↓
Prefect (Python ETL)
↓
Google Cloud Storage (Parquet)
↓
BigQuery (Raw Tables)
↓
dbt (Transformations)
↓
BigQuery (Curated Tables)
↓
Looker Studio (Dashboards)

## 📁 Repository Structure
Local CSV
↓
Prefect (Python ETL)
↓
Google Cloud Storage (Parquet)
↓
BigQuery (Raw Tables)
↓
dbt (Transformations)
↓
BigQuery (Curated Tables)
↓
Looker Studio (Dashboards)

## 📐 Run Prefect
python src/etl_local_to_gcs.py
python src/etl_gcs_to_bq.py
prefect orion start (prefect orion start)
## Run dbt Transformations
dbt run
dbt test

4️⃣ Visualize in Looker Studio
	•	Connect Looker Studio to BigQuery
	•	Use curated dbt tables for dashboards
