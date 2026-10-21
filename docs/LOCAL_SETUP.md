# TIP — Local Development Guide

This document describes how to set up and explore the Textile Intelligence Platform (TIP) in a local development environment.

**Project status:** Development prototype. Some workflows still require manual execution and environment-specific validation.

## 1. Prerequisites

- Git
- Docker and Docker Compose
- Python 3.12 (for running the application outside Docker)
- A terminal, such as WSL/Linux, PowerShell, or Bash

## 2. Clone the Repository

```bash
git clone https://github.com/fernandoPropositoTech/textile-intelligence-platform.git
cd textile-intelligence-platform
```

## 3. Start the Docker Environment

The repository includes a `docker-compose.yml` defining two services:

- `postgres`: PostgreSQL 16
- `api`: FastAPI application

Start the environment:

```bash
docker compose up --build -d
```

Check the container status:

```bash
docker compose ps
```

View the API logs:

```bash
docker compose logs api
```

**Note:** The current Compose configuration contains development-only database credentials. Do not expose this environment publicly or reuse those credentials for production.

## 4. Database Migrations

The project uses Alembic for schema migrations.

After PostgreSQL is ready, run:

```bash
docker compose exec api alembic upgrade head
```

If the database is not yet ready, wait for PostgreSQL to start and retry.

Verify the current migration revision:

```bash
docker compose exec api alembic current
```

**Validation pending:** These commands correspond to the repository configuration but have not yet been executed as part of this documentation audit.

## 5. Access the FastAPI Application

The Docker configuration maps container port `8000` to host port `8001`.

Application:

```text
http://localhost:8001/
```

Interactive API documentation:

```text
http://localhost:8001/docs
```

Machine endpoint:

```text
http://localhost:8001/machines/
```

The machines endpoint retrieves records from the configured database. An empty response is possible before sample data is loaded.

## 6. Execute the Machine Data Pipeline

The `MachinePipeline` class implements the following sequence:

```text
CSV
 → Data Ingestion
 → Data Quality
 → Transformation
 → Silver CSV
 → PostgreSQL
 → Gold CSV
```

The pipeline requires an input CSV with the expected machine fields.

Example invocation from the project root:

```python
from app.services.machine_pipeline import MachinePipeline

pipeline = MachinePipeline()
pipeline.run("PATH_TO_MACHINE_CSV")
```

Replace `PATH_TO_MACHINE_CSV` with the actual dataset path.

**Validation pending:** The exact sample dataset path and complete execution procedure must be verified before publishing a copy-and-run command.

## 7. Execute the Production Analytics Pipeline

The `ProductionPipeline` class reads production data from PostgreSQL and generates Gold indicators.

Run it inside the API container:

```bash
docker compose exec api python -c "from app.services.production_pipeline import ProductionPipeline; ProductionPipeline().run()"
```

Expected output file inside the container:

```text
data/lake/gold/production_order_summary.csv
```

This pipeline requires migrated database tables and suitable production records.

**Important:** The current Docker Compose configuration does not mount a persistent volume for the API's Gold files. Files created inside the container may be lost when the container is recreated.

## 8. Automated Tests

The repository includes automated tests for data processing and production analytics.

Run:

```bash
docker compose exec api python -m pytest tests/ -v
```

The production pipeline test uses simulated data and temporary output files.

Some other tests access the configured database and may require prepared test records.

**Validation pending:** The complete test suite has not been executed during this audit. A passing result should not be assumed until confirmed in a configured environment.

## 9. Local Python Environment (Alternative)

For development outside Docker, create a Python virtual environment:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell, activate with:

```powershell
.venv\Scripts\Activate.ps1
```

The application requires the `DATABASE_URL` environment variable.

For local Python execution with the PostgreSQL container, the current development connection string is:

```text
postgresql+psycopg2://textile:textile@localhost:5434/textile
```

Configure this value locally through an environment variable or an untracked `.env` file.

The repository's `.gitignore` excludes `.env` files.

Do not commit passwords or private connection strings.

## 10. Stop the Environment

```bash
docker compose down
```

This stops and removes the application containers while retaining the named PostgreSQL volume.

**Warning:** Avoid `docker compose down -v` unless you deliberately want to delete the database volume and its data.

## 11. Known Limitations

- No verified automated end-to-end setup procedure yet.
- Database migrations require manual execution.
- Sample data loading needs a documented, reproducible command.
- Some tests depend on database state.
- Gold CSV files are not persisted through a dedicated Docker volume.
- Database credentials are currently configured for local development.
- Distributed processing, Databricks, Delta Lake, ML, and GenAI are future roadmap items.

## 12. Next Validation Tasks

- [ ] Verify a clean Docker build and startup
- [ ] Verify Alembic migrations on an empty database
- [ ] Identify and execute the sample machine dataset
- [ ] Execute the production pipeline with prepared data
- [ ] Confirm Gold outputs and KPI values
- [ ] Run the complete test suite
- [ ] Record the actual execution results

---

**Textile Intelligence Platform — Industrial Data Engineering Portfolio**

[Project Repository](https://github.com/fernandoPropositoTech/textile-intelligence-platform)
