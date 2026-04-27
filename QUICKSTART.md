# Quick Start Guide

## Installation (One-liner)

```bash
bash setup.sh
```

Or manually:

```bash
pip install -r requirements.txt
```

## Start the Server

```bash
uvicorn main:app --reload
```

## Access the App

- **Web UI**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## Usage

1. Open http://localhost:8000 in your browser
2. Create a poll with a question and options
3. Share the poll ID with others
4. Watch votes update in real-time via the live bar chart
5. Click on active polls to view them again

## Testing

Run the integration tests:

```bash
python test.py
```

## API Examples

### Create a Poll
```bash
curl -X POST http://localhost:8000/polls \
  -H "Content-Type: application/json" \
  -d '{"question": "Favorite language?", "options": ["Python", "JavaScript", "Go"]}'
```

### Vote
```bash
curl -X POST http://localhost:8000/polls/{poll_id}/vote \
  -H "Content-Type: application/json" \
  -d '{"option_id": "{option_id}"}'
```

### Get Poll
```bash
curl http://localhost:8000/polls/{poll_id}
```

## Features

✓ Real-time voting with WebSockets
✓ Live bar chart visualization
✓ Instant vote broadcasting
✓ No database required (in-memory)
✓ Beautiful, responsive UI
✓ Full REST API
✓ Automatic client tracking
✓ Error handling

## Tech Stack

- FastAPI - Modern Python web framework
- Uvicorn - ASGI server
- WebSockets - Real-time communication
- Chart.js - Data visualization
- Pydantic - Data validation

## Files

- `main.py` - FastAPI application
- `index.html` - Web UI with live chart
- `test.py` - Integration tests
- `requirements.txt` - Python dependencies
- `setup.sh` - Installation script
- `README.md` - Full documentation
- `QUICKSTART.md` - This file

---

Enjoy voting! 🗳️
