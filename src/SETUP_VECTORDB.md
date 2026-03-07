# ReplyGrid Vector Database Setup Guide

This guide will help you set up PostgreSQL with pgvector extension for the ReplyGrid AI support system.

## Prerequisites

- PostgreSQL 12 or higher
- Python 3.9 or higher
- Git (for installing pgvector)

## Step 1: Install PostgreSQL

### Windows:
1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Run the installer
3. Remember the password you set for the `postgres` user
4. Default port is 5432

### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

### macOS:
```bash
brew install postgresql
brew services start postgresql
```

## Step 2: Install pgvector Extension

### Windows:
1. Download pgvector from: https://github.com/pgvector/pgvector/releases
2. Extract and copy files to PostgreSQL installation directory
3. Or use WSL2 and follow Linux instructions

### Linux:
```bash
cd /tmp
git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install
```

### macOS:
```bash
brew install pgvector
```

## Step 3: Create Database and Enable Extension

Open PostgreSQL:
```bash
psql -U postgres
```

Create database and enable pgvector:
```sql
CREATE DATABASE replygrid;
\c replygrid
CREATE EXTENSION vector;

-- Verify installation
SELECT * FROM pg_extension WHERE extname = 'vector';

-- Exit
\q
```

## Step 4: Configure ReplyGrid

1. Copy environment template:
```bash
cp .env.example .env
```

2. Edit `.env` and set your database password:
```
DB_PASSWORD=your_actual_password
```

## Step 5: Install Python Dependencies

```bash
pip install -r requirements.txt
```

## Step 6: Build Vector Database

```bash
python build_vectordb.py
```

This will:
- Load your scraped content from `scraper/output/all_content.json`
- Chunk the text into 500-character segments
- Generate embeddings using sentence-transformers
- Store everything in PostgreSQL with pgvector

## Step 7: Test the Search

```bash
# Run predefined tests
python test_search.py

# Or interactive mode
python test_search.py --interactive
```

## Step 8: Start the API

```bash
# Development mode with auto-reload
python start_api.py --reload

# Or directly with uvicorn
uvicorn api.main:app --reload
```

API will be available at:
- Base URL: http://localhost:8000
- Documentation: http://localhost:8000/docs
- Interactive docs: http://localhost:8000/redoc

## Troubleshooting

### "Extension not found" error:
- Make sure pgvector is properly installed
- Check PostgreSQL version (must be 12+)
- Try: `sudo apt install postgresql-server-dev-all` (Linux)

### Connection refused:
- Check if PostgreSQL is running
- Verify port 5432 is correct
- Check firewall settings

### "Password authentication failed":
- Update password in `.env` file
- Ensure PostgreSQL user has proper permissions

### Out of memory during embedding:
- Reduce batch size in `vectordb/builder.py`
- Process fewer documents at once
- Use smaller model like `all-MiniLM-L6-v2`

## Verifying Setup

Test database connection:
```bash
psql -U postgres -d replygrid -c "SELECT COUNT(*) FROM document_embeddings;"
```

Check API health:
```bash
curl http://localhost:8000/health
```

Test search:
```bash
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are the admission requirements?", "top_k": 3}'
```

## Next Steps

Once setup is complete:
1. ✅ Vector database is ready
2. ✅ API is running
3. ⏳ Build chat widget (Step 6)
4. ⏳ Integrate Telegram bot (Step 7)
