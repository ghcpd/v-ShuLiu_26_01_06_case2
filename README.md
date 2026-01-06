# Task Management Backend API

A simple task management backend built with Python and FastAPI.

## Features

- Create, update, delete tasks
- Filter tasks by status and priority
- Search tasks by title and description
- Sort tasks by created time, title, status, or priority
- View basic task statistics
- Export tasks as JSON or CSV
- Import tasks from JSON payload

## Tech Stack

- Python 3.10+
- FastAPI
- Uvicorn

## Getting Started

```bash
# Create virtual environment (optional)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Run the API server
uvicorn app.main:app --reload

# The API will be available at http://127.0.0.1:8000
# API docs: http://127.0.0.1:8000/docs
```

## Project Structure

```text
backend/
  README.md
  requirements.txt
  app/
    __init__.py
    main.py
    models.py
    schemas.py
    db.py
    routes/
      __init__.py
      tasks.py
      stats.py
      export.py
```
