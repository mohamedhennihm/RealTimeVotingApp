import json
import uuid
from typing import Dict, List
from fastapi import FastAPI, WebSocket, HTTPException, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

# Data models
class Option(BaseModel):
    id: str
    label: str
    votes: int = 0


class Poll(BaseModel):
    id: str
    question: str
    options: List[Option]


class CreatePollRequest(BaseModel):
    question: str
    options: List[str]


class VoteRequest(BaseModel):
    option_id: str


# In-memory state
polls: Dict[str, Poll] = {}
active_connections: Dict[str, List[WebSocket]] = {}


app = FastAPI(title="Real-Time Voting App")


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, poll_id: str, websocket: WebSocket):
        await websocket.accept()
        if poll_id not in self.active_connections:
            self.active_connections[poll_id] = []
        self.active_connections[poll_id].append(websocket)

    def disconnect(self, poll_id: str, websocket: WebSocket):
        if poll_id in self.active_connections:
            self.active_connections[poll_id].remove(websocket)
            if not self.active_connections[poll_id]:
                del self.active_connections[poll_id]

    async def broadcast(self, poll_id: str, message: dict):
        if poll_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[poll_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.append(connection)
            
            # Remove disconnected clients
            for connection in disconnected:
                self.active_connections[poll_id].remove(connection)
                if not self.active_connections[poll_id]:
                    del self.active_connections[poll_id]


manager = ConnectionManager()


# Routes
@app.get("/")
async def get_root():
    """Serve the HTML voting UI"""
    return FileResponse("index.html", media_type="text/html")


@app.post("/polls")
async def create_poll(request: CreatePollRequest):
    """Create a new poll"""
    poll_id = str(uuid.uuid4())
    options = [
        Option(id=str(uuid.uuid4()), label=label, votes=0)
        for label in request.options
    ]
    poll = Poll(id=poll_id, question=request.question, options=options)
    polls[poll_id] = poll
    return poll


@app.get("/polls/{poll_id}")
async def get_poll(poll_id: str):
    """Get a specific poll with current vote counts"""
    if poll_id not in polls:
        raise HTTPException(status_code=404, detail="Poll not found")
    return polls[poll_id]


@app.post("/polls/{poll_id}/vote")
async def submit_vote(poll_id: str, request: VoteRequest):
    """Submit a vote and broadcast updated results"""
    if poll_id not in polls:
        raise HTTPException(status_code=404, detail="Poll not found")
    
    poll = polls[poll_id]
    option_found = False
    
    for option in poll.options:
        if option.id == request.option_id:
            option.votes += 1
            option_found = True
            break
    
    if not option_found:
        raise HTTPException(status_code=404, detail="Option not found")
    
    # Broadcast updated poll state to all connected clients
    broadcast_message = {
        "question": poll.question,
        "options": [
            {"id": opt.id, "label": opt.label, "votes": opt.votes}
            for opt in poll.options
        ]
    }
    await manager.broadcast(poll_id, broadcast_message)
    
    return {"status": "voted", "poll": poll}


@app.websocket("/ws/{poll_id}")
async def websocket_endpoint(websocket: WebSocket, poll_id: str):
    """WebSocket endpoint for live poll results"""
    if poll_id not in polls:
        await websocket.close(code=4004, reason="Poll not found")
        return
    
    await manager.connect(poll_id, websocket)
    
    # Send current poll state to the new client
    poll = polls[poll_id]
    initial_message = {
        "question": poll.question,
        "options": [
            {"id": opt.id, "label": opt.label, "votes": opt.votes}
            for opt in poll.options
        ]
    }
    await websocket.send_json(initial_message)
    
    try:
        while True:
            # Keep the connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(poll_id, websocket)
