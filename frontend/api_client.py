import requests
from typing import Dict, Any, List

BASE_URL = "http://127.0.0.1:8000/api"

def generate_starters(event_description: str, interests: str) -> Dict[str, Any]:
    url = f"{BASE_URL}/generate"
    payload = {
        "event_description": event_description,
        "interests": interests
    }
    response = requests.post(url, json=payload)
    response.raise_for_status()
    return response.json()

def fact_check(query: str) -> Dict[str, Any]:
    url = f"{BASE_URL}/factcheck"
    params = {"query": query}
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()

def get_history() -> List[Dict[str, Any]]:
    url = f"{BASE_URL}/history"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

def send_feedback(history_id: int, is_useful: bool) -> Dict[str, Any]:
    url = f"{BASE_URL}/feedback"
    payload = {
        "history_id": history_id,
        "is_useful": is_useful
    }
    response = requests.post(url, json=payload)
    response.raise_for_status()
    return response.json()
