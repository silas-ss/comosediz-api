# comosediz-api

API for storing and semantically searching sayings/phrases using vector embeddings. The project receives a text input, generates a numeric vector with a multilingual model, and stores that embedding in PostgreSQL with `pgvector`, making it possible to retrieve the closest phrases through cosine similarity.

## Purpose

The goal of this project is to experiment with a simple semantic search API for Portuguese text. Instead of relying only on exact word matching, the application converts phrases into embeddings and uses vector proximity to find semantically related results.

Current use cases:

- store a new saying/phrase in the database
- populate the database with an initial dataset of phrases
- search for phrases similar to a text query

## Architecture

The project is organized into a few layers with clear responsibilities:

- `main.py`: exposes the HTTP API with FastAPI.
- `vectorizer.py`: loads the `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` model and generates 384-dimensional embeddings.
- `db.py`: configures the PostgreSQL connection, defines the `Item` model, and performs inserts and similarity search.
- `init_db.py`: reads phrases from `data/sayings.txt`, generates embeddings, and loads the initial dataset.
- `migrations/`: Alembic structure for schema evolution.
- `.env.example`: documents the environment variables used for the database connection.

Main application flow:

1. The client sends a phrase to the API.
2. The API calls `generate_embedding()` to transform the text into a vector.
3. The vector is stored in the `sayings` table.
4. During search, the query is also converted into an embedding.
5. The database orders the records by `cosine_distance` and returns the 5 closest matches.

## Technical Components

### API

The application uses FastAPI with two main endpoints:

- `POST /sayings`: stores a new phrase.
- `GET /search?query=...`: returns the phrases most similar to the query.

### Vectorization

Embeddings are generated locally with `sentence-transformers`, backed by `torch`. The selected model is multilingual, which fits well for Portuguese phrases.

### Persistence

The database used is PostgreSQL with the `pgvector` extension. The current model contains:

- `id`
- `saying`
- `embedding`

The `embedding` field uses `Vector(384)`, matching the dimension of the model loaded in `vectorizer.py`.

### Migrations

The project already includes Alembic configuration in `alembic.ini` and `migrations/env.py`. At the moment, tables are also created automatically in `db.py` through `Base.metadata.create_all(engine)`, so the current schema flow mixes two approaches:

- automatic table creation when `db.py` starts or is imported
- a migration-ready structure with Alembic

As the project evolves, it would be worth standardizing around Alembic for schema control across different environments.

## Dependencies

Dependencies declared in the project:

- `fastapi`: HTTP API layer
- `uvicorn`: ASGI server for local execution
- `sqlalchemy`: ORM and database access
- `psycopg2-binary`: PostgreSQL driver
- `pgvector`: vector support and similarity search
- `sentence-transformers`: embedding generation
- `torch`: runtime for the embedding model
- `scipy`: numerical support used by the ML ecosystem
- `pydantic`: input/output data validation
- `python-dotenv`: environment variable loading
- `alembic`: migration infrastructure

Practical requirements for local execution:

- Python `3.10`
- PostgreSQL available locally
- `pgvector` extension installed in the database

## How to Use

### 1. Configure the environment

Create the `.env` file based on the example:

```env
DB_PORT=5432
DB_HOST=localhost
DB_NAME=sayingsdb
DB_USER=postgres
DB_PASS=postgres
```

### 2. Install dependencies

With `uv`:

```bash
uv sync
```

Or with `pip`:

```bash
pip install -e .
```

### 3. Prepare PostgreSQL

Create the database defined in `.env` and enable the `pgvector` extension:

```sql
CREATE DATABASE sayingsdb;
\c sayingsdb
CREATE EXTENSION IF NOT EXISTS vector;
```

### 4. Load the initial dataset

The script below reads `data/sayings.txt` and inserts the records into the database:

```bash
python init_db.py
```

### 5. Start the API

You can run it directly with Python:

```bash
python main.py
```

Or with Uvicorn:

```bash
uvicorn main:app --host 0.0.0.0 --port 8001
```

The API will be available at `http://localhost:8001`.

## Usage Examples

### Insert a phrase

```bash
curl -X POST "http://localhost:8001/sayings" \
  -H "Content-Type: application/json" \
  -d '{"text":"Quem nao arrisca, nao petisca"}'
```

### Search for similar phrases

```bash
curl "http://localhost:8001/search?query=quem tenta consegue"
```

Expected response:

```json
[
  {
    "text": "Quem nao arrisca, nao petisca"
  }
]
```

## Project Structure

```text
.
├── main.py
├── db.py
├── vectorizer.py
├── init_db.py
├── data/
│   └── sayings.txt
├── migrations/
├── alembic.ini
├── pyproject.toml
└── .env.example
```

## Notes

- The embedding model is loaded at import time, which simplifies the code but increases startup cost.
- The initial data load may take some time depending on the size of `data/sayings.txt`, because each line generates an embedding.
- The search endpoint currently returns the 5 closest matches.
- The project is still in an early stage and could benefit from improvements such as better error handling, ids/metadata in responses, automated tests, and actual Alembic-driven migrations.
