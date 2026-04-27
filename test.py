#!/usr/bin/env python3
"""
Test script for the Real-Time Voting App
Tests all API endpoints and WebSocket functionality
"""

import requests
import asyncio
import websockets
import json
import time
from typing import Dict, Any

BASE_URL = "http://localhost:8000"
WS_URL = "ws://localhost:8000"

# Colors for output
GREEN = "\033[92m"
RED = "\033[91m"
BLUE = "\033[94m"
RESET = "\033[0m"

def print_test(name: str):
    print(f"\n{BLUE}➜ {name}{RESET}")

def print_success(message: str):
    print(f"{GREEN}✓ {message}{RESET}")

def print_error(message: str):
    print(f"{RED}✗ {message}{RESET}")

def test_create_poll() -> Dict[str, Any]:
    """Test creating a poll"""
    print_test("Creating a Poll")
    
    payload = {
        "question": "What is your favorite programming language?",
        "options": ["Python", "JavaScript", "Go", "Rust"]
    }
    
    response = requests.post(f"{BASE_URL}/polls", json=payload)
    
    if response.status_code != 200:
        print_error(f"Failed to create poll: {response.status_code}")
        return None
    
    poll = response.json()
    print_success(f"Poll created with ID: {poll['id']}")
    print(f"  Question: {poll['question']}")
    print(f"  Options: {len(poll['options'])}")
    for option in poll['options']:
        print(f"    - {option['label']} (ID: {option['id']}, Votes: {option['votes']})")
    
    return poll

def test_get_poll(poll_id: str) -> Dict[str, Any]:
    """Test getting poll details"""
    print_test(f"Getting Poll Details ({poll_id[:8]}...)")
    
    response = requests.get(f"{BASE_URL}/polls/{poll_id}")
    
    if response.status_code != 200:
        print_error(f"Failed to get poll: {response.status_code}")
        return None
    
    poll = response.json()
    print_success(f"Retrieved poll: {poll['question']}")
    print(f"  Total votes: {sum(opt['votes'] for opt in poll['options'])}")
    
    return poll

def test_submit_vote(poll_id: str, option_id: str) -> bool:
    """Test submitting a vote"""
    print_test(f"Submitting Vote")
    
    payload = {"option_id": option_id}
    response = requests.post(f"{BASE_URL}/polls/{poll_id}/vote", json=payload)
    
    if response.status_code != 200:
        print_error(f"Failed to submit vote: {response.status_code}")
        return False
    
    result = response.json()
    print_success(f"Vote submitted successfully")
    
    # Show updated vote count
    for option in result['poll']['options']:
        if option['id'] == option_id:
            print(f"  {option['label']}: {option['votes']} votes")
    
    return True

async def test_websocket_connection(poll_id: str):
    """Test WebSocket connection and live updates"""
    print_test(f"Testing WebSocket Connection ({poll_id[:8]}...)")
    
    ws_endpoint = f"{WS_URL}/ws/{poll_id}"
    
    try:
        async with websockets.connect(ws_endpoint) as websocket:
            print_success("WebSocket connected")
            
            # Receive initial state
            initial_msg = await asyncio.wait_for(websocket.recv(), timeout=2)
            initial_data = json.loads(initial_msg)
            print_success("Received initial poll state")
            print(f"  Question: {initial_data['question']}")
            print(f"  Options: {', '.join(opt['label'] for opt in initial_data['options'])}")
            
            # Submit a vote from another connection and receive update
            print_success("Waiting for vote updates...")
            
            # Start a task to submit a vote after a short delay
            async def submit_vote_after_delay():
                await asyncio.sleep(0.5)
                requests.post(
                    f"{BASE_URL}/polls/{poll_id}/vote",
                    json={"option_id": initial_data['options'][0]['id']}
                )
            
            # Run the vote submission and receive update concurrently
            submit_task = asyncio.create_task(submit_vote_after_delay())
            
            try:
                update_msg = await asyncio.wait_for(websocket.recv(), timeout=5)
                update_data = json.loads(update_msg)
                print_success("Received live update after vote")
                print(f"  Updated votes: {sum(opt['votes'] for opt in update_data['options'])}")
            except asyncio.TimeoutError:
                print_error("Timeout waiting for update")
            
            await submit_task
            
    except Exception as e:
        print_error(f"WebSocket test failed: {str(e)}")

def test_invalid_poll():
    """Test error handling for invalid poll"""
    print_test("Testing Error Handling (Invalid Poll ID)")
    
    response = requests.get(f"{BASE_URL}/polls/invalid-id")
    
    if response.status_code == 404:
        print_success("Correctly returned 404 for non-existent poll")
    else:
        print_error(f"Expected 404, got {response.status_code}")

async def run_all_tests():
    """Run all tests"""
    print(f"\n{BLUE}{'='*50}")
    print("Real-Time Voting App - Integration Tests")
    print(f"{'='*50}{RESET}\n")
    
    print(f"{BLUE}Testing against: {BASE_URL}{RESET}")
    
    # Test 1: Create a poll
    poll = test_create_poll()
    if not poll:
        return
    
    poll_id = poll['id']
    option_id = poll['options'][0]['id']
    
    # Test 2: Get poll details
    test_get_poll(poll_id)
    
    # Test 3: Submit votes
    test_submit_vote(poll_id, option_id)
    test_submit_vote(poll_id, poll['options'][1]['id'])
    test_submit_vote(poll_id, option_id)
    
    # Test 4: Get updated poll
    test_get_poll(poll_id)
    
    # Test 5: WebSocket connection
    await test_websocket_connection(poll_id)
    
    # Test 6: Error handling
    test_invalid_poll()
    
    print(f"\n{BLUE}{'='*50}")
    print("All tests completed!")
    print(f"{'='*50}{RESET}\n")

def main():
    """Main entry point"""
    print(f"\n{BLUE}Attempting to connect to server at {BASE_URL}...{RESET}")
    
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=2)
        print_success("Server is running and accessible")
    except requests.exceptions.ConnectionError:
        print_error(f"Cannot connect to server at {BASE_URL}")
        print(f"\n{BLUE}Make sure the server is running:{RESET}")
        print("  uvicorn main:app --reload")
        return
    except Exception as e:
        print_error(f"Error connecting to server: {str(e)}")
        return
    
    # Run async tests
    asyncio.run(run_all_tests())

if __name__ == "__main__":
    main()
