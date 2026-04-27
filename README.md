# Real-Time Voting App

A high-performance, real-time voting application built with FastAPI and WebSockets. Create polls, cast votes, and watch results update live!

## Features

- **Create Polls**: POST endpoint to create polls with multiple options
- **Live Results**: Real-time vote counts via WebSocket connections
- **REST API**: Full REST API for poll management and voting
- **Interactive UI**: Beautiful HTML interface with live bar chart visualization
- **In-Memory State**: No database required, all data stored in memory
- **Instant Broadcasting**: Vote updates broadcast to all connected clients immediately

## Tech Stack

- **FastAPI** - Modern, fast web framework for building APIs
- **Uvicorn** - ASGI server for running FastAPI
- **Pydantic** - Data validation using Python type hints
- **WebSockets** - Real-time bidirectional communication
- **Chart.js** - Interactive data visualization

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Setup

1. Clone or navigate to the project directory:
```bash
cd RealTimeVotingApp
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

Start the server with:

```bash
uvicorn main:app --reload
```

The application will be available at:
- **Web UI**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **API Schemas**: http://localhost:8000/openapi.json

## API Endpoints

### Create a Poll

**POST** `/polls`

Create a new poll with a question and multiple options.

**Request Body:**
```json
{
  "question": "What is your favorite programming language?",
  "options": ["Python", "JavaScript", "Go", "Rust"]
}
```

**Response:**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "question": "What is your favorite programming language?",
  "options": [
    {"id": "opt1", "label": "Python", "votes": 0},
    {"id": "opt2", "label": "JavaScript", "votes": 0},
    {"id": "opt3", "label": "Go", "votes": 0},
    {"id": "opt4", "label": "Rust", "votes": 0}
  ]
}
```

### Get a Poll

**GET** `/polls/{poll_id}`

Retrieve a specific poll with current vote counts.

**Response:**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "question": "What is your favorite programming language?",
  "options": [
    {"id": "opt1", "label": "Python", "votes": 42},
    {"id": "opt2", "label": "JavaScript", "votes": 28},
    {"id": "opt3", "label": "Go", "votes": 15},
    {"id": "opt4", "label": "Rust", "votes": 19}
  ]
}
```

### Submit a Vote

**POST** `/polls/{poll_id}/vote`

Submit a vote for a specific option and broadcast to all connected clients.

**Request Body:**
```json
{
  "option_id": "opt1"
}
```

**Response:**
```json
{
  "status": "voted",
  "poll": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "question": "What is your favorite programming language?",
    "options": [
      {"id": "opt1", "label": "Python", "votes": 43},
      ...
    ]
  }
}
```

### WebSocket Connection

**WS** `/ws/{poll_id}`

Connect to a poll's live results stream.

**On Connection:**
The server immediately sends the current poll state:
```json
{
  "question": "What is your favorite programming language?",
  "options": [
    {"id": "opt1", "label": "Python", "votes": 42},
    {"id": "opt2", "label": "JavaScript", "votes": 28},
    {"id": "opt3", "label": "Go", "votes": 15},
    {"id": "opt4", "label": "Rust", "votes": 19}
  ]
}
```

**On Vote Update:**
Whenever someone votes, all connected clients receive the updated poll state in the same format.

## Usage Example

### Using the Web Interface

1. Open http://localhost:8000 in your browser
2. Fill in the poll question and options
3. Click "Create Poll"
4. The poll will be displayed with a live bar chart
5. Select an option and click "Submit Vote"
6. Watch the chart update in real-time as other users vote
7. Share the poll ID with others to let them vote
8. Click on a poll in "Active Polls" to view it again

### Using cURL

**Create a Poll:**
```bash
curl -X POST http://localhost:8000/polls \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is your favorite programming language?",
    "options": ["Python", "JavaScript", "Go", "Rust"]
  }'
```

**Get a Poll:**
```bash
curl http://localhost:8000/polls/123e4567-e89b-12d3-a456-426614174000
```

**Submit a Vote:**
```bash
curl -X POST http://localhost:8000/polls/123e4567-e89b-12d3-a456-426614174000/vote \
  -H "Content-Type: application/json" \
  -d '{"option_id": "opt1"}'
```

### Using Python

```python
import requests
import asyncio
import websockets
import json

# Create a poll
response = requests.post('http://localhost:8000/polls', json={
    'question': 'Favorite language?',
    'options': ['Python', 'JavaScript', 'Go']
})
poll = response.json()
poll_id = poll['id']

# Vote
requests.post(f'http://localhost:8000/polls/{poll_id}/vote', json={
    'option_id': poll['options'][0]['id']
})

# Connect to WebSocket
async def listen_to_poll():
    async with websockets.connect(f'ws://localhost:8000/ws/{poll_id}') as websocket:
        while True:
            data = await websocket.recv()
            print(json.loads(data))

asyncio.run(listen_to_poll())
```

### Using JavaScript

```javascript
// Create a poll
const pollResponse = await fetch('http://localhost:8000/polls', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        question: 'Favorite language?',
        options: ['Python', 'JavaScript', 'Go']
    })
});
const poll = await pollResponse.json();

// Vote
await fetch(`http://localhost:8000/polls/${poll.id}/vote`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ option_id: poll.options[0].id })
});

// Connect to WebSocket
const ws = new WebSocket(`ws://localhost:8000/ws/${poll.id}`);
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Updated poll data:', data);
};
```

## Project Structure

```
RealTimeVotingApp/
├── main.py              # FastAPI application with all endpoints
├── index.html           # Web UI with voting interface and live chart
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## How It Works

### Architecture

1. **FastAPI Server** (`main.py`):
   - Manages poll creation and storage
   - Handles HTTP endpoints for poll management and voting
   - Manages WebSocket connections using a ConnectionManager
   - Broadcasts vote updates to all connected clients

2. **In-Memory State**:
   - All polls stored in a dictionary (`polls`)
   - Active WebSocket connections tracked per poll ID
   - No database required - perfect for demos and small applications

3. **Real-Time Updates**:
   - When a vote is submitted, the server broadcasts the updated poll state
   - All connected WebSocket clients receive the update instantly
   - Frontend chart updates automatically without page refresh

4. **Frontend** (`index.html`):
   - Create new polls with custom questions and options
   - View active polls and connect to them
   - Real-time bar chart using Chart.js
   - Automatic updates via WebSocket connection

### Connection Flow

```
1. Client creates poll via POST /polls
2. Poll stored in-memory server
3. Client connects via WS /ws/{poll_id}
4. Server sends current poll state to new client
5. When user votes via POST /polls/{poll_id}/vote
6. Server broadcasts updated state to all WS clients
7. Client receives update and refreshes chart
8. On disconnect, client removed from active connections
```

## Performance Considerations

- **In-Memory Storage**: Fast but limited to application uptime
- **WebSocket Broadcasting**: Efficient for real-time updates
- **Connection Management**: Handles client disconnections gracefully
- **No Database Overhead**: Suitable for high-frequency voting

## Deployment

For production deployments:

1. **Use a production ASGI server**:
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

2. **Consider persistent storage**:
   - Replace in-memory state with database (PostgreSQL, MongoDB)
   - Use Redis for scaling WebSocket connections across multiple servers

3. **Enable HTTPS/WSS**:
   - Use reverse proxy (nginx) with SSL certificates
   - Update WebSocket protocol from `ws://` to `wss://`

4. **Add authentication** (optional):
   - Implement JWT tokens for secure voting
   - Prevent duplicate votes per user

## Troubleshooting

### Port Already in Use

If port 8000 is already in use, specify a different port:
```bash
uvicorn main:app --host 0.0.0.0 --port 8001
```

### WebSocket Connection Refused

- Ensure the server is running
- Check firewall settings
- Verify poll ID exists before connecting

### Lost WebSocket Connection

- The UI automatically handles disconnections
- Reconnect by going back to home and selecting the poll again

## Future Enhancements

- Database persistence (PostgreSQL, MongoDB)
- User authentication and voting restrictions
- Poll analytics and voting history
- Real-time notifications
- Mobile-responsive design improvements
- Poll expiration and scheduling
- Admin dashboard
- Export results to CSV/JSON

## License

MIT License - Feel free to use this project for any purpose.

## Contributing

Contributions are welcome! Feel free to submit issues or pull requests.

---

**Happy Voting!** 🗳️
