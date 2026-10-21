
# Textile Intelligence Platform (TIP)

**Industrial Data Engineering | Python | SQL | PostgreSQL | Pandas | FastAPI | Docker**

A portfolio project focused on building data engineering solutions for textile manufacturing.

**Status:** Active development — local data platform prototype.

## Overview

The Textile Intelligence Platform (TIP) explores how operational data from textile manufacturing can be collected, validated, transformed, stored, and analyzed to support production planning and industrial decision-making.

The project combines software development and data engineering with practical knowledge of industrial manufacturing processes.

Current development focuses on Python-based ETL pipelines, relational data modeling, data quality, PostgreSQL, and analytical datasets.

Machine Learning, distributed processing, and Generative AI are future development goals, not current production capabilities.

## Business Problem

Textile manufacturers manage information across machines, production orders, production records, and operational processes.

When these datasets are fragmented or inconsistent, it becomes difficult to answer questions such as:

- How many machines are operational?
- What is the available nominal production capacity?
- How much of each production order has been completed?
- What is the difference between planned and actual production?
- Which operational processes require further investigation?

TIP aims to organize this information into a structured and testable data platform.

## Current Architecture

The repository contains two related data processing flows.

### Machine Data Pipeline

```text
CSV / Raw Data
      |
      v
Python + Pandas Ingestion
      |
      v
Data Quality Validation
      |
      v
Data Transformation
      |
      +------> Silver / Gold CSV Datasets
      |
      v
PostgreSQL
      |
      v
FastAPI / REST API
```

The machine data workflow includes ingestion, validation, transformation, database persistence, and analytical aggregation.

### Production Analytics Pipeline

```text
PostgreSQL
     |
     v
SQL Extraction
     |
     v
Python + Pandas
     |
     v
Production Gold Transformation
     |
     v
Gold CSV Dataset
```

The production pipeline extracts relational production data, calculates indicators by production order, and exports an analytical CSV.

These are local processing pipelines. They do not yet constitute a distributed Lakehouse architecture.

## Technology Stack

| Technology | Role |
|---|---|
| Python | Data processing and application logic |
| Pandas | Data transformation and analytical aggregation |
| SQL / PostgreSQL | Relational storage and queries |
| SQLAlchemy | Database integration and ORM |
| Alembic | Database schema migrations |
| FastAPI | REST API |
| Docker / Docker Compose | Local application and database environment |
| Pytest | Automated testing |
| Git / GitHub | Version control |

## Industrial Data Model

The project includes relational models for:

- `machines` — Industrial equipment
- `products` — Manufactured products
- `production_orders` — Planned manufacturing orders
- `production_allocations` — Machine allocations
- `production_records` — Recorded production quantities

The model is designed to support additional industrial domains as the platform evolves.

## Implemented Analytics

### Machine Indicators

The machine Gold dataset includes aggregated indicators by industrial sector:

- Total machines
- Running machines
- Machines under maintenance
- Stopped machines
- Total nominal hourly capacity
- Average nominal hourly capacity

### Production Order Indicators

The production Gold transformation calculates:

- Planned quantity
- Produced quantity
- Remaining quantity
- Completion percentage

**Illustrative example using test data:**

| Metric | Value |
|---|---:|
| Planned quantity | 1,000 |
| Produced quantity | 300 |
| Remaining quantity | 700 |
| Completion | 30% |

The example demonstrates the transformation logic and should not be interpreted as actual factory production data.

## Key Implementation Files

| File | Responsibility |
|---|---|
| `app/services/production_pipeline.py` | SQL extraction and pipeline orchestration |
| `app/services/production_analytics.py` | SQL-based production analytics |
| `app/services/gold/production_gold.py` | Production KPI transformations |
| `app/services/lake_storage.py` | Local CSV output for analytical layers |
| `app/main.py` | FastAPI application entry point |
| `tests/test_production_pipeline.py` | Pipeline test using simulated data |

## Automated Testing

The repository includes tests for production analytics, transformations, and pipeline behavior.

Run the test suite from the project root:

```bash
python -m pytest tests/ -v
```

The production pipeline test uses simulated input and redirects file output to a temporary directory.

This validates selected transformation and orchestration behavior without requiring a live PostgreSQL connection.

Other tests may require a prepared database environment. A fully reproducible integration test setup is a future improvement.

**Note:** Test execution results should be confirmed in the target environment. The presence of test files does not independently prove that the complete suite passes.

## Local Development

The repository provides a Dockerfile and Docker Compose configuration for the FastAPI application and PostgreSQL.

The existing Compose configuration exposes:

- FastAPI: `localhost:8001`
- PostgreSQL: `localhost:5434`

The API root endpoint is available at:

```text
http://localhost:8001/
```

A complete setup guide, including database migrations, initial data loading, and verification steps, is being prepared.

The current Docker Compose configuration uses development-only database credentials and is not intended for public deployment without further security configuration.

## Development Status

### Implemented in the Repository

- [x] Python application structure
- [x] FastAPI foundation
- [x] SQLAlchemy models and Alembic configuration
- [x] PostgreSQL and Docker Compose configuration
- [x] Machine data ingestion and transformation components
- [x] Local Bronze, Silver, and Gold processing components
- [x] Machine and production analytical transformations
- [x] Production SQL extraction and Gold export
- [x] Automated test cases

### Validation and Improvements

- [ ] Reproducible database integration testing
- [ ] Complete local setup documentation
- [ ] Automated CI checks
- [ ] Additional data quality edge-case tests
- [ ] Environment-based configuration for database credentials
- [ ] Persistent analytical storage in the Docker environment
- [ ] End-to-end execution evidence

### Future Roadmap

- [ ] Expand datasets across multiple months
- [ ] Inventory and yarn consumption
- [ ] Maintenance and downtime
- [ ] Quality and defect tracking
- [ ] Dimensional data modeling
- [ ] Incremental data pipelines
- [ ] Advanced industrial SQL analytics
- [ ] PySpark and Databricks
- [ ] Delta Lake and Lakehouse architecture
- [ ] Machine Learning for industrial applications
- [ ] MLflow and MLOps
- [ ] Generative AI and RAG
- [ ] Cloud infrastructure and Terraform

## Project Direction

The next major milestone is a more complete industrial data platform with multiple connected business domains, historical datasets, dimensional modeling, incremental processing, automated tests, and demonstrable analytical results.

Future distributed processing and AI components will build on this data engineering foundation.

## Author

**Fernando Caruzo Bento**

Textile manufacturing professional with over 20 years of industrial experience, currently transitioning into Data Engineering and software development.

[GitHub Profile](https://github.com/fernandoPropositoTech)
