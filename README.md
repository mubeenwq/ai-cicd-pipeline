# Notes REST API (CI/CD Lab)

API Version: 1.0.0 - Starter Edition

A lightweight Flask REST API for managing short notes, built as the sample application for the **GitHub Actions CI/CD Lab Series**.

## What the App Does

The service stores notes in memory and exposes JSON HTTP endpoints to check service health, list notes, create a note, retrieve a single note, and delete a note.

### Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/health` | Returns service health status and version info |
| `GET` | `/notes` | Lists all notes |
| `POST` | `/notes` | Creates a new note (`title`, `content` JSON body) |
| `GET` | `/notes/search?q=<keyword>` | Searches notes by keyword in title or content |
| `GET` | `/notes/<id>` | Fetches a single note by ID |
| `DELETE` | `/notes/<id>` | Deletes a note by ID |

## How to Run Locally

### 1. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the server

```bash
python app.py
```

The API will listen on `http://localhost:5000`.

### 4. Try it out

```bash
curl http://localhost:5000/health
curl http://localhost:5000/notes
curl -X POST http://localhost:5000/notes -H "Content-Type: application/json" -d "{\"title\":\"Lab 1\",\"content\":\"Testing Notes API\"}"
```
